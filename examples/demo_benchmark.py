"""
Benchmark 10 Datasets - แสดงกราฟ Bar Plot เปรียบเทียบประสิทธิภาพ
"""

import numpy as np
import pandas as pd
import warnings
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.stats import ks_2samp
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.datasets import (
    fetch_california_housing, load_diabetes, load_breast_cancer,
    load_wine, load_iris
)
from sklearn.preprocessing import LabelEncoder
from src.generator import UniversalGenerator
from src.validator import DataEvaluator

warnings.filterwarnings('ignore')


def load_all_datasets():
    """โหลด 10 datasets สำหรับ benchmark"""
    from sklearn.datasets import fetch_openml
    datasets = []

    print("\n📥 Loading datasets...")
    print("─" * 80)

    # 1-5 เดิม (sklearn built-in)
    d = fetch_california_housing()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target
    datasets.append({'name': 'California Housing', 'df': df, 'target': 'Target'})
    print(f"✅ California Housing: {len(df)} rows, {len(df.columns)} cols")

    d = load_diabetes()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target
    datasets.append({'name': 'Diabetes', 'df': df, 'target': 'Target'})
    print(f"✅ Diabetes: {len(df)} rows, {len(df.columns)} cols")

    d = load_wine()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Wine', 'df': df, 'target': 'Target'})
    print(f"✅ Wine: {len(df)} rows, {len(df.columns)} cols")

    d = load_iris()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Iris', 'df': df, 'target': 'Target'})
    print(f"✅ Iris: {len(df)} rows, {len(df.columns)} cols")

    d = load_breast_cancer()
    df = pd.DataFrame(d.data, columns=d.feature_names)
    df['Target'] = d.target.astype(float)
    datasets.append({'name': 'Breast Cancer', 'df': df, 'target': 'Target'})
    print(f"✅ Breast Cancer: {len(df)} rows, {len(df.columns)} cols")

    # 6-10 จาก OpenML
    real_configs = [
        ('titanic', 1, 'survived', ['body', 'boat', 'home.dest', 'name', 'ticket']),
        ('adult', 2, 'class', []),
        ('credit-g', 1, 'class', []),
        ('vehicle', 1, 'Class', []),
        ('bank-marketing', 1, 'y', []),
    ]

    def encode_dataframe(df):
        """แปลง string/categorical columns → int"""
        df = df.copy()
        for col in df.columns:
            if hasattr(df[col], 'cat'):
                df[col] = df[col].astype(str)
            if df[col].dtype == object:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
        return df

    for oml_name, ver, target_col, drop_cols in real_configs:
        try:
            raw = fetch_openml(oml_name, version=ver, as_frame=True, parser='auto')
            df = raw.frame.copy()

            if drop_cols:
                df.drop(columns=[c for c in drop_cols if c in df.columns], inplace=True)

            df.dropna(inplace=True)
            df.reset_index(drop=True, inplace=True)
            df = encode_dataframe(df)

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

    print("─" * 80)
    return datasets


