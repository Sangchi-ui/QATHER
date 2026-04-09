import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os

class Plotter:
    def __init__(self, output_dir="results"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        # Set style for research paper
        # plt.style.use('seaborn-v0_8-paper') # Removed seaborn style reliance
        plt.rcParams['font.family'] = 'serif'
        plt.rcParams['figure.figsize'] = (10, 6)

    def generate_all_plots(self, history_data):
        """
        history_data: List of metrics dictionaries from simulation.
        """
        if not history_data:
            print("No data to plot.")
            return

        df = pd.DataFrame(history_data)
        
        # 1. QBER vs Time (Noise Impact)
        self.plot_qber_timeline(df)
        
        # 2. AI Confusion/Detection Timeline
        self.plot_ai_timeline(df)

        # 3. Secure Key Rate vs Interference
        self.plot_secure_key_rate_vs_noise(df)
        
        # 4. Confusion Matrix
        self.plot_confusion_matrix(df)
        
        # Removed unrequested plots
        # self.plot_beamforming_analysis(df)
        # self.plot_resource_allocation(df)
        
        print(f"Graphs saved to {self.output_dir}/")

    def plot_qber_timeline(self, df):
        plt.figure(figsize=(10, 5))
        plt.plot(df['step'], df['qber'], label='Effective QBER', color='black', linewidth=1.5)
        plt.plot(df['step'], df['noise'], label='Wireless Noise', color='gray', linestyle='--')
        plt.axhline(y=0.15, color='red', linestyle=':', label='Security Threshold')
        
        # Highlight attacks
        attacks = df[df['eve_present'] == True]
        if not attacks.empty:
            plt.scatter(attacks['step'], attacks['qber'], color='red', marker='x', label='Eve Attack')

        plt.xlabel("Simulation Step")
        plt.ylabel("Error Rate / Noise Level")
        plt.title("Q-AETHER-X1: QBER Dynamics under Noise & Attacks")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/qber_analysis.png", dpi=300)
        plt.close()

    def plot_secure_key_rate_vs_noise(self, df):
        plt.figure(figsize=(8, 6))
        # Scatter plot for SKR vs Noise
        plt.scatter(df['noise'], df['secure_key_rate'], alpha=0.6, c='green', edgecolors='k')
        
        # Trend line (optional, simple polyfit)
        if len(df) > 1:
            z = np.polyfit(df['noise'], df['secure_key_rate'], 2)
            p = np.poly1d(z)
            xaxis = np.linspace(df['noise'].min(), df['noise'].max(), 100)
            plt.plot(xaxis, p(xaxis), "r--", label="Trend")

        plt.xlabel("Wireless Noise Level")
        plt.ylabel("Secure Key Rate (bits/burst)")
        plt.title("Secure Key Rate vs Interference")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/key_rate_analysis.png", dpi=300)
        plt.close()

    def plot_confusion_matrix(self, df):
        from sklearn.metrics import confusion_matrix
        
        # Define Ground Truth Labels
        def get_ground_truth(row):
            if row['eve_present']:
                return "Eavesdropping"
            elif row['noise'] > 0.15: # Threshold approximating High Noise scenario
                return "High_Noise_Interference"
            else:
                return "Secure"

        y_true = df.apply(get_ground_truth, axis=1)
        y_pred = df['ai_prediction']
        
        labels = ["Secure", "High_Noise_Interference", "Eavesdropping"]
        cm = confusion_matrix(y_true, y_pred, labels=labels)
        
        # Plot Heatmap manually with Matplotlib to avoid seaborn dependency
        fig, ax = plt.subplots(figsize=(7, 6))
        cax = ax.matshow(cm, cmap='Blues')
        fig.colorbar(cax)

        ax.set_xticks(np.arange(len(labels)))
        ax.set_yticks(np.arange(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha="left")
        ax.set_yticklabels(labels)
        
        plt.xlabel('Predicted Label')
        plt.ylabel('True Label')
        plt.title('Confusion Matrix: Channel State Classification')

        # Annotate
        for i in range(len(labels)):
            for j in range(len(labels)):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center", color="black")

        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/confusion_matrix.png", dpi=300)
        plt.close()

    def plot_ai_timeline(self, df):
        plt.figure(figsize=(10, 4))
        
        # Map labels to numeric for plotting
        label_map = {"Secure": 0, "High_Noise_Interference": 1, "Eavesdropping": 2}
        
        # Ensure mapping works even if some labels are missing in prediction
        df['ai_numeric'] = df['ai_prediction'].map(label_map).fillna(-1)
        
        plt.step(df['step'], df['ai_numeric'], where='post', color='blue')
        plt.yticks([0, 1, 2], ["Secure", "High Noise", "Eavesdropping"])
        plt.xlabel("Simulation Step")
        plt.title("Adaptive Security Decision Timeline")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/ai_decisions.png", dpi=300)
        plt.close()

    def plot_beamforming_analysis(self, df):
        plt.figure(figsize=(8, 6))
        
        # Scatter of Beam Gain vs QBER
        # Matplotlib equivalent of scatterplot with hue (manually handle categories)
        
        if 'lobe' in df.columns:
            lobes = df['lobe'].unique()
            colors = plt.cm.viridis(np.linspace(0, 1, len(lobes)))
            
            for i, lobe in enumerate(lobes):
                subset = df[df['lobe'] == lobe]
                plt.scatter(subset['beam_gain'], subset['qber'], label=lobe, color=colors[i], alpha=0.7)
                
            plt.legend(title="Antenna Lobe")

        plt.xlabel("Beamforming Gain")
        plt.ylabel("Resulting QBER")
        plt.title("Impact of Beamforming Alignment on QBER")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/beamforming_impact.png", dpi=300)
        plt.close()

    def plot_resource_allocation(self, df):
        plt.figure(figsize=(8, 6))
        
        # Heatmap of User Index vs Cell Index
        ct = pd.crosstab(df['user_idx'], df['cell_idx'])
        
        if not ct.empty:
            plt.imshow(ct, cmap='Blues', aspect='auto', interpolation='nearest')
            plt.colorbar(label='Count')
            
            # Ticks
            plt.xticks(range(len(ct.columns)), ct.columns)
            plt.yticks(range(len(ct.index)), ct.index)
            
            for i in range(len(ct.index)):
                for j in range(len(ct.columns)):
                    plt.text(j, i, ct.iloc[i, j], ha="center", va="center", color="black")
                    
        plt.title("Multi-Access Resource Allocation Map")
        plt.xlabel("Cell Index")
        plt.ylabel("User Index")
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/resource_allocation.png", dpi=300)
        plt.close()
