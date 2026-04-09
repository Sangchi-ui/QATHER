class AdaptiveController:
    def __init__(self):
        pass

    def decide_action(self, prediction_label):
        """
        Determines the system action based on AI prediction.
        """
        if prediction_label == "Secure":
            return "CONTINUE_TRANSMISSION", "Normal Operation"
        
        elif prediction_label == "High_Noise_Interference":
            return "ADAPTIVE_CORRECTION", "increasing_error_correction"
        
        elif prediction_label == "Eavesdropping":
            return "BLOCK_CHANNEL", "SECURITY_BREACH_DETECTED_STOPPING_KEY_GEN"
            
        else:
            return "UNKNOWN_STATE", "Holding"
