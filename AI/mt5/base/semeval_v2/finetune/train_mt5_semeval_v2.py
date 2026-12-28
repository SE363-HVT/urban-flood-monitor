#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fine-tuning entrypoint for mT5-Base on SemEval V2 / aste_v3_format."""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SEMEVAL_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(SEMEVAL_DIR))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.seq2seq_semeval_v2 import Seq2SeqConfig, run_train_cli

MT5_BASE_CFG = Seq2SeqConfig(
    display_name="mT5 Base",
    default_model_name="google/mt5-base",
    semeval_dir=SEMEVAL_DIR,
    report_filename="mt5_base_semeval_v2_report.json",
    use_adafactor=True,
    use_fp16=False,
    default_lr=3e-4,
    default_batch_size=2,
    default_weight_decay=0.01,
    default_accum_steps=8,
    default_max_source_len=256,
    default_max_target_len=192,
    optuna_lr_low=1e-4,
    optuna_lr_high=5e-4,
    optuna_batch_choices=(2,),
    tie_word_embeddings=False,
    gradient_checkpointing=True,
    default_target_mode="surface",
    default_num_beams=4,
    default_eval_batch_size=2,
)


if __name__ == "__main__":
    run_train_cli(MT5_BASE_CFG)
