"""Run all training steps in order."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from training.priority.generate_data import generate_priority_data
from training.priority.preprocess import preprocess_priority_data
from training.priority.train import train_priority_model
from training.priority.evaluate import evaluate_priority_model

from training.eta.generate_data import generate_eta_data
from training.eta.preprocess import preprocess_eta_data
from training.eta.train import train_eta_model
from training.eta.evaluate import evaluate_eta_model

def main():
    print("=== PRIORITY MODEL PIPELINE ===")
    generate_priority_data()
    preprocess_priority_data()
    train_priority_model()
    evaluate_priority_model()
    
    print("\n=== ETA MODEL PIPELINE ===")
    generate_eta_data()
    preprocess_eta_data()
    train_eta_model()
    evaluate_eta_model()
    
    print("\nALL TRAINING PIPELINES COMPLETE.")

if __name__ == "__main__":
    main()
