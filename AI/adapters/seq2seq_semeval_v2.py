#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared Seq2Seq training, Optuna hyperparameter tuning, and SemEval V2 evaluation engine
for BARTpho-syllable-base, BARTpho-word-base, and mT5-base on `aste_v3_format`.
"""

import argparse
import gc
import hashlib
import json
import os
import random
import subprocess
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

try:
    import setproctitle
    setproctitle.setproctitle("python")
except Exception:
    pass

import numpy as np
import optuna
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from tqdm import tqdm
from transformers import (
    Adafactor,
    AutoModelForSeq2SeqLM,
    AutoTokenizer,
    get_linear_schedule_with_warmup,
)

from AI.adapters.semeval_v2_loader import (
    DEFAULT_ASTE_V3_DIR,
    DEFAULT_ASTE_V3_TEST_FILE,
    PROJECT_ROOT,
    compute_semeval_v2_metrics,
    format_semeval_v2_seq2seq_target,
    load_semeval_v2_items,
    parse_semeval_v2_string,
    resolve_split_files,
    resolve_test_file,
)

RANDOM_SEED = 42


@dataclass
class Seq2SeqConfig:
    """Backbone-specific defaults for Seq2Seq SemEval V2 training and evaluation."""
    display_name: str
    default_model_name: str
    semeval_dir: str
    report_filename: str
    use_adafactor: bool = False
    use_fp16: bool = True
    default_lr: float = 3.5e-5
    default_batch_size: int = 16
    default_weight_decay: float = 0.01
    default_accum_steps: int = 1
    default_max_source_len: int = 256
    default_max_target_len: int = 216
    optuna_lr_low: float = 1.5e-5
    optuna_lr_high: float = 6.0e-5
    optuna_batch_choices: Tuple[int, ...] = (16,)
    tie_word_embeddings: Optional[bool] = None
    gradient_checkpointing: bool = False

    @property
    def default_checkpoints_dir(self) -> str:
        return os.path.join(self.semeval_dir, "finetune", "checkpoints")

    @property
    def default_output_dir(self) -> str:
        return os.path.join(self.default_checkpoints_dir, "best_aste_model")

    @property
    def default_report_file(self) -> str:
        return os.path.join(self.semeval_dir, "test", "benchmark_reports", self.report_filename)


def seed_everything(seed: int = RANDOM_SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def seed_worker(worker_id: int) -> None:
    worker_seed = (RANDOM_SEED + worker_id) % 2**32
    np.random.seed(worker_seed)
    random.seed(worker_seed)


def get_file_md5(filepath: str) -> str:
    if not os.path.exists(filepath):
        return "not_found"
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            md5.update(chunk)
    return md5.hexdigest()


def get_git_commit_sha() -> str:
    try:
        return (
            subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, stderr=subprocess.DEVNULL)
            .decode()
            .strip()
        )
    except Exception:
        return "unknown"


class Seq2SeqSemEvalDataset(Dataset):
    """Dataset converting SemEval V2 / aste_v3_format index triplets to Seq2Seq examples."""

    def __init__(
        self,
        data_path: str,
        tokenizer,
        max_source_len: int = 256,
        max_target_len: int = 160,
    ):
        self.tokenizer = tokenizer
        self.max_source_len = max_source_len
        self.max_target_len = max_target_len
        self.samples: List[Dict[str, Any]] = []

        for idx, item in enumerate(load_semeval_v2_items(data_path)):
            seq2seq_target = format_semeval_v2_seq2seq_target(item["semeval_triplets"])
            self.samples.append({
                "index": idx,
                "id": item["id"],
                "input_text": item["sentence"],
                "target_text": seq2seq_target,
                "semeval_triplets": item["semeval_triplets"],
            })

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        item = self.samples[idx]
        s_enc = self.tokenizer(
            item["input_text"],
            max_length=self.max_source_len,
            padding=False,
            truncation=True,
            return_tensors=None,
        )
        t_enc = self.tokenizer(
            item["target_text"],
            max_length=self.max_target_len,
            padding=False,
            truncation=True,
            return_tensors=None,
        )
        return {
            "index": idx,
            "input_ids": s_enc["input_ids"],
            "attention_mask": s_enc["attention_mask"],
            "labels": t_enc["input_ids"],
        }


def seq2seq_collate_fn(batch: List[Dict[str, Any]], pad_token_id: int) -> Dict[str, Any]:
    input_ids = [torch.tensor(x["input_ids"], dtype=torch.long) for x in batch]
    attention_mask = [torch.tensor(x["attention_mask"], dtype=torch.long) for x in batch]
    labels = [torch.tensor(x["labels"], dtype=torch.long) for x in batch]

    return {
        "indices": [x["index"] for x in batch],
        "input_ids": torch.nn.utils.rnn.pad_sequence(input_ids, batch_first=True, padding_value=pad_token_id),
        "attention_mask": torch.nn.utils.rnn.pad_sequence(attention_mask, batch_first=True, padding_value=0),
        "labels": torch.nn.utils.rnn.pad_sequence(labels, batch_first=True, padding_value=-100),
    }


def _compute_loss(logits: torch.Tensor, labels: torch.Tensor, label_smoothing: float) -> torch.Tensor:
    loss_fn = nn.CrossEntropyLoss(ignore_index=-100, label_smoothing=label_smoothing)
    return loss_fn(logits.view(-1, logits.size(-1)), labels.view(-1))


def evaluate_seq2seq_split(
    model,
    loader: DataLoader,
    tokenizer,
    dataset: Seq2SeqSemEvalDataset,
    device: torch.device,
    max_target_len: int = 160,
    num_beams: int = 1,
    use_amp: bool = True,
    label_smoothing: float = 0.0,
) -> Tuple[float, Dict[str, Any]]:
    """Evaluate teacher-forced loss and greedy/beam-decoded Strict SemEval V2 metrics."""
    model.eval()
    total_loss = 0.0
    steps = 0
    all_gold: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]] = []
    all_pred: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]] = []

    with torch.no_grad():
        for batch in loader:
            in_ids = batch["input_ids"].to(device, non_blocking=True)
            att_m = batch["attention_mask"].to(device, non_blocking=True)
            labs = batch["labels"].to(device, non_blocking=True)

            with torch.amp.autocast("cuda", enabled=use_amp):
                out = model(input_ids=in_ids, attention_mask=att_m, labels=labs)
                loss = _compute_loss(out.logits, labs, label_smoothing) if label_smoothing > 0 else out.loss
                gen_ids = model.generate(
                    input_ids=in_ids,
                    attention_mask=att_m,
                    max_length=max_target_len,
                    num_beams=num_beams,
                    early_stopping=(num_beams > 1),
                    use_cache=True,
                )

            total_loss += loss.item()
            steps += 1

            decoded = tokenizer.batch_decode(gen_ids, skip_special_tokens=True)
            for idx, pred_str in zip(batch["indices"], decoded):
                all_gold.append(dataset.samples[idx]["semeval_triplets"])
                all_pred.append(parse_semeval_v2_string(pred_str))

    avg_loss = round(total_loss / max(1, steps), 4)
    metrics = compute_semeval_v2_metrics(all_gold, all_pred)
    return avg_loss, metrics


def _build_model(model_name: str, cfg: Seq2SeqConfig, device: torch.device):
    kwargs: Dict[str, Any] = {}
    if cfg.tie_word_embeddings is not None:
        kwargs["tie_word_embeddings"] = cfg.tie_word_embeddings
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name, **kwargs)
    if cfg.gradient_checkpointing:
        model.config.use_cache = False
        model.gradient_checkpointing_enable()
    return model.to(device)


def run_training_cycle(
    cfg: Seq2SeqConfig,
    model_name: str,
    train_ds: Seq2SeqSemEvalDataset,
    val_ds: Seq2SeqSemEvalDataset,
    tokenizer,
    device: torch.device,
    epochs: int,
    batch_size: int,
    learning_rate: float,
    weight_decay: float,
    label_smoothing: float = 0.1,
    accum_steps: int = 1,
    warmup_ratio: float = 0.1,
    patience: int = 5,
    save_dir: Optional[str] = None,
    trial_prefix: str = "",
) -> Dict[str, Any]:
    seed_everything(RANDOM_SEED)
    g = torch.Generator()
    g.manual_seed(RANDOM_SEED)

    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
    train_loader = DataLoader(
        train_ds,
        batch_size=batch_size,
        shuffle=True,
        num_workers=2,
        pin_memory=device.type == "cuda",
        generator=g,
        worker_init_fn=seed_worker,
        collate_fn=lambda b: seq2seq_collate_fn(b, pad_id),
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=device.type == "cuda",
        collate_fn=lambda b: seq2seq_collate_fn(b, pad_id),
    )

    model = _build_model(model_name, cfg, device)
    use_amp = cfg.use_fp16 and device.type == "cuda"

    if cfg.use_adafactor:
        optimizer = Adafactor(
            model.parameters(),
            lr=learning_rate,
            weight_decay=weight_decay,
            scale_parameter=False,
            relative_step=False,
            warmup_init=False,
        )
    else:
        optimizer = torch.optim.AdamW(
            model.parameters(), lr=learning_rate, weight_decay=weight_decay
        )

    steps_per_epoch = max(1, (len(train_loader) + accum_steps - 1) // accum_steps)
    total_steps = steps_per_epoch * epochs
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(warmup_ratio * total_steps),
        num_training_steps=total_steps,
    )
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    best_val_f1 = -1.0
    best_val_loss = float("inf")
    best_epoch = -1
    best_metrics: Dict[str, Any] = {}
    patience_counter = 0
    history: List[Dict[str, Any]] = []

    for epoch in range(1, epochs + 1):
        ep_t0 = time.time()
        model.train()
        train_loss = 0.0
        step_count = 0
        optimizer.zero_grad()

        for step, batch in enumerate(train_loader):
            in_ids = batch["input_ids"].to(device, non_blocking=True)
            att_m = batch["attention_mask"].to(device, non_blocking=True)
            labs = batch["labels"].to(device, non_blocking=True)

            with torch.amp.autocast("cuda", enabled=use_amp):
                out = model(input_ids=in_ids, attention_mask=att_m, labels=labs)
                raw_loss = _compute_loss(out.logits, labs, label_smoothing) if label_smoothing > 0 else out.loss
                loss = raw_loss / accum_steps

            scaler.scale(loss).backward()
            train_loss += raw_loss.item()
            step_count += 1

            if (step + 1) % accum_steps == 0 or (step + 1) == len(train_loader):
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                scale_before = scaler.get_scale()
                scaler.step(optimizer)
                scaler.update()
                if scale_before <= scaler.get_scale():
                    scheduler.step()
                optimizer.zero_grad()

        avg_train_loss = round(train_loss / max(1, step_count), 4)
        val_loss, val_m = evaluate_seq2seq_split(
            model=model,
            loader=val_loader,
            tokenizer=tokenizer,
            dataset=val_ds,
            device=device,
            max_target_len=train_ds.max_target_len,
            num_beams=1,
            use_amp=use_amp,
            label_smoothing=label_smoothing,
        )
        val_f1 = val_m["Triplet_Strict_Match"]["F1"]
        dur = round(time.time() - ep_t0, 2)

        is_best = val_f1 > best_val_f1
        if is_best:
            best_val_f1 = val_f1
            best_val_loss = val_loss
            best_epoch = epoch
            best_metrics = val_m
            patience_counter = 0
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)
                model.save_pretrained(save_dir)
                tokenizer.save_pretrained(save_dir)
        else:
            patience_counter += 1

        em = val_m["Empty_Samples"]
        history.append({
            "epoch": epoch,
            "train_loss": avg_train_loss,
            "val_loss": val_loss,
            "val_triplet_f1": val_f1,
            "val_aspect_f1": val_m["Aspect_Span"]["F1"],
            "val_opinion_f1": val_m["Opinion_Span"]["F1"],
            "val_macro_pol_f1": val_m["Macro_Polarity_F1"],
            "empty_rejection_acc": em["Empty_Rejection_Accuracy"],
            "empty_hallucinated": em["Empty_Hallucinated"],
            "duration_sec": dur,
        })

        print(
            f"{trial_prefix}Epoch {epoch:02d}/{epochs:02d} [{dur}s] | "
            f"Train Loss: {avg_train_loss:.4f} | Val Loss: {val_loss:.4f} | "
            f"Val Triplet F1: {val_f1:.2f}% | Asp F1: {val_m['Aspect_Span']['F1']:.2f}% | "
            f"Opn F1: {val_m['Opinion_Span']['F1']:.2f}% | "
            f"Empty Reject: {em['Empty_Rejection_Accuracy']:.1f}% (halluc={em['Empty_Hallucinated']}/{em['Empty_Gold']}) {'⭐' if is_best else ''}",
            flush=True,
        )

        if patience > 0 and patience_counter >= patience:
            print(f"{trial_prefix}🛑 Early stopping at epoch {epoch:02d} (best epoch {best_epoch:02d}, Val F1 {best_val_f1:.2f}%)", flush=True)
            break

    del model, optimizer, scheduler, scaler
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()

    return {
        "best_epoch": best_epoch,
        "best_val_f1": best_val_f1,
        "best_val_loss": best_val_loss,
        "best_metrics": best_metrics,
        "stopped_early": patience > 0 and patience_counter >= patience,
        "history": history,
    }


def evaluate_checkpoint(
    cfg: Seq2SeqConfig,
    checkpoint_dir: str,
    test_file_or_dir: str,
    output_report: str,
    device_str: str = "cuda",
    batch_size: int = 16,
    num_beams: int = 4,
    max_source_len: Optional[int] = None,
    max_target_len: Optional[int] = None,
) -> Dict[str, Any]:
    if not os.path.exists(checkpoint_dir):
        raise FileNotFoundError(f"Missing checkpoint directory: {checkpoint_dir}")

    test_file = resolve_test_file(test_file_or_dir)
    device = torch.device(device_str if (torch.cuda.is_available() and "cuda" in device_str) else "cpu")

    src_len = max_source_len or cfg.default_max_source_len
    tgt_len = max_target_len or cfg.default_max_target_len

    tokenizer = AutoTokenizer.from_pretrained(checkpoint_dir)
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
    model = AutoModelForSeq2SeqLM.from_pretrained(checkpoint_dir).to(device)
    model.eval()

    test_ds = Seq2SeqSemEvalDataset(test_file, tokenizer, max_source_len=src_len, max_target_len=tgt_len)
    test_loader = DataLoader(
        test_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=device.type == "cuda",
        collate_fn=lambda b: seq2seq_collate_fn(b, pad_id),
    )

    t0 = time.time()
    use_amp = cfg.use_fp16 and device.type == "cuda"
    test_loss, metrics = evaluate_seq2seq_split(
        model=model,
        loader=test_loader,
        tokenizer=tokenizer,
        dataset=test_ds,
        device=device,
        max_target_len=tgt_len,
        num_beams=num_beams,
        use_amp=use_amp,
        label_smoothing=0.0,
    )
    dur = round(time.time() - t0, 2)

    metrics["model_name"] = cfg.default_model_name
    metrics["format"] = "semeval_v2"
    metrics["test_file"] = test_file
    metrics["Test_Loss"] = test_loss
    metrics["Evaluation_Time_Seconds"] = dur
    metrics["Samples_Per_Second"] = round(len(test_ds) / max(0.001, dur), 2)

    os.makedirs(os.path.dirname(output_report), exist_ok=True)
    with open(output_report, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    tm = metrics["Triplet_Strict_Match"]
    am = metrics["Aspect_Span"]
    om = metrics["Opinion_Span"]
    em = metrics["Empty_Samples"]
    print("\n" + "=" * 72)
    print(f"📊 TEST REPORT: {cfg.display_name} ({len(test_ds)} samples | {test_file})")
    print("=" * 72)
    print(f"  • Triplet Strict Match : F1={tm['F1']:.2f}% | P={tm['Precision']:.2f}% | R={tm['Recall']:.2f}% [{tm['Correct']}/{tm['Gold']}]")
    print(f"  • Aspect Span          : F1={am['F1']:.2f}% | P={am['Precision']:.2f}% | R={am['Recall']:.2f}%")
    print(f"  • Opinion Span         : F1={om['F1']:.2f}% | P={om['Precision']:.2f}% | R={om['Recall']:.2f}%")
    print(f"  • Macro Polarity F1    : {metrics['Macro_Polarity_F1']:.2f}%")
    print(f"  • Empty [] Rejection   : {em['Empty_Rejection_Accuracy']:.2f}% ({em['Empty_Correct']}/{em['Empty_Gold']} | halluc={em['Empty_Hallucinated']} | F1={em['Empty_Rejection_F1']:.2f}%)")
    for pol in ("NEG", "POS", "NEU"):
        ps = metrics["Polarity_Per_Class"][pol]
        print(f"    - [{pol}] F1={ps['F1']:.2f}% (P={ps['Precision']:.2f}%, R={ps['Recall']:.2f}%, Gold={ps['Gold']}, Pred={ps['Predicted']})")
    print(f"  ✓ Saved report -> {output_report}")
    print("=" * 72)
    return metrics


def _save_meta(
    cfg: Seq2SeqConfig,
    output_dir: str,
    model_name: str,
    train_file: str,
    val_file: str,
    test_file: str,
    res: Dict[str, Any],
    hparams: Dict[str, Any],
) -> None:
    meta = {
        "model_name": model_name,
        "format": "semeval_v2",
        "random_seed": RANDOM_SEED,
        "selection_criterion": "validation_strict_semeval_triplet_f1",
        "best_epoch": res["best_epoch"],
        "best_val_triplet_f1": res["best_val_f1"],
        "best_val_loss": res["best_val_loss"],
        "stopped_early": res["stopped_early"],
        "hyperparameters": hparams,
        "git_commit_sha": get_git_commit_sha(),
        "dataset_md5": {
            "train": get_file_md5(train_file),
            "dev": get_file_md5(val_file),
            "test": get_file_md5(test_file),
        },
        "history": res["history"],
    }
    with open(os.path.join(output_dir, "training_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


def run_train_cli(cfg: Seq2SeqConfig) -> None:
    parser = argparse.ArgumentParser(description=f"Fine-tune {cfg.display_name} on aste_v3_format")
    parser.add_argument("--model_name", type=str, default=cfg.default_model_name)
    parser.add_argument("--data_dir", type=str, default=DEFAULT_ASTE_V3_DIR)
    parser.add_argument("--output_dir", type=str, default=cfg.default_output_dir)
    parser.add_argument("--batch_size", type=int, default=cfg.default_batch_size)
    parser.add_argument("--learning_rate", type=float, default=cfg.default_lr)
    parser.add_argument("--weight_decay", type=float, default=cfg.default_weight_decay)
    parser.add_argument("--label_smoothing", type=float, default=0.1)
    parser.add_argument("--accum_steps", type=int, default=cfg.default_accum_steps)
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--warmup_ratio", type=float, default=0.1)
    parser.add_argument("--max_source_len", type=int, default=cfg.default_max_source_len)
    parser.add_argument("--max_target_len", type=int, default=cfg.default_max_target_len)
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    device = torch.device(args.device if (torch.cuda.is_available() and "cuda" in args.device) else "cpu")
    train_file, val_file, test_file = resolve_split_files(args.data_dir)
    tokenizer = AutoTokenizer.from_pretrained(args.model_name)

    train_ds = Seq2SeqSemEvalDataset(train_file, tokenizer, args.max_source_len, args.max_target_len)
    val_ds = Seq2SeqSemEvalDataset(val_file, tokenizer, args.max_source_len, args.max_target_len)

    print("=" * 80)
    print(f"🚀 TRAIN {cfg.display_name} (SEMEVAL V2 / aste_v3_format)")
    print(f"  • Device     : {device}")
    print(f"  • Train/Dev  : {len(train_ds):,} / {len(val_ds):,} ({args.data_dir})")
    print(f"  • Output Dir : {args.output_dir}")
    print("=" * 80)

    res = run_training_cycle(
        cfg=cfg,
        model_name=args.model_name,
        train_ds=train_ds,
        val_ds=val_ds,
        tokenizer=tokenizer,
        device=device,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        label_smoothing=args.label_smoothing,
        accum_steps=args.accum_steps,
        warmup_ratio=args.warmup_ratio,
        patience=args.patience,
        save_dir=args.output_dir,
    )
    _save_meta(
        cfg,
        args.output_dir,
        args.model_name,
        train_file,
        val_file,
        test_file,
        res,
        {
            "batch_size": args.batch_size,
            "learning_rate": args.learning_rate,
            "weight_decay": args.weight_decay,
            "label_smoothing": args.label_smoothing,
            "accum_steps": args.accum_steps,
        },
    )


def run_tune_and_train_cli(cfg: Seq2SeqConfig) -> None:
    parser = argparse.ArgumentParser(description=f"Optuna + Fine-tune {cfg.display_name} on aste_v3_format")
    parser.add_argument("--model_name", type=str, default=cfg.default_model_name)
    parser.add_argument("--data_dir", type=str, default=DEFAULT_ASTE_V3_DIR)
    parser.add_argument("--checkpoints_dir", type=str, default=cfg.default_checkpoints_dir)
    parser.add_argument("--output_report", type=str, default=cfg.default_report_file)
    parser.add_argument("--n_trials", type=int, default=3)
    parser.add_argument("--trial_epochs", type=int, default=5)
    parser.add_argument("--final_epochs", type=int, default=25)
    parser.add_argument("--final_patience", type=int, default=5)
    parser.add_argument("--skip_optuna", action="store_true")
    parser.add_argument("--max_source_len", type=int, default=cfg.default_max_source_len)
    parser.add_argument("--max_target_len", type=int, default=cfg.default_max_target_len)
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    device = torch.device(args.device if (torch.cuda.is_available() and "cuda" in args.device) else "cpu")
    train_file, dev_file, test_file = resolve_split_files(args.data_dir)
    tokenizer = AutoTokenizer.from_pretrained(args.model_name)

    train_ds = Seq2SeqSemEvalDataset(train_file, tokenizer, args.max_source_len, args.max_target_len)
    dev_ds = Seq2SeqSemEvalDataset(dev_file, tokenizer, args.max_source_len, args.max_target_len)

    os.makedirs(args.checkpoints_dir, exist_ok=True)
    best_dir = os.path.join(args.checkpoints_dir, "best_aste_model")
    optuna_path = os.path.join(args.checkpoints_dir, "optuna_study.json")

    print("=" * 80)
    print(f"🚀 OPTUNA + FULL TRAINING: {cfg.display_name} (aste_v3_format)")
    print(f"  • Device     : {device}")
    print(f"  • Train/Dev  : {len(train_ds):,} / {len(dev_ds):,}")
    print("=" * 80)

    if args.skip_optuna and os.path.exists(optuna_path):
        with open(optuna_path, "r", encoding="utf-8") as f:
            best_params = json.load(f)["best_params"]
    else:
        optuna.logging.set_verbosity(optuna.logging.INFO)

        def objective(trial: optuna.Trial) -> float:
            lr = trial.suggest_float("learning_rate", cfg.optuna_lr_low, cfg.optuna_lr_high, log=True)
            wd = trial.suggest_float("weight_decay", 1e-3, 5e-2, log=True)
            bs = trial.suggest_categorical("batch_size", list(cfg.optuna_batch_choices))
            prefix = f"[Trial {trial.number + 1}/{args.n_trials} lr={lr:.2e} wd={wd:.3f} bs={bs}] "
            res = run_training_cycle(
                cfg=cfg,
                model_name=args.model_name,
                train_ds=train_ds,
                val_ds=dev_ds,
                tokenizer=tokenizer,
                device=device,
                epochs=args.trial_epochs,
                batch_size=bs,
                learning_rate=lr,
                weight_decay=wd,
                accum_steps=cfg.default_accum_steps,
                patience=args.trial_epochs,
                save_dir=None,
                trial_prefix=prefix,
            )
            return res["best_val_f1"]

        study = optuna.create_study(direction="maximize", study_name=f"{cfg.display_name}_semeval_v2")
        study.optimize(objective, n_trials=args.n_trials)
        best_params = study.best_params
        with open(optuna_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "best_trial_number": study.best_trial.number + 1,
                    "best_score": study.best_value,
                    "best_params": best_params,
                    "all_trials": [
                        {"number": t.number + 1, "value": t.value, "params": t.params}
                        for t in study.trials
                    ],
                },
                f,
                indent=2,
                ensure_ascii=False,
            )

    final_res = run_training_cycle(
        cfg=cfg,
        model_name=args.model_name,
        train_ds=train_ds,
        val_ds=dev_ds,
        tokenizer=tokenizer,
        device=device,
        epochs=args.final_epochs,
        batch_size=int(best_params["batch_size"]),
        learning_rate=float(best_params["learning_rate"]),
        weight_decay=float(best_params["weight_decay"]),
        accum_steps=cfg.default_accum_steps,
        patience=args.final_patience,
        save_dir=best_dir,
        trial_prefix="[Full Train] ",
    )
    _save_meta(cfg, best_dir, args.model_name, train_file, dev_file, test_file, final_res, best_params)

    evaluate_checkpoint(
        cfg=cfg,
        checkpoint_dir=best_dir,
        test_file_or_dir=test_file,
        output_report=args.output_report,
        device_str=str(device),
        batch_size=int(best_params["batch_size"]),
        max_source_len=args.max_source_len,
        max_target_len=args.max_target_len,
    )


def run_eval_cli(cfg: Seq2SeqConfig) -> None:
    parser = argparse.ArgumentParser(description=f"Evaluate {cfg.display_name} on SemEval V2 / aste_v3_format")
    parser.add_argument("--checkpoint_dir", type=str, default=cfg.default_output_dir)
    parser.add_argument("--test_file", type=str, default=DEFAULT_ASTE_V3_TEST_FILE)
    parser.add_argument("--output_report", type=str, default=cfg.default_report_file)
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--num_beams", type=int, default=4)
    parser.add_argument("--max_source_len", type=int, default=cfg.default_max_source_len)
    parser.add_argument("--max_target_len", type=int, default=cfg.default_max_target_len)
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    evaluate_checkpoint(
        cfg=cfg,
        checkpoint_dir=args.checkpoint_dir,
        test_file_or_dir=args.test_file,
        output_report=args.output_report,
        device_str=args.device,
        batch_size=args.batch_size,
        num_beams=args.num_beams,
        max_source_len=args.max_source_len,
        max_target_len=args.max_target_len,
    )
