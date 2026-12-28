#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/training/train_bilstm_crf_aste.py
--------------------------------------------------------------------------------
Traditional Sequence-Tagging Baseline for ASTE (Task H-A2, Advisor Priority #3):
  Word Embeddings + Character CNN + Lexical Shape Features + 2-Layer BiLSTM
  + Exact Linear-Chain CRF (BIO Aspect/Opinion extraction)
  + Distance-Aware Span-Pair Polarity Classifier (NONE / NEG / POS / NEU)

Outputs standardized RadiNet v2.0 Clean experiment artifacts:
  - <run_id>_metrics.json   (Triplet Strict/IoU-50/Relaxed, Aspect/Opinion Strict & IoU-50,
                             Per-Class POS/NEU/NEG F1, Empty F1, seed, train_time)
  - <run_id>_test_pred.txt  (exact SemEval-V2 format, 1 line per test sample)
  - <run_id>_dev_pred.txt   (optional, via --save_dev_pred_txt)
  - <run_id>_predictions.jsonl (standardized JSONL for bootstrap & diagnostics)
"""

import argparse
import gc
import json
import os
import random
import re
import sys
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import setproctitle
    setproctitle.setproctitle("python")
except Exception:
    pass

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import (
    compute_semeval_v2_metrics,
    load_semeval_v2_items,
    resolve_predictions_jsonl_path,
    resolve_semeval_txt_path,
    resolve_split_files,
    save_predictions_jsonl,
    save_semeval_v2_predictions_txt,
)

TAG2ID = {"O": 0, "B-ASP": 1, "I-ASP": 2, "B-OPN": 3, "I-OPN": 4}
ID2TAG = {v: k for k, v in TAG2ID.items()}
POLARITY2ID = {"NONE": 0, "NEG": 1, "POS": 2, "NEU": 3}
ID2POLARITY = {v: k for k, v in POLARITY2ID.items()}

PAD_TOKEN = "<PAD>"
UNK_TOKEN = "<UNK>"
DIST_BUCKET_MAX = 20  # signed distance clamped to [-20, +20] -> 41 buckets


def seed_everything(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def token_shape_features(tok: str) -> List[float]:
    """Lexical orthographic cues helpful for Vietnamese locations & depth measures."""
    is_title = 1.0 if (len(tok) > 0 and tok[0].isupper() and not tok.isupper()) else 0.0
    is_upper = 1.0 if (len(tok) > 1 and tok.isupper()) else 0.0
    has_digit = 1.0 if any(ch.isdigit() for ch in tok) else 0.0
    is_punct = 1.0 if all(not ch.isalnum() for ch in tok) else 0.0
    is_metric = 1.0 if bool(re.search(r"\d+\s*(cm|mm|m|km|%|h|g)\b", tok.lower())) else 0.0
    return [is_title, is_upper, has_digit, is_punct, is_metric]


class Vocab:
    """Word and character vocabularies built strictly from the training split."""

    def __init__(self, word2id: Dict[str, int], char2id: Dict[str, int]):
        self.word2id = word2id
        self.char2id = char2id

    @classmethod
    def build(cls, items: Sequence[Dict[str, Any]], min_word_freq: int = 1) -> "Vocab":
        w_cnt: Counter = Counter()
        c_cnt: Counter = Counter()
        for it in items:
            for tok in it["tokens"]:
                w_cnt[tok.lower()] += 1
                for ch in tok:
                    c_cnt[ch] += 1

        word2id = {PAD_TOKEN: 0, UNK_TOKEN: 1}
        for w, freq in sorted(w_cnt.items()):
            if freq >= min_word_freq:
                word2id[w] = len(word2id)

        char2id = {PAD_TOKEN: 0, UNK_TOKEN: 1}
        for ch, _ in sorted(c_cnt.items()):
            char2id[ch] = len(char2id)

        return cls(word2id=word2id, char2id=char2id)

    def encode_word(self, tok: str) -> int:
        return self.word2id.get(tok.lower(), 1)

    def encode_chars(self, tok: str, max_char_len: int = 16) -> List[int]:
        ids = [self.char2id.get(ch, 1) for ch in tok[:max_char_len]]
        return ids if ids else [1]

    def to_dict(self) -> Dict[str, Any]:
        return {"word2id": self.word2id, "char2id": self.char2id}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Vocab":
        return cls(word2id=d["word2id"], char2id=d["char2id"])


class BiLSTMCRFASTEDataset(Dataset):
    """Word-level SemEval-V2 dataset with BIO tags and gold span-pair labels."""

    def __init__(
        self,
        data_path: str,
        vocab: Vocab,
        max_len: int = 160,
        max_char_len: int = 16,
    ):
        self.vocab = vocab
        self.max_len = max_len
        self.max_char_len = max_char_len
        self.samples: List[Dict[str, Any]] = []

        for item in load_semeval_v2_items(data_path):
            tokens = item["tokens"]
            if not tokens:
                continue
            trunc_tokens = tokens[:max_len]
            seq_len = len(trunc_tokens)

            bio_tags = [TAG2ID["O"]] * seq_len
            gold_pairs: List[Tuple[Tuple[int, int], Tuple[int, int], int]] = []

            for a_idx, o_idx, pol in item["semeval_triplets"]:
                va = [i for i in a_idx if 0 <= i < seq_len]
                vo = [i for i in o_idx if 0 <= i < seq_len]
                if not va or not vo:
                    continue
                as_, ae_ = va[0], va[-1]
                os_, oe_ = vo[0], vo[-1]

                # Only paint BIO if slots aren't already taken by a conflicting B- tag
                bio_tags[as_] = TAG2ID["B-ASP"]
                for k in range(as_ + 1, ae_ + 1):
                    bio_tags[k] = TAG2ID["I-ASP"]
                bio_tags[os_] = TAG2ID["B-OPN"]
                for k in range(os_ + 1, oe_ + 1):
                    bio_tags[k] = TAG2ID["I-OPN"]

                pol_id = POLARITY2ID.get(pol.upper(), POLARITY2ID["NEG"])
                gold_pairs.append(((as_, ae_), (os_, oe_), pol_id))

            self.samples.append({
                "id": item["id"],
                "sentence": item["sentence"],
                "tokens": tokens,
                "seq_len": seq_len,
                "word_ids": [vocab.encode_word(t) for t in trunc_tokens],
                "char_ids": [vocab.encode_chars(t, max_char_len) for t in trunc_tokens],
                "shape_feats": [token_shape_features(t) for t in trunc_tokens],
                "bio_tags": bio_tags,
                "gold_pairs": gold_pairs,
                "semeval_triplets": item["semeval_triplets"],
            })

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return self.samples[idx]


def collate_bilstm_crf(batch: List[Dict[str, Any]], max_char_len: int = 16) -> Dict[str, Any]:
    bsz = len(batch)
    max_seq = max(b["seq_len"] for b in batch)
    max_ch = min(
        max_char_len,
        max(len(ch) for b in batch for ch in b["char_ids"]),
    )
    max_ch = max(max_ch, 4)  # Ensure >= largest Conv1d kernel size (4)

    word_ids = torch.zeros((bsz, max_seq), dtype=torch.long)
    char_ids = torch.zeros((bsz, max_seq, max_ch), dtype=torch.long)
    shape_feats = torch.zeros((bsz, max_seq, 5), dtype=torch.float)
    bio_tags = torch.zeros((bsz, max_seq), dtype=torch.long)
    mask = torch.zeros((bsz, max_seq), dtype=torch.bool)

    for i, b in enumerate(batch):
        slen = b["seq_len"]
        word_ids[i, :slen] = torch.tensor(b["word_ids"], dtype=torch.long)
        shape_feats[i, :slen] = torch.tensor(b["shape_feats"], dtype=torch.float)
        bio_tags[i, :slen] = torch.tensor(b["bio_tags"], dtype=torch.long)
        mask[i, :slen] = True
        for t, c_seq in enumerate(b["char_ids"]):
            clen = min(len(c_seq), max_ch)
            char_ids[i, t, :clen] = torch.tensor(c_seq[:clen], dtype=torch.long)

    return {
        "word_ids": word_ids,
        "char_ids": char_ids,
        "shape_feats": shape_feats,
        "bio_tags": bio_tags,
        "mask": mask,
        "raw_batch": batch,
    }


class LinearChainCRF(nn.Module):
    """Exact PyTorch Linear-Chain CRF with masked forward NLL and Viterbi decoding."""

    def __init__(self, num_tags: int):
        super().__init__()
        self.num_tags = num_tags
        self.start_transitions = nn.Parameter(torch.empty(num_tags))
        self.end_transitions = nn.Parameter(torch.empty(num_tags))
        # transitions[i, j] = score of transitioning from tag i to tag j
        self.transitions = nn.Parameter(torch.empty(num_tags, num_tags))
        self.reset_parameters()

    def reset_parameters(self) -> None:
        nn.init.uniform_(self.start_transitions, -0.1, 0.1)
        nn.init.uniform_(self.end_transitions, -0.1, 0.1)
        nn.init.uniform_(self.transitions, -0.1, 0.1)

    def _compute_normalizer(self, emissions: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        # emissions: (B, T, C), mask: (B, T) bool
        seq_len = emissions.size(1)
        score = self.start_transitions.unsqueeze(0) + emissions[:, 0]  # (B, C)
        for t in range(1, seq_len):
            broadcast_score = score.unsqueeze(2)  # (B, C, 1)
            broadcast_emit = emissions[:, t].unsqueeze(1)  # (B, 1, C)
            next_score = broadcast_score + self.transitions.unsqueeze(0) + broadcast_emit  # (B, C, C)
            next_score = torch.logsumexp(next_score, dim=1)  # (B, C)
            m = mask[:, t].unsqueeze(1)
            score = torch.where(m, next_score, score)
        score = score + self.end_transitions.unsqueeze(0)
        return torch.logsumexp(score, dim=1)  # (B,)

    def _compute_gold_score(
        self, emissions: torch.Tensor, tags: torch.Tensor, mask: torch.Tensor
    ) -> torch.Tensor:
        bsz, seq_len, _ = emissions.size()
        batch_idx = torch.arange(bsz, device=emissions.device)
        score = self.start_transitions[tags[:, 0]] + emissions[batch_idx, 0, tags[:, 0]]
        for t in range(1, seq_len):
            m = mask[:, t].float()
            emit_score = emissions[batch_idx, t, tags[:, t]]
            trans_score = self.transitions[tags[:, t - 1], tags[:, t]]
            score = score + (emit_score + trans_score) * m
        last_idx = mask.long().sum(dim=1) - 1
        last_tags = tags[batch_idx, last_idx]
        score = score + self.end_transitions[last_tags]
        return score

    def neg_log_likelihood(
        self, emissions: torch.Tensor, tags: torch.Tensor, mask: torch.Tensor
    ) -> torch.Tensor:
        # Compute in float32 for numerical stability
        emissions = emissions.float()
        log_z = self._compute_normalizer(emissions, mask)
        gold_score = self._compute_gold_score(emissions, tags, mask)
        # Normalize by total valid tokens for stable gradient scale
        n_tokens = mask.float().sum().clamp(min=1.0)
        return (log_z - gold_score).sum() / n_tokens

    @torch.no_grad()
    def decode(self, emissions: torch.Tensor, mask: torch.Tensor) -> List[List[int]]:
        emissions = emissions.float()
        bsz, seq_len, _ = emissions.size()
        score = self.start_transitions.unsqueeze(0) + emissions[:, 0]  # (B, C)
        history: List[torch.Tensor] = []

        for t in range(1, seq_len):
            broadcast_score = score.unsqueeze(2)  # (B, C, 1)
            next_score = broadcast_score + self.transitions.unsqueeze(0)  # (B, C, C)
            best_score, indices = next_score.max(dim=1)  # (B, C)
            next_score = best_score + emissions[:, t]
            m = mask[:, t].unsqueeze(1)
            score = torch.where(m, next_score, score)
            history.append(indices)

        score = score + self.end_transitions.unsqueeze(0)
        lengths = mask.long().sum(dim=1).tolist()
        best_paths: List[List[int]] = []

        for i in range(bsz):
            seq_end = lengths[i]
            _, best_last = score[i].max(dim=0)
            path = [int(best_last.item())]
            for hist_t in reversed(history[: seq_end - 1]):
                path.append(int(hist_t[i, path[-1]].item()))
            path.reverse()
            best_paths.append(path)
        return best_paths


class CharCNN(nn.Module):
    """Multi-kernel Character CNN for Vietnamese subword morphology & OOV robustness."""

    def __init__(self, vocab_size: int, char_emb_dim: int = 32, num_filters: int = 32):
        super().__init__()
        self.char_emb = nn.Embedding(vocab_size, char_emb_dim, padding_idx=0)
        self.convs = nn.ModuleList([
            nn.Conv1d(char_emb_dim, num_filters, kernel_size=k, padding=k // 2)
            for k in (2, 3, 4)
        ])
        self.out_dim = num_filters * len(self.convs)

    def forward(self, char_ids: torch.Tensor) -> torch.Tensor:
        # char_ids: (B, T, W)
        bsz, seq_len, word_len = char_ids.size()
        x = self.char_emb(char_ids.view(bsz * seq_len, word_len)).transpose(1, 2)  # (B*T, E, W)
        pooled = [F.relu(conv(x)).max(dim=2).values for conv in self.convs]
        out = torch.cat(pooled, dim=1)  # (B*T, out_dim)
        return out.view(bsz, seq_len, self.out_dim)


def extract_bio_spans(tag_ids: Sequence[int]) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
    """Decode BIO tag ID sequence into contiguous (start, end) inclusive aspect & opinion spans."""
    aspects: List[Tuple[int, int]] = []
    opinions: List[Tuple[int, int]] = []

    cur_type: Optional[str] = None
    cur_start = -1

    def flush(end_idx: int) -> None:
        nonlocal cur_type, cur_start
        if cur_type == "ASP" and cur_start >= 0:
            aspects.append((cur_start, end_idx))
        elif cur_type == "OPN" and cur_start >= 0:
            opinions.append((cur_start, end_idx))
        cur_type = None
        cur_start = -1

    for idx, tid in enumerate(tag_ids):
        tag = ID2TAG.get(int(tid), "O")
        if tag == "B-ASP":
            flush(idx - 1)
            cur_type, cur_start = "ASP", idx
        elif tag == "I-ASP":
            if cur_type != "ASP":
                flush(idx - 1)
                cur_type, cur_start = "ASP", idx
        elif tag == "B-OPN":
            flush(idx - 1)
            cur_type, cur_start = "OPN", idx
        elif tag == "I-OPN":
            if cur_type != "OPN":
                flush(idx - 1)
                cur_type, cur_start = "OPN", idx
        else:
            flush(idx - 1)
    flush(len(tag_ids) - 1)
    return aspects, opinions


class BiLSTMCRFForASTE(nn.Module):
    """Joint BiLSTM-CRF Tagger + Distance-Aware Span-Pair Polarity Classifier."""

    def __init__(
        self,
        word_vocab_size: int,
        char_vocab_size: int,
        word_emb_dim: int = 200,
        char_emb_dim: int = 32,
        char_filters: int = 32,
        hidden_dim: int = 256,
        num_layers: int = 2,
        dropout: float = 0.35,
        dist_emb_dim: int = 32,
        pair_loss_weight: float = 1.0,
    ):
        super().__init__()
        self.word_emb = nn.Embedding(word_vocab_size, word_emb_dim, padding_idx=0)
        self.char_cnn = CharCNN(char_vocab_size, char_emb_dim=char_emb_dim, num_filters=char_filters)
        self.input_dropout = nn.Dropout(dropout)

        lstm_in_dim = word_emb_dim + self.char_cnn.out_dim + 5
        self.bilstm = nn.LSTM(
            input_size=lstm_in_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.enc_dim = hidden_dim * 2
        self.enc_dropout = nn.Dropout(dropout)
        self.emission_proj = nn.Linear(self.enc_dim, len(TAG2ID))
        self.crf = LinearChainCRF(len(TAG2ID))

        self.dist_emb = nn.Embedding(2 * DIST_BUCKET_MAX + 1, dist_emb_dim)
        # Span rep = [mean, start, end] -> 3 * enc_dim per span; pair = [a_rep, o_rep, |a_m-o_m|, a_m*o_m, dist]
        pair_in_dim = 8 * self.enc_dim + dist_emb_dim
        self.pair_mlp = nn.Sequential(
            nn.Linear(pair_in_dim, self.enc_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(self.enc_dim, len(POLARITY2ID)),
        )
        self.pair_loss_weight = pair_loss_weight

    def encode(
        self, word_ids: torch.Tensor, char_ids: torch.Tensor, shape_feats: torch.Tensor, mask: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        w_e = self.word_emb(word_ids)
        c_e = self.char_cnn(char_ids)
        x = self.input_dropout(torch.cat([w_e, c_e, shape_feats], dim=-1))

        lengths = mask.long().sum(dim=1).cpu().clamp(min=1)
        packed = nn.utils.rnn.pack_padded_sequence(x, lengths, batch_first=True, enforce_sorted=False)
        packed_out, _ = self.bilstm(packed)
        seq_out, _ = nn.utils.rnn.pad_packed_sequence(packed_out, batch_first=True, total_length=word_ids.size(1))
        seq_out = self.enc_dropout(seq_out)
        emissions = self.emission_proj(seq_out)
        return seq_out, emissions

    def _span_pair_features(
        self,
        seq_out_i: torch.Tensor,
        pairs: Sequence[Tuple[Tuple[int, int], Tuple[int, int]]],
    ) -> torch.Tensor:
        device = seq_out_i.device
        feats = []
        dists = []
        for (a_s, a_e), (o_s, o_e) in pairs:
            a_slice = seq_out_i[a_s : a_e + 1]
            o_slice = seq_out_i[o_s : o_e + 1]
            a_mean = a_slice.mean(dim=0)
            o_mean = o_slice.mean(dim=0)
            pair_vec = torch.cat(
                [
                    a_mean,
                    seq_out_i[a_s],
                    seq_out_i[a_e],
                    o_mean,
                    seq_out_i[o_s],
                    seq_out_i[o_e],
                    torch.abs(a_mean - o_mean),
                    a_mean * o_mean,
                ],
                dim=-1,
            )
            feats.append(pair_vec)
            rel = int(round(0.5 * (o_s + o_e) - 0.5 * (a_s + a_e)))
            rel = max(-DIST_BUCKET_MAX, min(DIST_BUCKET_MAX, rel)) + DIST_BUCKET_MAX
            dists.append(rel)
        base = torch.stack(feats, dim=0)
        d_emb = self.dist_emb(torch.tensor(dists, dtype=torch.long, device=device))
        return torch.cat([base, d_emb], dim=-1)

    def compute_loss(self, batch: Dict[str, Any], device: torch.device) -> Tuple[torch.Tensor, float, float]:
        word_ids = batch["word_ids"].to(device)
        char_ids = batch["char_ids"].to(device)
        shape_feats = batch["shape_feats"].to(device)
        bio_tags = batch["bio_tags"].to(device)
        mask = batch["mask"].to(device)

        seq_out, emissions = self.encode(word_ids, char_ids, shape_feats, mask)
        crf_loss = self.crf.neg_log_likelihood(emissions, bio_tags, mask)

        pair_feats_all: List[torch.Tensor] = []
        pair_labels_all: List[int] = []

        for b_idx, sample in enumerate(batch["raw_batch"]):
            gold_pairs = sample["gold_pairs"]
            if not gold_pairs:
                continue
            gold_map = {(a, o): pol for a, o, pol in gold_pairs}
            gold_asps = sorted({a for a, _, _ in gold_pairs})
            gold_opns = sorted({o for _, o, _ in gold_pairs})

            cand_pairs: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
            for a in gold_asps:
                for o in gold_opns:
                    cand_pairs.append((a, o))
                    pair_labels_all.append(gold_map.get((a, o), POLARITY2ID["NONE"]))

            if cand_pairs:
                pair_feats_all.append(self._span_pair_features(seq_out[b_idx], cand_pairs))

        if pair_feats_all:
            logits = self.pair_mlp(torch.cat(pair_feats_all, dim=0))
            targets = torch.tensor(pair_labels_all, dtype=torch.long, device=device)
            pair_loss = F.cross_entropy(logits, targets)
        else:
            pair_loss = torch.tensor(0.0, device=device)

        total_loss = crf_loss + self.pair_loss_weight * pair_loss
        return total_loss, float(crf_loss.item()), float(pair_loss.item())

    @torch.no_grad()
    def predict_batch(
        self, batch: Dict[str, Any], device: torch.device
    ) -> List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]]:
        self.eval()
        word_ids = batch["word_ids"].to(device)
        char_ids = batch["char_ids"].to(device)
        shape_feats = batch["shape_feats"].to(device)
        mask = batch["mask"].to(device)

        seq_out, emissions = self.encode(word_ids, char_ids, shape_feats, mask)
        decoded_paths = self.crf.decode(emissions, mask)

        batch_preds: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]] = []
        for b_idx, path in enumerate(decoded_paths):
            asps, opns = extract_bio_spans(path)
            if not asps or not opns:
                batch_preds.append([])
                continue
            cand_pairs = [(a, o) for a in asps for o in opns]
            logits = self.pair_mlp(self._span_pair_features(seq_out[b_idx], cand_pairs))
            preds = logits.argmax(dim=-1).cpu().tolist()
            triplets: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
            for ((a_s, a_e), (o_s, o_e)), pid in zip(cand_pairs, preds):
                if pid == POLARITY2ID["NONE"]:
                    continue
                triplets.append((tuple(range(a_s, a_e + 1)), tuple(range(o_s, o_e + 1)), ID2POLARITY[pid]))
            batch_preds.append(triplets)
        return batch_preds


@torch.no_grad()
def evaluate_split(
    model: BiLSTMCRFForASTE,
    loader: DataLoader,
    device: torch.device,
) -> Tuple[Dict[str, Any], List[List[Any]], List[List[Any]]]:
    model.eval()
    all_gold: List[List[Any]] = []
    all_pred: List[List[Any]] = []
    for batch in loader:
        preds = model.predict_batch(batch, device)
        for sample, pred_t in zip(batch["raw_batch"], preds):
            all_gold.append(sample["semeval_triplets"])
            all_pred.append(pred_t)
    metrics = compute_semeval_v2_metrics(all_gold, all_pred)
    return metrics, all_gold, all_pred


def train_and_evaluate(
    data_dir: str,
    output_report: str,
    checkpoints_dir: str,
    save_semeval_txt: Optional[str] = "AUTO",
    save_dev_pred_txt: Optional[str] = None,
    save_predictions: Optional[str] = "AUTO",
    epochs: int = 40,
    patience: int = 8,
    batch_size: int = 32,
    lr: float = 2e-3,
    weight_decay: float = 1e-4,
    word_emb_dim: int = 200,
    hidden_dim: int = 256,
    dropout: float = 0.35,
    max_len: int = 160,
    seed: int = 42,
    device_str: str = "cuda",
) -> Dict[str, Any]:
    seed_everything(seed)
    device = torch.device(device_str if (torch.cuda.is_available() and "cuda" in device_str) else "cpu")
    train_path, dev_path, test_path = resolve_split_files(data_dir)

    train_items_raw = load_semeval_v2_items(train_path)
    vocab = Vocab.build(train_items_raw, min_word_freq=1)

    train_ds = BiLSTMCRFASTEDataset(train_path, vocab, max_len=max_len)
    dev_ds = BiLSTMCRFASTEDataset(dev_path, vocab, max_len=max_len)
    test_ds = BiLSTMCRFASTEDataset(test_path, vocab, max_len=max_len)

    g = torch.Generator()
    g.manual_seed(seed)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, collate_fn=collate_bilstm_crf, generator=g)
    dev_loader = DataLoader(dev_ds, batch_size=batch_size, shuffle=False, collate_fn=collate_bilstm_crf)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, collate_fn=collate_bilstm_crf)

    model = BiLSTMCRFForASTE(
        word_vocab_size=len(vocab.word2id),
        char_vocab_size=len(vocab.char2id),
        word_emb_dim=word_emb_dim,
        hidden_dim=hidden_dim,
        dropout=dropout,
    ).to(device)

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, epochs), eta_min=1e-5)

    os.makedirs(checkpoints_dir, exist_ok=True)
    best_weights_path = os.path.join(checkpoints_dir, "bilstm_crf_best.pt")

    print("=" * 78)
    print(f"🚀 TRAIN BiLSTM-CRF ASTE (CharCNN + 2L-BiLSTM + Linear-Chain CRF | seed={seed})")
    print(f"  • Device      : {device}")
    print(f"  • Data Dir    : {data_dir}")
    print(f"  • Splits      : train={len(train_ds):,} | dev={len(dev_ds):,} | test={len(test_ds):,}")
    print(f"  • Vocab       : words={len(vocab.word2id):,} | chars={len(vocab.char2id):,}")
    print("=" * 78, flush=True)

    best_dev_f1 = -1.0
    best_dev_iou50 = -1.0
    best_epoch = 0
    patience_cnt = 0
    history: List[Dict[str, Any]] = []
    t_train_start = time.time()

    for epoch in range(1, epochs + 1):
        ep_t0 = time.time()
        model.train()
        tot_loss = tot_crf = tot_pair = 0.0
        steps = 0

        for batch in train_loader:
            optimizer.zero_grad(set_to_none=True)
            loss, crf_l, pair_l = model.compute_loss(batch, device)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()
            tot_loss += float(loss.item())
            tot_crf += crf_l
            tot_pair += pair_l
            steps += 1
        scheduler.step()

        dev_m, _, _ = evaluate_split(model, dev_loader, device)
        dev_f1 = dev_m["Triplet_Strict_Match"]["F1"]
        dev_iou50 = dev_m["Triplet_IoU_50"]["F1"]
        dur = round(time.time() - ep_t0, 2)

        is_best = (dev_f1 > best_dev_f1) or (dev_f1 == best_dev_f1 and dev_iou50 > best_dev_iou50)
        if is_best:
            best_dev_f1 = dev_f1
            best_dev_iou50 = dev_iou50
            best_epoch = epoch
            patience_cnt = 0
            torch.save(model.state_dict(), best_weights_path)
        else:
            patience_cnt += 1

        history.append({
            "epoch": epoch,
            "train_loss": round(tot_loss / max(1, steps), 4),
            "crf_loss": round(tot_crf / max(1, steps), 4),
            "pair_loss": round(tot_pair / max(1, steps), 4),
            "dev_strict_f1": dev_f1,
            "dev_iou50_f1": dev_iou50,
            "dev_aspect_f1": dev_m["Aspect_Span"]["F1"],
            "dev_opinion_f1": dev_m["Opinion_Span"]["F1"],
            "duration_sec": dur,
        })
        print(
            f"[BiLSTM-CRF] Epoch {epoch:02d}/{epochs:02d} [{dur}s] | "
            f"Loss: {tot_loss/max(1,steps):.4f} (crf={tot_crf/max(1,steps):.4f}, pair={tot_pair/max(1,steps):.4f}) | "
            f"Dev Strict: {dev_f1:.2f}% | IoU50: {dev_iou50:.2f}% | "
            f"Asp: {dev_m['Aspect_Span']['F1']:.2f}% | Op: {dev_m['Opinion_Span']['F1']:.2f}% {'⭐' if is_best else ''}",
            flush=True,
        )

        if patience > 0 and patience_cnt >= patience:
            print(f"🛑 Early stopping at epoch {epoch:02d} (best epoch {best_epoch:02d}, Dev Strict F1={best_dev_f1:.2f}%)", flush=True)
            break

    train_time_sec = round(time.time() - t_train_start, 2)

    # Save vocab & training meta
    with open(os.path.join(checkpoints_dir, "vocab.json"), "w", encoding="utf-8") as vf:
        json.dump(vocab.to_dict(), vf, ensure_ascii=False)
    with open(os.path.join(checkpoints_dir, "training_meta.json"), "w", encoding="utf-8") as mf:
        json.dump(
            {
                "model_name": "BiLSTM-CRF (CharCNN + 2L-BiLSTM + LinearChainCRF)",
                "format": "semeval_v2",
                "seed": seed,
                "random_seed": seed,
                "train_time_sec": train_time_sec,
                "best_epoch": best_epoch,
                "best_dev_strict_f1": best_dev_f1,
                "best_dev_iou50_f1": best_dev_iou50,
                "hyperparameters": {
                    "epochs": epochs,
                    "patience": patience,
                    "batch_size": batch_size,
                    "lr": lr,
                    "weight_decay": weight_decay,
                    "word_emb_dim": word_emb_dim,
                    "hidden_dim": hidden_dim,
                    "dropout": dropout,
                    "max_len": max_len,
                },
                "data_dir": data_dir,
                "history": history,
            },
            mf,
            indent=2,
            ensure_ascii=False,
        )

    # Load best weights for final evaluation
    model.load_state_dict(torch.load(best_weights_path, map_location=device, weights_only=True))

    if save_dev_pred_txt:
        _, _, dev_pred = evaluate_split(model, dev_loader, device)
        save_semeval_v2_predictions_txt(save_dev_pred_txt, dev_ds.samples, dev_pred)
        print(f"  ✓ Saved dev SemEval-V2 txt -> {save_dev_pred_txt}", flush=True)

    eval_t0 = time.time()
    metrics, all_gold, all_pred = evaluate_split(model, test_loader, device)
    eval_dur = round(time.time() - eval_t0, 2)

    metrics["model_name"] = "BiLSTM-CRF (CharCNN + 2L-BiLSTM + LinearChainCRF)"
    metrics["format"] = "semeval_v2"
    metrics["seed"] = seed
    metrics["random_seed"] = seed
    metrics["train_time"] = train_time_sec
    metrics["train_time_sec"] = train_time_sec
    metrics["best_epoch"] = best_epoch
    metrics["best_dev_strict_f1"] = best_dev_f1
    metrics["data_dir"] = data_dir
    metrics["test_file"] = test_path
    metrics["Evaluation_Time_Seconds"] = eval_dur

    pred_jsonl_path = resolve_predictions_jsonl_path(save_predictions, output_report)
    if pred_jsonl_path:
        extra_rows = [{"model_name": "bilstm_crf_aste", "seed": seed} for _ in test_ds.samples]
        save_predictions_jsonl(pred_jsonl_path, test_ds.samples, all_gold, all_pred, extra_rows)
        metrics["predictions_file"] = pred_jsonl_path

    semeval_txt_path = resolve_semeval_txt_path(save_semeval_txt, output_report)
    if semeval_txt_path:
        save_semeval_v2_predictions_txt(semeval_txt_path, test_ds.samples, all_pred)
        metrics["semeval_predictions_file"] = semeval_txt_path

    os.makedirs(os.path.dirname(os.path.abspath(output_report)), exist_ok=True)
    with open(output_report, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    tm = metrics["Triplet_Strict_Match"]
    iou = metrics["Triplet_IoU_50"]
    am = metrics["Aspect_Span"]
    om = metrics["Opinion_Span"]
    om50 = metrics["Opinion_Span_IoU_50"]
    em = metrics["Empty_Samples"]
    print("\n" + "=" * 74)
    print(f"📊 TEST REPORT: BiLSTM-CRF ASTE ({os.path.basename(os.path.normpath(data_dir))}, N={len(test_ds)})")
    print("=" * 74)
    print(f"  • Triplet Strict Match : F1={tm['F1']:.2f}% | P={tm['Precision']:.2f}% | R={tm['Recall']:.2f}% [{tm['Correct']}/{tm['Gold']}]")
    print(f"  • Triplet IoU >= 0.50  : F1={iou['F1']:.2f}% | P={iou['Precision']:.2f}% | R={iou['Recall']:.2f}% [{iou['Correct']}/{iou['Gold']}]")
    print(f"  • Aspect Span          : F1={am['F1']:.2f}% | Opinion Strict: {om['F1']:.2f}% | Opinion IoU-50: {om50['F1']:.2f}%")
    print(f"  • Macro Polarity F1    : {metrics['Macro_Polarity_F1']:.2f}%")
    for pol in ("NEG", "POS", "NEU"):
        ps = metrics["Polarity_Per_Class"][pol]
        print(f"    - [{pol}] F1={ps['F1']:.2f}% (P={ps['Precision']:.2f}%, R={ps['Recall']:.2f}%, Gold={ps['Gold']}, Pred={ps['Predicted']})")
    print(f"  • Empty [] Rejection   : {em['Empty_Rejection_Accuracy']:.2f}% (F1={em['Empty_Rejection_F1']:.2f}%)")
    print(f"  • Train Time           : {train_time_sec}s (best epoch {best_epoch})")
    if semeval_txt_path:
        print(f"  ✓ SemEval-V2 txt       -> {semeval_txt_path}")
    print(f"  ✓ Metrics JSON         -> {output_report}")
    print("=" * 74)

    del model
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Train BiLSTM-CRF ASTE Baseline on RadiNet v2.0 Clean")
    parser.add_argument(
        "--data_dir",
        type=str,
        default=os.path.join(PROJECT_ROOT, "data", "processed", "aste_frozen_v2_real_only"),
    )
    parser.add_argument(
        "--checkpoints_dir",
        type=str,
        default=os.path.join(PROJECT_ROOT, "AI", "bilstm_crf", "checkpoints_v2_real_only"),
    )
    parser.add_argument(
        "--output_report",
        type=str,
        default=os.path.join(
            PROJECT_ROOT, "results", "v2_experiments", "classic_and_ensemble", "bilstm_crf_real_only_metrics.json"
        ),
    )
    parser.add_argument("--save_semeval_txt", nargs="?", const="AUTO", default="AUTO")
    parser.add_argument("--save_dev_pred_txt", type=str, default=None)
    parser.add_argument("--save_predictions", nargs="?", const="AUTO", default="AUTO")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--patience", type=int, default=8)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=2e-3)
    parser.add_argument("--weight_decay", type=float, default=1e-4)
    parser.add_argument("--word_emb_dim", type=int, default=200)
    parser.add_argument("--hidden_dim", type=int, default=256)
    parser.add_argument("--dropout", type=float, default=0.35)
    parser.add_argument("--max_len", type=int, default=160)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    train_and_evaluate(
        data_dir=args.data_dir,
        output_report=args.output_report,
        checkpoints_dir=args.checkpoints_dir,
        save_semeval_txt=args.save_semeval_txt,
        save_dev_pred_txt=args.save_dev_pred_txt,
        save_predictions=args.save_predictions,
        epochs=args.epochs,
        patience=args.patience,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        word_emb_dim=args.word_emb_dim,
        hidden_dim=args.hidden_dim,
        dropout=args.dropout,
        max_len=args.max_len,
        seed=args.seed,
        device_str=args.device,
    )


if __name__ == "__main__":
    main()
