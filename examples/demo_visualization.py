"""
Visualization Demo - แสดงกราฟและตารางเปรียบเทียบข้อมูลจริงกับสังเคราะห์
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import fetch_california_housing
from src.pipeline import SyntheticPipeline
from src.validator import DataEvaluator
from scipy.stats import ks_2samp

# ตั้งค่า style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 10)
plt.rcParams['font.size'] = 10

def plot_correlation_heatmaps(df_real, df_synthetic, dataset_name="Dataset"):
    """สร้างกราฟ Correlation Heatmaps แยกต่างหาก"""
    num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    # Real Data Correlation
    corr_real = df_real[num_cols].corr()
    sns.heatmap(corr_real, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                square=True, ax=axes[0], cbar_kws={'shrink': 0.8})
    axes[0].set_title('Real Data Correlation', fontsize=14, fontweight='bold')
    
    # Synthetic Data Correlation
    corr_syn = df_synthetic[num_cols].corr()
    sns.heatmap(corr_syn, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                square=True, ax=axes[1], cbar_kws={'shrink': 0.8})
    axes[1].set_title('Synthetic Data Correlation', fontsize=14, fontweight='bold')
    
    # Absolute Difference
    corr_diff = np.abs(corr_real - corr_syn)
    sns.heatmap(corr_diff, annot=True, fmt='.2f', cmap='Reds',
                square=True, ax=axes[2], cbar_kws={'shrink': 0.8})
    axes[2].set_title('Absolute Difference', fontsize=14, fontweight='bold')
    
    plt.suptitle(f'{dataset_name} - Correlation Analysis', 
                 fontsize=16, fontweight='bold')
    plt.tight_layout()
    filename = f'{dataset_name.replace(" ", "_")}_correlation.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.show()
    print(f"✅ บันทึก: {filename}")


def plot_distributions(df_real, df_synthetic, dataset_name="Dataset"):
    """สร้างกราฟเปรียบเทียบ Distribution แยกต่างหาก"""
    num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
    n_cols = len(num_cols)
    
    # คำนวณจำนวนแถวและคอลัมน์
    n_rows = (n_cols + 2) // 3
    
    fig, axes = plt.subplots(n_rows, 3, figsize=(18, 5 * n_rows))
    axes = axes.flatten() if n_cols > 1 else [axes]
    
    for idx, col in enumerate(num_cols):
        ax = axes[idx]
        
        # Plot histograms
        ax.hist(df_real[col], bins=30, alpha=0.6, label='Real',
                color='#3498db', density=True, edgecolor='black', linewidth=0.5)
        ax.hist(df_synthetic[col], bins=30, alpha=0.6, label='Synthetic',
                color='#e74c3c', density=True, edgecolor='black', linewidth=0.5)
        
        # KS test
        ks_stat, p_value = ks_2samp(df_real[col], df_synthetic[col])
        
        # สถิติพื้นฐาน
        real_mean = df_real[col].mean()
        syn_mean = df_synthetic[col].mean()
        
        ax.set_title(f'{col}\nKS={ks_stat:.3f}, p={p_value:.3f}\nReal μ={real_mean:.2f}, Syn μ={syn_mean:.2f}',
                     fontsize=11, fontweight='bold')
        ax.legend(fontsize=10, loc='upper right')
        ax.set_ylabel('Density', fontsize=10)
        ax.set_xlabel('Value', fontsize=10)
        ax.grid(True, alpha=0.3)
    
    # ซ่อน subplot ที่เหลือ
    for idx in range(n_cols, len(axes)):
        axes[idx].axis('off')
    
    plt.suptitle(f'{dataset_name} - Distribution Comparison',
                 fontsize=16, fontweight='bold')
    plt.tight_layout()
    filename = f'{dataset_name.replace(" ", "_")}_distributions.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.show()
    print(f"✅ บันทึก: {filename}")


def plot_scatter_comparison(df_real, df_synthetic, dataset_name="Dataset"):
    """สร้างกราฟ Scatter Plot เปรียบเทียบความสัมพันธ์ระหว่างตัวแปร"""
    num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
    
    # เลือก 4 คู่ที่มี correlation สูงสุด
    corr_matrix = df_real[num_cols].corr().abs()
    np.fill_diagonal(corr_matrix.values, 0)
    
    pairs = []
    for i in range(len(num_cols)):
        for j in range(i+1, len(num_cols)):
            pairs.append((num_cols[i], num_cols[j], corr_matrix.iloc[i, j]))
    
    pairs.sort(key=lambda x: x[2], reverse=True)
    top_pairs = pairs[:4]  # เลือก 4 คู่แรก
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    axes = axes.flatten()
    
    for idx, (col1, col2, corr_val) in enumerate(top_pairs):
        ax = axes[idx]
        
        # Real data
        ax.scatter(df_real[col1], df_real[col2], alpha=0.3, s=10,
                   color='#3498db', label='Real', edgecolors='none')
        
        # Synthetic data
        ax.scatter(df_synthetic[col1], df_synthetic[col2], alpha=0.3, s=10,
                   color='#e74c3c', label='Synthetic', edgecolors='none')
        
        ax.set_xlabel(col1, fontsize=11, fontweight='bold')
        ax.set_ylabel(col2, fontsize=11, fontweight='bold')
        ax.set_title(f'{col1} vs {col2}\nReal Corr={corr_val:.3f}',
                     fontsize=12, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.suptitle(f'{dataset_name} - Scatter Plot Comparison (Top Correlations)',
                 fontsize=16, fontweight='bold')
    plt.tight_layout()
    filename = f'{dataset_name.replace(" ", "_")}_scatter.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.show()
    print(f"✅ บันทึก: {filename}")


def create_metrics_table(df_real, df_synthetic, target_col='Target'):
    """สร้างตารางสรุป metrics"""
    
    # คำนวณ metrics
    frob = DataEvaluator.frobenius(df_real, df_synthetic)
    ks = DataEvaluator.ks_mean(df_real, df_synthetic)
    r2 = DataEvaluator.tstr_r2(df_real, df_synthetic, target_col)
    
    # สร้างตาราง
    metrics_data = {
        'Metric': ['Frobenius Norm', 'KS Mean', 'TSTR R²'],
        'Value': [f'{frob:.4f}', f'{ks:.4f}', f'{r2:.4f}'],
        'Interpretation': [
            '↓ Lower = Better (correlation preserved)',
            '↓ Lower = Better (distribution similar)',
            '↑ Higher = Better (utility preserved)'
        ],
        'Status': [
            '✅ Good' if frob < 2.0 else '⚠️ Fair' if frob < 4.0 else '❌ Poor',
            '✅ Good' if ks < 0.2 else '⚠️ Fair' if ks < 0.4 else '❌ Poor',
            '✅ Good' if r2 > 0.7 else '⚠️ Fair' if r2 > 0.4 else '❌ Poor'
        ]
    }
    
    df_metrics = pd.DataFrame(metrics_data)
    
    print("\n" + "="*80)
    print("📊 QUALITY METRICS SUMMARY")
    print("="*80)
    print(df_metrics.to_string(index=False))
    print("="*80)
    
    return df_metrics


def create_statistics_table(df_real, df_synthetic):
    """สร้างตารางเปรียบเทียบสถิติพื้นฐาน"""
    
    num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
    
    stats_list = []
    for col in num_cols[:8]:  # แสดงสูงสุด 8 คอลัมน์
        stats_list.append({
            'Column': col,
            'Real Mean': f'{df_real[col].mean():.3f}',
            'Syn Mean': f'{df_synthetic[col].mean():.3f}',
            'Real Std': f'{df_real[col].std():.3f}',
            'Syn Std': f'{df_synthetic[col].std():.3f}',
            'Real Min': f'{df_real[col].min():.3f}',
            'Syn Min': f'{df_synthetic[col].min():.3f}',
            'Real Max': f'{df_real[col].max():.3f}',
            'Syn Max': f'{df_synthetic[col].max():.3f}',
        })
    
    df_stats = pd.DataFrame(stats_list)
    
    print("\n" + "="*120)
    print("📈 STATISTICAL COMPARISON (Real vs Synthetic)")
    print("="*120)
    print(df_stats.to_string(index=False))
    print("="*120)
    
    return df_stats


# ─────────────────────────────────────────────
# MAIN DEMO
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎨 VISUALIZATION DEMO - Synthetic Data Quality Assessment")
    print("="*80)
    
    # โหลดข้อมูล
    print("\n📥 Loading California Housing dataset...")
    data = fetch_california_housing()
    df = pd.DataFrame(data.data, columns=data.feature_names)
    df['Target'] = data.target
    
    print(f"   Real data shape: {df.shape}")
    print(f"   Columns: {list(df.columns)}")
    
    # สร้างข้อมูลสังเคราะห์
    print("\n🔄 Generating synthetic data...")
    pipeline = SyntheticPipeline(noise_scale=0.8)
    pipeline.fit(df)
    synthetic_df = pipeline.generate(n_samples=1000)
    
    print(f"   Synthetic data shape: {synthetic_df.shape}")
    
    # 1. แสดงตารางสถิติ
    print("\n" + "─"*80)
    print("STEP 1: Statistical Comparison")
    print("─"*80)
    stats_table = create_statistics_table(df, synthetic_df)
    
    # 2. แสดงตาราง metrics
    print("\n" + "─"*80)
    print("STEP 2: Quality Metrics")
    print("─"*80)
    metrics_table = create_metrics_table(df, synthetic_df, target_col='Target')
    
    # 3. แสดงกราฟ (แยกเป็น 3 ภาพ)
    print("\n" + "─"*80)
    print("STEP 3: Visual Comparison")
    print("─"*80)
    
    print("\n🎨 [1/3] Creating correlation heatmaps...")
    plot_correlation_heatmaps(df, synthetic_df, dataset_name="California Housing")
    
    print("\n🎨 [2/3] Creating distribution comparisons...")
    plot_distributions(df, synthetic_df, dataset_name="California Housing")
    
    print("\n🎨 [3/3] Creating scatter plots...")
    plot_scatter_comparison(df, synthetic_df, dataset_name="California Housing")
    
    # 4. แสดงตัวอย่างข้อมูล
    print("\n" + "─"*80)
    print("STEP 4: Sample Data Preview")
    print("─"*80)
    print("\n📋 Real Data (first 5 rows):")
    print(df.head())
    print("\n📋 Synthetic Data (first 5 rows):")
    print(synthetic_df.head())
    
    print("\n" + "="*80)
    print("✅ DEMO COMPLETE!")
    print("="*80)
    print("\n📁 Output files:")
    print("   - California_Housing_correlation.png (correlation heatmaps)")
    print("   - California_Housing_distributions.png (distribution comparison)")
    print("   - California_Housing_scatter.png (scatter plots)")
    print("\n💡 Tips:")
    print("   - Frobenius < 2.0 = Good correlation preservation")
    print("   - KS Mean < 0.2 = Good distribution similarity")
    print("   - TSTR R² > 0.7 = Good utility preservation")
    print("="*80)
