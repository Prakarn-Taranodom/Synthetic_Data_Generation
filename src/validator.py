"""Synthetic Data Validator - Phase 4 Implementation

This module was extracted from phase_1_prototype.py DataEvaluator class.
Provides multiple quality metrics for synthetic data.
"""

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
import warnings

warnings.filterwarnings('ignore')


class DataEvaluator:
    """Comprehensive quality evaluation for synthetic data."""
    
    @staticmethod
    def frobenius(df_real, df_syn) -> float:
        """
        Frobenius norm of correlation matrix difference.
        
        Measures structural integrity (how well correlations are preserved).
        Lower values are better.
        
        Returns:
            float: Frobenius norm (NaN if <2 numeric columns)
        """
        num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols) < 2:
            return float('nan')
        
        corr_real = df_real[num_cols].corr()
        corr_syn = df_syn[num_cols].corr()
        frob = float(np.linalg.norm(corr_real - corr_syn))
        return frob
    
    @staticmethod
    def ks_mean(df_real, df_syn) -> float:
        """
        Mean Kolmogorov-Smirnov statistic across numeric columns.
        
        Tests distribution similarity. Lower values are better.
        p-value > 0.05 suggests no significant difference.
        
        Returns:
            float: Average KS statistic (NaN if no numeric columns)
        """
        stats = []
        for col in df_real.select_dtypes(include=[np.number]).columns:
            if col in df_syn.columns:
                stat, p_value = ks_2samp(
                    df_real[col].dropna(),
                    df_syn[col].dropna()
                )
                stats.append(stat)
        
        return float(np.mean(stats)) if stats else float('nan')
    
    @staticmethod
    def auto_detect_target(df: pd.DataFrame) -> str:
        """Auto-select numeric column with highest variance."""
        num_cols = df.select_dtypes(include=[np.number]).columns
        if len(num_cols) == 0:
            raise ValueError("No numeric columns found")
        return df[num_cols].var().idxmax()
    
    @staticmethod
    def tstr_r2(df_real, df_syn, target_col=None) -> float:
        """
        Train on Synthetic, Test on Real (TSTR).
        
        Trains a model on synthetic data and tests on real data.
        Measures practical utility. Higher R² is better.
        
        Args:
            df_real: Real data for testing
            df_syn: Synthetic data for training
            target_col: Target column (auto-detected if None)
        
        Returns:
            float: R² score (NaN if no valid features)
        """
        if target_col is None:
            target_col = DataEvaluator.auto_detect_target(df_real)
        
        num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
        feat_cols = [c for c in num_cols if c != target_col]
        
        if not feat_cols:
            return float('nan')
        
        # Train model on synthetic data
        model = RandomForestRegressor(
            n_estimators=50, random_state=42, n_jobs=-1
        )
        model.fit(df_syn[feat_cols], df_syn[target_col])
        
        # Test on real data
        preds = model.predict(df_real[feat_cols])
        r2 = r2_score(df_real[target_col], preds)
        return float(r2)
    
    @staticmethod
    def evaluate(df_real, df_syn, target_col=None) -> dict:
        """
        Comprehensive evaluation with all metrics.
        
        Returns:
            dict with keys: 'frobenius', 'ks_mean', 'tstr_r2'
        """
        return {
            'frobenius': DataEvaluator.frobenius(df_real, df_syn),
            'ks_mean': DataEvaluator.ks_mean(df_real, df_syn),
            'tstr_r2': DataEvaluator.tstr_r2(df_real, df_syn, target_col),
        }
    
    @staticmethod
    def print_report(metrics: dict):
        """Print formatted evaluation report."""
        print("\n" + "="*50)
        print("SYNTHETIC DATA EVALUATION REPORT")
        print("="*50)
        print(f"Frobenius Norm:  {metrics['frobenius']:.4f}  (↓ lower = better)")
        print(f"KS Mean:         {metrics['ks_mean']:.4f}  (↓ lower = better)")
        print(f"TSTR R²:         {metrics['tstr_r2']:.4f}  (↑ higher = better)")
        print("="*50)
