# Q-AETHER-X1 Configuration

# Quantum Simulation Constants
NUM_QUBITS = 10  # Number of qubits per burst
EVE_INTERCEPTION_PROB = 0.0  # Initial probability of Eve intercepting
QUANTUM_ERROR_RATE_THRESHOLD = 0.15  # 15% QBER threshold for alert

# Wireless Channel Constants (Simulated)
WIRELESS_NOISE_STD = 0.1  # Standard deviation of Gaussian noise
INTERFERENCE_LEVEL = 0.05  # Probability of interference spiking
PACKET_LOSS_RATE = 0.02  # 2% packet loss

# Quantum Beamforming & Multi-Access
USER_INDEX_LIST = [0, 1, 2, 3]  # Simulated users
CELL_INDEX_LIST = [101, 102]    # Simulated base stations / cells
BEAM_WIDTH_DEGREES = 30         # Beamforming width
BEAM_GAIN_MAIN_LOBE = 0.9       # Signal retention in main lobe
BEAM_GAIN_SIDE_LOBE = 0.1       # Signal retention in side lobes

# AI Model settings
MODEL_PATH = "qaetherx1/security_model.pkl"
DATASET_PATH = "qaetherx1/training_data.csv"
TRAINING_SAMPLES = 1000  # Number of samples for auto-training

# Simulation Control
SIMULATION_DELAY = 1.0  # Seconds between steps
