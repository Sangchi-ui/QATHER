import csv
import numpy as np
import random
import os
from .config import DATASET_PATH, TRAINING_SAMPLES, NUM_QUBITS, USER_INDEX_LIST, CELL_INDEX_LIST
from .quantum_layer import QuantumChannel
from .wireless_layer import WirelessChannel

class DatasetGenerator:
    def __init__(self):
        self.quantum = QuantumChannel(n_qubits=NUM_QUBITS)
        self.wireless = WirelessChannel()
        self.output_path = DATASET_PATH

    def generate_data(self, samples=TRAINING_SAMPLES):
        """Generates synthetic data for AI training."""
        print(f"Generating {samples} samples for training...")
        
        headers = ["qber_raw", "noise_level", "packet_loss", "beam_gain", "distance_metric", "eavesdropping_present", "label"]
        data_rows = []

        for _ in range(samples):
            # 1. Randomize Environment
            is_eavesdropping = np.random.rand() < 0.3 # 30% chance of Eve
            eve_prob = 1.0 if is_eavesdropping else 0.0
            
            base_noise = np.random.uniform(0.0, 0.2) # Random base noise
            
            # 2. Run Quantum Layer
            qc_list, alice_bits, alice_bases = self.quantum.prepare_qubits()
            noisy_qc_list, eaves_indices, _ = self.quantum.apply_noise_and_eve(qc_list, base_noise, eve_prob)
            bob_results, bob_bases = self.quantum.measure_qubits(noisy_qc_list)
            _, qber_raw, _ = self.quantum.sift_keys(alice_bases, bob_bases, alice_bits, bob_results)
            
            # 3. Simulate Wireless Context (Beamforming)
            user_idx = random.choice(USER_INDEX_LIST)
            cell_idx = random.choice(CELL_INDEX_LIST)
            
            # Apply beamforming
            qber_final, beam_gain, lobe_type = self.wireless.apply_beamforming_effect(qber_raw, user_idx, cell_idx)
            
            # Apply other wireless effects (packet loss, interference)
            # Note: For training, we want the inputs the AI *sees*
            qber_observed, noise_level_obs, packet_loss = self.wireless.apply_channel_effects(qber_final)
            
            # 4. Determine Label
            # Logic: If Eve is present -> "Eavesdropping"
            # Else if Noise is high or BeamGain is low causing high QBER -> "High Noise" / "Poor Channel"
            # Else -> "Secure"
            
            if is_eavesdropping:
                label = "Eavesdropping"
            elif qber_observed > 0.15 or packet_loss: # Threshold
                label = "High_Noise_Interference"
            else:
                label = "Secure"

            # Feature Vector
            row = [
                round(qber_observed, 4),
                round(noise_level_obs, 4),
                1 if packet_loss else 0,
                round(beam_gain, 2),
                abs(user_idx - cell_idx), # Simple distance metric mockup
                1 if is_eavesdropping else 0, # Note: This is GROUND TRUTH, don't use for training input, but keep in dataset for verification
                label
            ]
            data_rows.append(row)

        # Save to CSV
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data_rows)
            
        print(f"Dataset saved to {self.output_path}")

if __name__ == "__main__":
    gen = DatasetGenerator()
    gen.generate_data()
