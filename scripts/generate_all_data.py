"""Run all data generators in sequence."""
import sys
from pathlib import Path

# Add project root to path so we can import modules
sys.path.append(str(Path(__file__).resolve().parents[1]))

from training.priority.generate_data import generate_priority_data
from training.eta.generate_data import generate_eta_data
from training.demand.generate_data import generate_demand_data

def main():
    print("Generating Priority Data...")
    generate_priority_data()
    print("\nGenerating ETA Data...")
    generate_eta_data()
    print("\nGenerating Demand Data...")
    generate_demand_data()
    print("\nAll data generation complete.")

if __name__ == "__main__":
    main()
