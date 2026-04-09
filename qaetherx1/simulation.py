import time
import numpy as np
import random
from .config import NUM_QUBITS, USER_INDEX_LIST, CELL_INDEX_LIST, SIMULATION_DELAY
from .quantum_layer import QuantumChannel
from .wireless_layer import WirelessChannel
from .ai_model import SecurityClassifier
from .decision_engine import AdaptiveController

class SimulationEngine:
    def __init__(self):
        self.quantum = QuantumChannel(NUM_QUBITS)
        self.wireless = WirelessChannel()
        self.ai = SecurityClassifier()
        self.controller = AdaptiveController()
        
        # Load AI if available
        if not self.ai.load_model():
            print("Warning: AI Model not found. Predictions will be random/untrained.")

    def run_step(self, step_id):
        """
        Runs a single simulation step (one burst of qubits).
        Returns a dict of metrics for this step.
        """
        # 1. Randomize Environment
        # Simulation: Sometimes we inject Eve, sometimes high noise
        # This logic is for demo purposes to show the AI detecting changes
        
        scenario_prob = np.random.rand()
        if scenario_prob < 0.10:
            # Eve Attack Scenario
            is_eavesdropping = True
            base_noise = 0.05
        elif scenario_prob < 0.25:
            # High Interference
            is_eavesdropping = False
            base_noise = 0.25
        else:
            # Normal
            is_eavesdropping = False
            base_noise = 0.02
            
        eve_prob = 1.0 if is_eavesdropping else 0.0

        # 2. Quantum Layer
        qc_list, alice_bits, alice_bases = self.quantum.prepare_qubits()
        noisy_qc_list, _, _ = self.quantum.apply_noise_and_eve(qc_list, base_noise, eve_prob)
        bob_results, bob_bases = self.quantum.measure_qubits(noisy_qc_list)
        sifted_key, qber_raw, _ = self.quantum.sift_keys(alice_bases, bob_bases, alice_bits, bob_results)

        # 3. Wireless Layer (Beamforming)
        user_idx = random.choice(USER_INDEX_LIST)
        cell_idx = random.choice(CELL_INDEX_LIST)
        
        qber_final, beam_gain, lobe_type = self.wireless.apply_beamforming_effect(qber_raw, user_idx, cell_idx)
        qber_observed, noise_level_obs, packet_loss = self.wireless.apply_channel_effects(qber_final)
        
        # 4. AI Inference
        # Features: [qber, noise, packet_loss, beam_gain, distance]
        dist_metric = abs(user_idx - cell_idx)
        features = [qber_observed, noise_level_obs, 1 if packet_loss else 0, beam_gain, dist_metric]
        
        ai_prediction = self.ai.predict(features)
        
        # 5. Decision
        action, action_details = self.controller.decide_action(ai_prediction)
        
        # Calculate Secure Key Rate
        # R = Sifted_Len * (1 - 2*h(QBER))
        if qber_observed >= 0.11: # Threshold (approx 11% for BB84)
            skr = 0.0
        else:
            # Binary Entropy H(x) = -x log2(x) - (1-x) log2(1-x)
            if qber_observed == 0:
                h_qber = 0
            else:
                h_qber = -qber_observed * np.log2(qber_observed) - (1-qber_observed) * np.log2(1-qber_observed)
            
            fraction = 1.0 - (2.0 * h_qber)
            skr = max(0.0, len(sifted_key) * fraction)

        # 6. Result Packet
        result = {
            "step": step_id,
            "qber": round(qber_observed, 4),
            "noise": round(noise_level_obs, 4),
            "secure_key_rate": round(skr, 2),
            "eve_present": is_eavesdropping,
            "ai_prediction": ai_prediction,
            "action": action,
            "packet_loss": packet_loss,
            "beam_gain": beam_gain,
            "lobe": lobe_type,
            "user_idx": user_idx,
            "cell_idx": cell_idx
        }
        
        return result

    def start_real_time_loop(self, delay=SIMULATION_DELAY):
        step = 0
        try:
            print("Starting Real-Time Simulation Loop... (Ctrl+C to stop)")
            while True:
                step += 1
                res = self.run_step(step)
                
                print(f"Step {step}: QBER={res['qber']} | Noise={res['noise']} | PRED={res['ai_prediction']} --> ACTION={res['action']}")
                if res['eve_present']:
                    print("   [!] ACTUAL ATTACK HAPPENING")
                
                time.sleep(delay)
                
        except KeyboardInterrupt:
            print("Simulation stopped.")
