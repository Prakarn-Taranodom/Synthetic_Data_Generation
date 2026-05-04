"""
Full Benchmark Script - Run benchmark on 10 datasets with visualization
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from src.generator import UniversalGenerator
from src.validator import DataEvaluator
from src.utils import load_all_datasets


def run_benchmark(n_synthetic=1000, noise_scale=0.8):
    """
    Run benchmark on all datasets
    
    Args:
        n_synthetic: Number of synthetic samples to generate
        noise_scale: Noise level for generator
        
    Returns:
        tuple: (results_df, errors_df)
    """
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
            
            # Align columns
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


def plot_benchmark(results_df, output_path='outputs/plots/benchmark_full.png'):
    """
    Plot benchmark results
    
    Args:
        results_df: DataFrame with benchmark results
        output_path: Path to save plot
    """
    fig = plt.figure(figsize=(14, 5))
    gs = gridspec.GridSpec(1, 2, figure=fig, wspace=0.35)

    names = results_df['Dataset']
    x = np.arange(len(names))
    w = 0.55

    # Frobenius (lower = better)
    ax1 = fig.add_subplot(gs[0])
    bars = ax1.bar(x, results_df['Frobenius'], width=w, color='#3B8BD4', alpha=0.85)
    ax1.set_title('Frobenius Norm  (↓ lower = better)', fontsize=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
    ax1.set_ylabel('Frobenius Norm')
    ax1.axhline(results_df['Frobenius'].mean(), color='coral', lw=1.5,
                linestyle='--', label=f"mean={results_df['Frobenius'].mean():.2f}")
    ax1.legend(fontsize=9)
    for bar, val in zip(bars, results_df['Frobenius']):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                 f'{val:.2f}', ha='center', va='bottom', fontsize=8)

    # TSTR R² (higher = better)
    ax2 = fig.add_subplot(gs[1])
    colors = ['#1D9E75' if v >= 0.5 else '#D85A30' for v in results_df['TSTR_R2']]
    bars2 = ax2.bar(x, results_df['TSTR_R2'], width=w, color=colors, alpha=0.85)
    ax2.set_title('TSTR R²  (↑ higher = better)', fontsize=12)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
    ax2.set_ylabel('R² Score')
    ax2.set_ylim(-0.1, 1.05)
    ax2.axhline(0.5, color='gray', lw=1, linestyle=':', label='threshold 0.5')
    ax2.legend(fontsize=9)
    for bar, val in zip(bars2, results_df['TSTR_R2']):
        ax2.text(bar.get_x() + bar.get_width()/2,
                 max(bar.get_height(), 0) + 0.01,
                 f'{val:.2f}', ha='center', va='bottom', fontsize=8)

    plt.suptitle('Synthetic Data Benchmark — 10 Datasets', fontsize=13, y=1.02)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\n✅ Plot saved: {output_path}")
    plt.show()


if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎯 FULL BENCHMARK - 10 Datasets")
    print("="*80)
    
    # Run benchmark
    results_df, errors_df = run_benchmark(n_synthetic=1000, noise_scale=0.8)
    
    # Display summary
    print("\n" + "="*80)
    print("📊 SUMMARY TABLE")
    print("="*80)
    print(results_df.to_string(index=False))
    
    # Statistics
    print("\n" + "="*80)
    print("📈 OVERALL STATISTICS")
    print("="*80)
    print(f"Average Frobenius Norm: {results_df['Frobenius'].mean():.4f}")
    print(f"Average KS Mean:        {results_df['KS_mean'].mean():.4f}")
    print(f"Average TSTR R²:        {results_df['TSTR_R2'].mean():.4f}")
    print(f"\nBest TSTR R²:  {results_df.loc[results_df['TSTR_R2'].idxmax(), 'Dataset']} ({results_df['TSTR_R2'].max():.4f})")
    print(f"Worst TSTR R²: {results_df.loc[results_df['TSTR_R2'].idxmin(), 'Dataset']} ({results_df['TSTR_R2'].min():.4f})")
    
    # Plot
    plot_benchmark(results_df)
    
    # Save CSV
    results_df.to_csv('outputs/tables/benchmark_full_results.csv', index=False)
    print(f"\n✅ Results saved: outputs/tables/benchmark_full_results.csv")
    
    print("\n" + "="*80)
    print("✅ BENCHMARK COMPLETE!")
    print("="*80)
