#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Optuna + Full Fine-tuning + Test Evaluation for ViT5-Base on SemEval V2."""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from train_vit5_semeval_v2 import VIT5_BASE_CFG
from AI.adapters.seq2seq_semeval_v2 import run_tune_and_train_cli


if __name__ == "__main__":
    run_tune_and_train_cli(VIT5_BASE_CFG)