def run_benchmark(n_synthetic=1000, noise_scale=0.8):
    """รัน benchmark ทุก datasets"""
    datasets = load_all_datasets()
    gen = UniversalGenerator(noise_scale=noise_scale)
    results = []
    errors = []

    print(f"\n{'Dataset':<22} {'Rows':>6} {'Cols':>5} {'Frobenius':>10} {'KS mean':>9} {'TSTR R²':>9}")
    print("─" * 68)

    for ds in datasets:
        name, df, target = ds['name'], ds['df'], ds['target']
        try:
            gen.fit(df)
            syn_df = gen.generate(n_synthetic)

            # จัดลำดับคอลัมน์ให้ตรงกัน
            syn_df = syn_df[df.columns]

            assert len(syn_df.columns) == len(df.columns), \
                f"{name}: syn={len(syn_df.columns)} != real={len(df.columns)}"

            frob = DataEvaluator.frobenius(df, syn_df)
            ks = DataEvaluator.ks_mean(df, syn_df)
            r2 = DataEvaluator.tstr_r2(df, syn_df, target_col=target)

            results.append({
                'Dataset': name,
                'Rows': len(df),
                'Cols': len(df.columns),
                'Frobenius': round(frob, 4),
                'KS_mean': round(ks, 4),
                'TSTR_R2': round(r2, 4),
            })
            print(f"{name:<22} {len(df):>6} {len(df.columns):>5} {frob:>10.4f} {ks:>9.4f} {r2:>9.4f}")

        except Exception as e:
            errors.append({'Dataset': name, 'Error': str(e)})
            print(f"{name:<22} ⚠️  SKIPPED — {str(e)[:40]}")

    print("─" * 68)
    if errors:
        print(f"\n⚠️  {len(errors)} dataset(s) skipped: {[e['Dataset'] for e in errors]}")

    return pd.DataFrame(results), pd.DataFrame(errors) if errors else None


