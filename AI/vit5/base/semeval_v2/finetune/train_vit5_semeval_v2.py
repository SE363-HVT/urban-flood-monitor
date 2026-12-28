#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fine-tuning entrypoint for ViT5-Base (`VietAI/vit5-base`) on SemEval V2 / aste_v3_format."""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SEMEVAL_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(SEMEVAL_DIR))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.seq2seq_semeval_v2 import Seq2SeqConfig, run_train_cli

VIT5_BASE_CFG = Seq2SeqConfig(
    display_name="ViT5 Base",
    default_model_name="VietAI/vit5-base",
    semeval_dir=SEMEVAL_DIR,
    report_filename="vit5_base_semeval_v2_report.json",
    use_adafactor=False,
    use_fp16=False,
    default_lr=1e-4,
    default_batch_size=4,
    default_weight_decay=0.01,
    default_accum_steps=4,
    default_max_source_len=256,
    default_max_target_len=216,
    optuna_lr_low=3e-5,
    optuna_lr_high=3e-4,
    optuna_batch_choices=(4,),
    gradient_checkpointing=True,
    default_target_mode="surface",
    default_num_beams=4,
    default_eval_batch_size=4,
    surface_delimiter="::",
)


if __name__ == "__main__":
    run_train_cli(VIT5_BASE_CFG)
