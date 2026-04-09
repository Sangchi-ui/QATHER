import pandas as pd
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from .config import DATASET_PATH, MODEL_PATH

class SecurityClassifier:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model_path = MODEL_PATH

    def train_model(self):
        """Trains the AI model using generated dataset."""
        if not os.path.exists(DATASET_PATH):
            print("Dataset not found. Run dataset_generator.py first.")
            return

        print(f"Loading data from {DATASET_PATH}...")
        df = pd.read_csv(DATASET_PATH)
        
        # Features (Exclude 'label' and 'eavesdropping_present' which is ground truth cheat)
        X = df[["qber_raw", "noise_level", "packet_loss", "beam_gain", "distance_metric"]]
        y = df["label"]
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        print("Training Random Forest Classifier...")
        self.model.fit(X_train, y_train)
        
        # Evaluate
        preds = self.model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        print(f"Model Accuracy: {acc:.4f}")
        print("Classification Report:\n", classification_report(y_test, preds))
        
        # Save
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"Model saved to {self.model_path}")

    def load_model(self):
        """Loads the trained model from disk."""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            return True
        return False

    def predict(self, features):
        """
        Real-time prediction.
        features: [qber, noise, packet_loss, beam_gain, distance]
        """
        # Ensure 2D array
        features_2d = [features]
        prediction = self.model.predict(features_2d)[0]
        return prediction

if __name__ == "__main__":
    ai = SecurityClassifier()
    ai.train_model()