def plot_benchmark(results_df):
    """วาด bar chart เปรียบเทียบ Frobenius และ TSTR R² ทุก dataset"""
    
    fig = plt.figure(figsize=(16, 6))
    gs = gridspec.GridSpec(1, 2, figure=fig, wspace=0.3)

    names = results_df['Dataset']
    x = np.arange(len(names))
    w = 0.6

    # ─────────────────────────────────────────────
    # Plot 1: Frobenius Norm (lower = better)
    # ─────────────────────────────────────────────
    ax1 = fig.add_subplot(gs[0])
    bars1 = ax1.bar(x, results_df['Frobenius'], width=w, color='#3498db', alpha=0.85, edgecolor='black')
    
    ax1.set_title('Frobenius Norm  (↓ lower = better)', fontsize=14, fontweight='bold', pad=15)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=40, ha='right', fontsize=10)
    ax1.set_ylabel('Frobenius Norm', fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    
    # เส้นค่าเฉลี่ย
    mean_frob = results_df['Frobenius'].mean()
    ax1.axhline(mean_frob, color='#e74c3c', lw=2, linestyle='--', 
                label=f'Mean = {mean_frob:.2f}')
    ax1.legend(fontsize=10, loc='upper left')
    
    # แสดงค่าบนแท่ง
    for bar, val in zip(bars1, results_df['Frobenius']):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, height + 0.05,
                 f'{val:.2f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    # ─────────────────────────────────────────────
    # Plot 2: TSTR R² (higher = better)
    # ─────────────────────────────────────────────
    ax2 = fig.add_subplot(gs[1])
    
    # สีตามเกณฑ์: เขียว (≥0.7), เหลือง (0.4-0.7), แดง (<0.4)
    colors = []
    for v in results_df['TSTR_R2']:
        if v >= 0.7:
            colors.append('#27ae60')  # เขียว
        elif v >= 0.4:
            colors.append('#f39c12')  # เหลือง
        else:
            colors.append('#e74c3c')  # แดง
    
    bars2 = ax2.bar(x, results_df['TSTR_R2'], width=w, color=colors, alpha=0.85, edgecolor='black')
    
    ax2.set_title('TSTR R²  (↑ higher = better)', fontsize=14, fontweight='bold', pad=15)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=40, ha='right', fontsize=10)
    ax2.set_ylabel('R² Score', fontsize=12, fontweight='bold')
    ax2.set_ylim(-0.1, 1.05)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    
    # เส้นเกณฑ์
    ax2.axhline(0.7, color='#27ae60', lw=1.5, linestyle=':', label='Good (≥0.7)', alpha=0.7)
    ax2.axhline(0.4, color='#f39c12', lw=1.5, linestyle=':', label='Fair (≥0.4)', alpha=0.7)
    ax2.legend(fontsize=10, loc='lower left')
    
    # แสดงค่าบนแท่ง
    for bar, val in zip(bars2, results_df['TSTR_R2']):
        height = max(bar.get_height(), 0)
        ax2.text(bar.get_x() + bar.get_width()/2, height + 0.02,
                 f'{val:.2f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    # ─────────────────────────────────────────────
    # Title และบันทึก
    # ─────────────────────────────────────────────
    plt.suptitle('Synthetic Data Benchmark — 10 Datasets', 
                 fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    
    filename = 'benchmark_10_datasets.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"\n✅ กราฟถูกบันทึกเป็น: {filename}")
    plt.show()


def plot_ks_mean(results_df):
    """วาด bar chart สำหรับ KS Mean"""
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    names = results_df['Dataset']
    x = np.arange(len(names))
    w = 0.6
    
    # สีตามเกณฑ์: เขียว (<0.2), เหลือง (0.2-0.4), แดง (>0.4)
    colors = []
    for v in results_df['KS_mean']:
        if v < 0.2:
            colors.append('#27ae60')
        elif v < 0.4:
            colors.append('#f39c12')
        else:
            colors.append('#e74c3c')
    
    bars = ax.bar(x, results_df['KS_mean'], width=w, color=colors, alpha=0.85, edgecolor='black')
    
    ax.set_title('KS Mean — Distribution Similarity  (↓ lower = better)', 
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=40, ha='right', fontsize=10)
    ax.set_ylabel('KS Statistic (Mean)', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    # เส้นเกณฑ์
    ax.axhline(0.2, color='#27ae60', lw=1.5, linestyle=':', label='Good (<0.2)', alpha=0.7)
    ax.axhline(0.4, color='#f39c12', lw=1.5, linestyle=':', label='Fair (<0.4)', alpha=0.7)
    ax.legend(fontsize=10, loc='upper left')
    
    # แสดงค่าบนแท่ง
    for bar, val in zip(bars, results_df['KS_mean']):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 0.01,
                f'{val:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    filename = 'benchmark_ks_mean.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"✅ กราฟถูกบันทึกเป็น: {filename}")
    plt.show()


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎯 BENCHMARK: 10 Datasets Comparison")
    print("="*80)
    
    # รัน benchmark
    results_df, errors_df = run_benchmark(n_synthetic=1000, noise_scale=0.8)
    
    # แสดงตารางสรุป
    print("\n" + "="*80)
    print("📊 SUMMARY TABLE")
    print("="*80)
    print(results_df.to_string(index=False))
    
    # สถิติโดยรวม
    print("\n" + "="*80)
    print("📈 OVERALL STATISTICS")
    print("="*80)
    print(f"Average Frobenius Norm: {results_df['Frobenius'].mean():.4f}")
    print(f"Average KS Mean:        {results_df['KS_mean'].mean():.4f}")
    print(f"Average TSTR R²:        {results_df['TSTR_R2'].mean():.4f}")
    print(f"\nBest TSTR R²:  {results_df.loc[results_df['TSTR_R2'].idxmax(), 'Dataset']} ({results_df['TSTR_R2'].max():.4f})")
    print(f"Worst TSTR R²: {results_df.loc[results_df['TSTR_R2'].idxmin(), 'Dataset']} ({results_df['TSTR_R2'].min():.4f})")
    
    # วาดกราฟ
    print("\n" + "="*80)
    print("🎨 GENERATING PLOTS")
    print("="*80)
    
    plot_benchmark(results_df)
    plot_ks_mean(results_df)
    
    # บันทึก CSV
    results_df.to_csv('benchmark_results.csv', index=False)
    print(f"\n✅ ตารางถูกบันทึกเป็น: benchmark_results.csv")
    
    print("\n" + "="*80)
    print("✅ BENCHMARK COMPLETE!")
    print("="*80)
    print("\n📁 Output files:")
    print("   - benchmark_10_datasets.png (Frobenius + TSTR R²)")
    print("   - benchmark_ks_mean.png (KS Mean)")
    print("   - benchmark_results.csv (ตารางข้อมูล)")
    print("="*80)
