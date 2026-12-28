#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fine-tuning entrypoint for BARTpho Syllable Base on SemEval V2 / aste_v3_format."""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SEMEVAL_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(SEMEVAL_DIR))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.seq2seq_semeval_v2 import Seq2SeqConfig, run_train_cli

BARTPHO_SYLLABLE_CFG = Seq2SeqConfig(
    display_name="BARTpho Syllable Base",
    default_model_name="vinai/bartpho-syllable-base",
    semeval_dir=SEMEVAL_DIR,
    report_filename="bartpho_syllable_semeval_v2_report.json",
    use_adafactor=False,
    use_fp16=True,
    default_lr=3.87e-5,
    default_batch_size=8,
    default_weight_decay=0.0087,
    default_accum_steps=2,
    optuna_lr_low=1.5e-5,
    optuna_lr_high=6.0e-5,
    optuna_batch_choices=(8,),
    default_target_mode="surface",
    default_num_beams=4,
)


if __name__ == "__main__":
    run_train_cli(BARTPHO_SYLLABLE_CFG)
