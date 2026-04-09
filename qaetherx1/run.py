import argparse
import sys
import time
from qaetherx1.dataset_generator import DatasetGenerator
from qaetherx1.ai_model import SecurityClassifier
from qaetherx1.simulation import SimulationEngine
from qaetherx1.visualization import Plotter
from qaetherx1.config import TRAINING_SAMPLES

def main():
    parser = argparse.ArgumentParser(description="Q-AETHER-X1: Quantum-AI Security Framework")
    parser.add_argument('--train', action='store_true', help='Generate data and train AI model')
    parser.add_argument('--simulate', action='store_true', help='Run real-time simulation')
    parser.add_argument('--auto', action='store_true', help='Train model then start simulation')
    parser.add_argument('--steps', type=int, default=50, help='Number of simulation steps to run for graphs')
    
    args = parser.parse_args()
    
    # Defaults
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)

    if args.train or args.auto:
        print("=== STAGE 1: Data Generation & Training ===")
        gen = DatasetGenerator()
        gen.generate_data(samples=TRAINING_SAMPLES)
        
        ai = SecurityClassifier()
        ai.train_model()
        print("Training Complete.\n")
        
        if not args.auto:
            return

    if args.simulate or args.auto:
        print("=== STAGE 2: Real-Time Simulation ===")
        sim = SimulationEngine()
        plotter = Plotter()
        
        history = []
        
        try:
            # We run a fixed number of steps to generate graphs, or infinite if user wants?
            # For "Research Paper", we need accumulated data. Let's run fixed steps.
            print(f"Running {args.steps} steps for data collection...")
            
            for i in range(args.steps):
                res = sim.run_step(i+1)
                history.append(res)
                
                print(f"[Step {res['step']}] QBER: {res['qber']:.3f} | AI: {res['ai_prediction']} | Action: {res['action']}")
                time.sleep(0.1) # Fast simulation for graph gen
            
            print("\nSimulation Finished. Generating Graphs...")
            plotter.generate_all_plots(history)
            
        except KeyboardInterrupt:
            print("\nStopped. Generating partial graphs...")
            plotter.generate_all_plots(history)

if __name__ == "__main__":
    main()
