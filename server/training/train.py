"""Shim: use ``python -m training.train sft`` or ``training.train.sft``."""

from training.train.sft import main

if __name__ == "__main__":
    main()
