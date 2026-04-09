import numpy as np
import random
from .config import (
    WIRELESS_NOISE_STD, INTERFERENCE_LEVEL, PACKET_LOSS_RATE,
    BEAM_GAIN_MAIN_LOBE, BEAM_GAIN_SIDE_LOBE
)

class WirelessChannel:
    def __init__(self):
        self.noise_std = WIRELESS_NOISE_STD
        self.interference_prob = INTERFERENCE_LEVEL
        self.packet_loss_prob = PACKET_LOSS_RATE

    def apply_channel_effects(self, qber_in):
        """
        Simulate the effect of the wireless channel on the quantum signal quality (QBER).
        Since we can't 'transmit' the qubit over wireless, we model the *effect* of wireless 
        parameters (noise, interference) on the resulting Error Rate.
        
        qber_in: The base QBER from the quantum channel (due to Eve/Depolarization).
        Returns: qber_out, current_noise_level, packet_loss_occurred
        """
        
        # 1. Add Gaussian noise to the error rate (simulating signal degradation)
        # Ensure QBER stays in [0, 1]
        noise_spike = np.random.normal(0, self.noise_std)
        current_noise = abs(noise_spike) # Magnitude for reporting
        
        # 2. Burst Interference
        if np.random.rand() < self.interference_prob:
            qber_in += 0.1 # Significant degradation
            current_noise += 0.2
            
        qber_out = qber_in + noise_spike
        qber_out = np.clip(qber_out, 0.0, 1.0)
        
        # 3. Packet Loss
        packet_loss = False
        if np.random.rand() < self.packet_loss_prob:
            packet_loss = True
            qber_out = 1.0 # Signal lost -> Max error / No key
            
        return qber_out, current_noise, packet_loss

    def calculate_beamforming_gain(self, user_index, cell_index):
        """
        Determines the gain based on spatial alignment.
        High Gain (Main Lobe) if User is aligned with Cell.
        Low Gain (Side Lobe) otherwise.
        
        For simulation simplicity:
        - If (user_index + 100) is close to cell_index, we assume alignment.
        - E.g. User 0 connects to Cell 100 or 101? 
        Let's map: User 0 -> Cell 101 (Main Lobe)
                   User 1 -> Cell 102 (Main Lobe)
        """
        # Simple mapping logic for simulation
        target_cell = 101 + (user_index % 2) 
        
        if cell_index == target_cell:
            return BEAM_GAIN_MAIN_LOBE, "Main Lobe"
        else:
            return BEAM_GAIN_SIDE_LOBE, "Side Lobe"

    def apply_beamforming_effect(self, qber, user_idx, cell_idx):
        """
        Modifies QBER based on Beamforming Gain.
        Low gain (Side Lobe) increases Error Rate significantly.
        """
        gain, lobe_type = self.calculate_beamforming_gain(user_idx, cell_idx)
        
        # Apply gain: Higher gain = Lower Error (better signal)
        # We simulate this by reducing the noise component or increasing it.
        # Format: New QBER = QBER / Gain (If gain > 1) ?? 
        # Actually, Gain < 1 usually means attenuation. Here 0.9 is 'good', 0.1 is 'bad'.
        # Let's say: Effective QBER = QBER * (1 / Gain) - Logic: Low gain amplifies noise effect relative to signal.
        
        effective_qber = qber * (1.0 / gain)
        effective_qber = np.clip(effective_qber, 0.0, 1.0)
        
        return effective_qber, gain, lobe_type
