"""Synthetic Data Pipeline - Complete Workflow

Orchestrates fit → generate → evaluate workflow
"""

from src.generator import UniversalGenerator
from src.validator import DataEvaluator
import pandas as pd


class SyntheticPipeline:
    """End-to-end pipeline for synthetic data generation and validation."""
    
    def __init__(self, noise_scale=1.0):
        """
        Initialize pipeline.
        
        Args:
            noise_scale: Noise level for generator (1.0=default, <1.0=higher fidelity)
        """
        self.generator = UniversalGenerator(noise_scale=noise_scale)
        self.evaluator = DataEvaluator()
        self.real_data = None
        self.synthetic_data = None
        self.metrics = {}
    
    def fit(self, df: pd.DataFrame):
        """Train generator on real data."""
        print(f"📊 Fitting generator on {df.shape[0]} samples, {df.shape[1]} features...")
        self.real_data = df.copy()
        self.generator.fit(df)
    
    def generate(self, n_samples: int) -> pd.DataFrame:
        """Generate synthetic data."""
        print(f"\n🔄 Generating {n_samples} synthetic samples...")
        self.synthetic_data = self.generator.generate(n_samples)
        print(f"✅ Generated: {self.synthetic_data.shape}")
        return self.synthetic_data
    
    def evaluate(self, target_col=None) -> dict:
        """Evaluate synthetic data quality."""
        if self.synthetic_data is None:
            raise ValueError("Generate data first!")
        
        print(f"\n📈 Evaluating quality metrics...")
        self.metrics = self.evaluator.evaluate(
            self.real_data, self.synthetic_data, target_col
        )
        
        # Print report
        self.evaluator.print_report(self.metrics)
        return self.metrics
    
    def run(self, df: pd.DataFrame, n_samples: int, target_col=None) -> pd.DataFrame:
        """Complete pipeline: fit → generate → evaluate."""
        print("\n" + "="*60)
        print("SYNTHETIC DATA GENERATION PIPELINE")
        print("="*60)
        
        self.fit(df)
        self.generate(n_samples)
        self.evaluate(target_col)
        
        print("\n✅ Pipeline complete!")
        return self.synthetic_data
