# Q-AETHER-X1: Quantum-AI Security Framework

This project simulates a Quantum Key Distribution (QKD) network secured by an AI-driven adaptive controller. It generates research-quality plots for QBER, Secure Key Rate, and Security Decision Timelines.

## mostly used commands

You can run the project using the following command:

```bash
# Auto mode: Trains the AI model first, then runs the simulation
python -m qaetherx1.run --auto --steps 100
```

## Modes of Operation

### 1. Training Only
Generate a dataset and train the Random Forest security classifier.
```bash
python -m qaetherx1.run --train
```

### 2. Simulation Only
Run the real-time simulation (requires a trained model).
```bash
python -m qaetherx1.run --simulate --steps 50
```

### 3. Automatic Full Run
Train the model and immediately run the simulation.
```bash
python -m qaetherx1.run --auto --steps 200
```

## Output
Results are saved in the `results/` directory:
- `qber_analysis.png`: QBER vs Noise Level
- `key_rate_analysis.png`: Secure Key Rate vs Interference
- `confusion_matrix.png`: AI Classification Performance
- `ai_decisions.png`: Timeline of Adapter Security Decisions
