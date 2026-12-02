#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SemEval V2 Test Split Evaluation for BARTpho Syllable Base on aste_v3_format."""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FINETUNE_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "finetune")
if FINETUNE_DIR not in sys.path:
    sys.path.insert(0, FINETUNE_DIR)

from train_bartpho_semeval_v2 import BARTPHO_SYLLABLE_CFG
from AI.adapters.seq2seq_semeval_v2 import run_eval_cli


if __name__ == "__main__":
    run_eval_cli(BARTPHO_SYLLABLE_CFG)
