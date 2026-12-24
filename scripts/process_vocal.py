#!/usr/bin/env python3
"""Usage: python scripts/process_vocal.py input.wav output.wav"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aura_v.cli import main

if __name__ == "__main__":
    main()
