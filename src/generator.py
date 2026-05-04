"""Synthetic Data Generator - Phase 3 Implementation

This module was extracted from phase_1_prototype.py UniversalGenerator class.
Uses Chain Rule approach to preserve column correlations.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from pandas.api.types import is_numeric_dtype
import warnings

warnings.filterwarnings('ignore')


class UniversalGenerator:
    """Generate synthetic data using Chain Rule (autoregressive model)."""
    
    def __init__(self, noise_scale=1.0):
        """
        Args:
            noise_scale: Noise multiplier for numeric predictions
                        1.0=default, <1.0=higher fidelity (less noise)
        """
        self.noise_scale = noise_scale
        self.models = {}
        self.noise_std = {}
        self.col_bounds = {}
        self.dtypes = {}
        self.first_col_stats = {}
        self.columns = []

    def validate_input(self, df):
        """Validate input data quality."""
        if df.isnull().values.any():
            missing = df.columns[df.isnull().any()].tolist()
            raise ValueError(f"Missing values in columns: {missing}")
        if len(df) < 50:
            raise ValueError("Need at least 50 rows to learn patterns")

    def fit(self, df: pd.DataFrame):
        """
        Train models on real data using Chain Rule.
        
        For each column i: train P(X_i | X_0, X_1, ..., X_{i-1})
        This preserves correlations between columns.
        """
        self.validate_input(df)
        self.models, self.noise_std, self.col_bounds, self.dtypes = {}, {}, {}, {}
        
        # Sort columns by correlation strength for numerical stability
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
        
        if len(num_cols) >= 2:
            corr_sum = df[num_cols].corr().abs().sum().sort_values(ascending=False)
            ordered = list(corr_sum.index) + cat_cols
        else:
            ordered = num_cols + cat_cols
        
        self.columns = pd.Index(ordered)
        df = df[self.columns]
        
        # Process first column (marginal distribution)
        first_col = self.columns[0]
        self.col_bounds[first_col] = (float(df[first_col].min()), float(df[first_col].max()))
        
        if is_numeric_dtype(df[first_col]):
            self.dtypes[first_col] = 'numeric'
            self.first_col_stats = {
                'mean': float(df[first_col].mean()),
                'std': float(df[first_col].std())
            }
        else:
            self.dtypes[first_col] = 'categorical'
            self.first_col_stats = {
                'probs': df[first_col].value_counts(normalize=True)
            }
        
        # Train conditional models for remaining columns
        for i in range(1, len(self.columns)):
            target = self.columns[i]
            features = list(self.columns[:i])
            is_num = is_numeric_dtype(df[target])
            
            self.dtypes[target] = 'numeric' if is_num else 'categorical'
            self.col_bounds[target] = (float(df[target].min()), float(df[target].max()))
            
            X = df[features]
            y = df[target]
            
            if is_num:
                # Regressor for continuous variables
                model = RandomForestRegressor(
                    n_estimators=50, max_depth=5,
                    random_state=42, n_jobs=-1
                )
                model.fit(X, y)
                residuals = y - model.predict(X)
                self.noise_std[target] = float(np.std(residuals))
            else:
                # Classifier for categorical variables
                model = RandomForestClassifier(
                    n_estimators=50, max_depth=5,
                    random_state=42, n_jobs=-1
                )
                model.fit(X, y)
            
            self.models[target] = model
        
        print(f"✅ Generator fitted: {len(self.columns)} columns")

    def generate(self, n_samples: int) -> pd.DataFrame:
        """Generate n_samples synthetic records."""
        out = pd.DataFrame()
        first_col = self.columns[0]
        
        # Generate first column from marginal distribution
        if self.dtypes[first_col] == 'numeric':
            vals = np.random.normal(
                self.first_col_stats['mean'],
                self.first_col_stats['std'],
                n_samples
            )
            lo, hi = self.col_bounds[first_col]
            out[first_col] = np.clip(vals, lo, hi)
        else:
            probs = self.first_col_stats['probs']
            out[first_col] = np.random.choice(
                probs.index, n_samples, p=probs.values
            )
        
        # Generate remaining columns conditioned on previous columns
        for col in self.columns[1:]:
            col_idx = list(self.columns).index(col)
            feat_cols = list(self.columns[:col_idx])
            X_syn = out[feat_cols]
            lo, hi = self.col_bounds[col]
            
            if self.dtypes[col] == 'numeric':
                # Regression prediction + noise for realism
                pred = self.models[col].predict(X_syn)
                noise = np.random.normal(
                    0, self.noise_std[col] * self.noise_scale, n_samples
                )
                out[col] = np.clip(pred + noise, lo, hi)
            else:
                # Classification with probabilistic sampling
                probs = self.models[col].predict_proba(X_syn)
                classes = self.models[col].classes_
                out[col] = [np.random.choice(classes, p=p) for p in probs]
        
        return out
