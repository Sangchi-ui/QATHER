import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import Aer
from qiskit_aer.noise import NoiseModel, depolarizing_error, phase_damping_error
from .config import NUM_QUBITS

class QuantumChannel:
    def __init__(self, n_qubits=NUM_QUBITS):
        self.n_qubits = n_qubits
        self.backend = Aer.get_backend('qasm_simulator')

    def prepare_qubits(self):
        """Alice prepares qubits with random bits and random bases."""
        alice_bits = np.random.randint(2, size=self.n_qubits)
        alice_bases = np.random.randint(2, size=self.n_qubits) # 0 for Z basis (+), 1 for X basis (x)
        qc_list = []

        for i in range(self.n_qubits):
            qc = QuantumCircuit(1, 1)
            qr = qc.qregs[0]
            cr = qc.cregs[0]
            
            # Encode bit
            if alice_bits[i] == 1:
                qc.x(0)
            
            # Encode basis
            if alice_bases[i] == 1:
                qc.h(0) # Switch to X basis
            
            qc_list.append(qc)
            
        return qc_list, alice_bits, alice_bases

    def apply_noise_and_eve(self, qc_list, noise_level, eve_prob=0.0):
        """
        Simulates channel noise and potential eavesdropping.
        noise_level: Probability of error (depolarizing/phase damping)
        eve_prob: Probability that Eve measures the qubit.
        """
        noisy_qc_list = []
        
        # Define Noise Model (Environmental / Wireless simulation)
        noise_model = NoiseModel()
        
        # Depolarizing noise (random bit flips + phase flips)
        error_depol = depolarizing_error(noise_level, 1)
        
        # Phase damping (decoherence)
        error_phase = phase_damping_error(noise_level)
        
        # Combine errors for 'id' (idle) gate to avoid "already exists" warning
        error_idle = error_depol.compose(error_phase)
        
        # Apply combined error to identity/idle
        noise_model.add_all_qubit_quantum_error(error_idle, ['id'])
        
        # Apply only depolarizing error to active gates
        noise_model.add_all_qubit_quantum_error(error_depol, ['u1', 'u2', 'u3'])

        # Eve Simulation
        eavesdropped_indices = []
        
        for i, qc in enumerate(qc_list):
            # Eve Intercepts?
            if np.random.rand() < eve_prob:
                eavesdropped_indices.append(i)
                # Eve measures in random basis
                eve_basis = np.random.randint(2)
                if eve_basis == 1:
                    qc.h(0)
                qc.measure(0, 0)
                # Eve prepares new qubit state based on measurement (Intercept-Resend)
                # Note: This simplifies; in real qiskit simulation, measurement collapses state. 
                # We can just reset and reprepare if we want full intercept-resend logic, 
                # but measurement acts as collapse already.
                if eve_basis == 1:
                    qc.h(0) # Rotate back if needed? Actually measurement collapses it to 0 or 1 in that basis.
                            # If Eve guessed basis wrong, she sends noise. 
                            # If she measured, state is collapsed.
            
            noisy_qc_list.append(qc)

        return noisy_qc_list, eavesdropped_indices, noise_model

    def measure_qubits(self, qc_list, noise_model=None):
        """Bob measures qubits in random bases."""
        bob_bases = np.random.randint(2, size=self.n_qubits)
        bob_results = []
        
        for i, qc in enumerate(qc_list):
            if bob_bases[i] == 1:
                qc.h(0) # Switch to X basis for measurement
            
            qc.measure(0, 0)
            
            # Execute
            # Using basic simulator for single shot per qubit
            result = self.backend.run(qc, shots=1, noise_model=noise_model).result()
            counts = result.get_counts(qc)
            measured_bit = int(list(counts.keys())[0])
            bob_results.append(measured_bit)
            
        return bob_results, bob_bases

    def sift_keys(self, alice_bases, bob_bases, alice_bits, bob_results):
        """Sift keys: keep bits where bases matched."""
        sifted_key = []
        match_indices = []
        
        for i in range(len(alice_bases)):
            if alice_bases[i] == bob_bases[i]:
                sifted_key.append(bob_results[i])
                match_indices.append(i)
                
        # Calculate QBER on the sifted key (in real life we reveal a subset, here we calculate on all for simulation)
        errors = 0
        key_len = len(sifted_key)
        
        if key_len == 0:
            return [], 0.0, match_indices

        # Compare with Alice's original bits for QBER calculation
        # (This implies we know Alice's bits - standard in simulation)
        for idx in match_indices:
            if alice_bits[idx] != bob_results[idx]:
                errors += 1
                
        qber = errors / key_len
        return sifted_key, qber, match_indices
