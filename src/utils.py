"""
Utility Functions - Helper functions for data loading and preprocessing
"""

import pandas as pd
import numpy as np
from sklearn.datasets import (
    fetch_california_housing, load_diabetes, load_breast_cancer,
    load_wine, load_iris, fetch_openml
)
from sklearn.preprocessing import LabelEncoder


def load_all_datasets():
    """
    Load 10 datasets for benchmarking
    
    Returns:
        list: List of dictionaries with keys: 'name', 'df', 'target'
    """
    datasets = []

    # 1-5: Built-in sklearn datasets
    d = fetch_california_housing()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target
    datasets.append({'name': 'California Housing', 'df': df, 'target': 'Target'})

    d = load_diabetes()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target
    datasets.append({'name': 'Diabetes', 'df': df, 'target': 'Target'})

    d = load_wine()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Wine', 'df': df, 'target': 'Target'})

    d = load_iris()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Iris', 'df': df, 'target': 'Target'})

    d = load_breast_cancer()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Breast Cancer', 'df': df, 'target': 'Target'})

    # 6-10: OpenML datasets
    real_configs = [
        ('titanic', 1, 'survived', ['body', 'boat', 'home.dest', 'name', 'ticket']),
        ('adult', 2, 'class', []),
        ('credit-g', 1, 'class', []),
        ('vehicle', 1, 'Class', []),
        ('bank-marketing', 1, 'y', []),
    ]

    for oml_name, ver, target_col, drop_cols in real_configs:
        try:
            raw = fetch_openml(oml_name, version=ver, as_frame=True, parser='auto')
            df = raw.frame.copy()

            if drop_cols:
                df.drop(columns=[c for c in drop_cols if c in df.columns], inplace=True)

            df.dropna(inplace=True)
            df.reset_index(drop=True, inplace=True)
            df = encode_categorical(df)

            if target_col not in df.columns:
                target_col = df.columns[-1]

            if len(df) > 5000:
                df = df.sample(5000, random_state=42).reset_index(drop=True)

            if len(df) < 50:
                print(f"⚠️  {oml_name}: skipped (only {len(df)} rows)")
                continue

            datasets.append({
                'name': oml_name.capitalize(),
                'df': df,
                'target': target_col
            })
            print(f"✅ {oml_name.capitalize()}: {len(df)} rows, {len(df.columns)} cols")

        except Exception as e:
            print(f"⚠️  {oml_name}: skipped ({str(e)[:50]}...)")

    return datasets


def encode_categorical(df):
    """
    Encode categorical columns to numeric using LabelEncoder
    
    Args:
        df: DataFrame with mixed types
        
    Returns:
        DataFrame with all numeric columns
    """
    df = df.copy()
    for col in df.columns:
        if hasattr(df[col], 'cat'):
            df[col] = df[col].astype(str)
        if df[col].dtype == object:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
    return df


def validate_dataframe(df):
    """
    Validate DataFrame for synthetic data generation
    
    Args:
        df: Input DataFrame
        
    Raises:
        ValueError: If validation fails
    """
    if df.isnull().values.any():
        missing = df.columns[df.isnull().any()].tolist()
        raise ValueError(f"Missing values in columns: {missing}")
    
    if len(df) < 50:
        raise ValueError("Dataset too small. Need at least 50 rows.")
    
    print("✅ Data validation passed")


def align_columns(df_real, df_synthetic):
    """
    Align synthetic data columns to match real data
    
    Args:
        df_real: Real DataFrame
        df_synthetic: Synthetic DataFrame
        
    Returns:
        DataFrame with aligned columns
    """
    cols_order = df_real.columns.tolist()
    return df_synthetic[cols_order]
