"""Runs evaluation suite."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from evaluation.run_evaluation import main as run_eval

def main():
    print("Running master evaluation...")
    run_eval()
    print("Evaluation complete.")

if __name__ == "__main__":
    main()
