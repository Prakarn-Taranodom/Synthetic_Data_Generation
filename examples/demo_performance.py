"""
Performance Comparison Table - เปรียบเทียบประสิทธิภาพระหว่าง Real vs Synthetic Data
"""

import pandas as pd
import numpy as np
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from src.pipeline import SyntheticPipeline
import warnings
warnings.filterwarnings('ignore')


def train_and_evaluate(X_train, y_train, X_test, y_test, model_name="Model"):
    """ฝึกและประเมินโมเดล"""
    
    if model_name == "Random Forest":
        model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    else:
        model = LinearRegression()
    
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    
    return r2, rmse, mae


def create_performance_table(df_real, df_synthetic, target_col='Target'):
    """สร้างตารางเปรียบเทียบประสิทธิภาพ"""
    
    # จัดลำดับคอลัมน์ให้ตรงกัน
    cols_order = df_real.columns.tolist()
    df_synthetic = df_synthetic[cols_order]
    
    # แยก features และ target
    X_real = df_real.drop(columns=[target_col])
    y_real = df_real[target_col]
    
    X_syn = df_synthetic.drop(columns=[target_col])
    y_syn = df_synthetic[target_col]
    
    # แบ่งข้อมูลจริงเป็น train/test
    X_real_train, X_real_test, y_real_train, y_real_test = train_test_split(
        X_real, y_real, test_size=0.2, random_state=42
    )
    
    results = []
    
    # ทดสอบ 2 โมเดล
    models = ["Random Forest", "Linear Regression"]
    
    for model_name in models:
        # 1. Train on Real, Test on Real (baseline)
        r2_rr, rmse_rr, mae_rr = train_and_evaluate(
            X_real_train, y_real_train, X_real_test, y_real_test, model_name
        )
        
        # 2. Train on Synthetic, Test on Real (TSTR)
        r2_sr, rmse_sr, mae_sr = train_and_evaluate(
            X_syn, y_syn, X_real_test, y_real_test, model_name
        )
        
        # 3. Train on Real, Test on Synthetic (TRTS)
        r2_rs, rmse_rs, mae_rs = train_and_evaluate(
            X_real_train, y_real_train, X_syn, y_syn, model_name
        )
        
        # 4. Train on Synthetic, Test on Synthetic
        X_syn_train, X_syn_test, y_syn_train, y_syn_test = train_test_split(
            X_syn, y_syn, test_size=0.2, random_state=42
        )
        r2_ss, rmse_ss, mae_ss = train_and_evaluate(
            X_syn_train, y_syn_train, X_syn_test, y_syn_test, model_name
        )
        
        results.append({
            'Model': model_name,
            'Train→Test': 'Real→Real',
            'R²': f'{r2_rr:.4f}',
            'RMSE': f'{rmse_rr:.4f}',
            'MAE': f'{mae_rr:.4f}',
            'Status': '🟢 Baseline'
        })
        
        results.append({
            'Model': model_name,
            'Train→Test': 'Syn→Real',
            'R²': f'{r2_sr:.4f}',
            'RMSE': f'{rmse_sr:.4f}',
            'MAE': f'{mae_sr:.4f}',
            'Status': '🔵 TSTR' if r2_sr > 0.5 else '🟡 TSTR'
        })
        
        results.append({
            'Model': model_name,
            'Train→Test': 'Real→Syn',
            'R²': f'{r2_rs:.4f}',
            'RMSE': f'{rmse_rs:.4f}',
            'MAE': f'{mae_rs:.4f}',
            'Status': '🔵 TRTS' if r2_rs > 0.5 else '🟡 TRTS'
        })
        
        results.append({
            'Model': model_name,
            'Train→Test': 'Syn→Syn',
            'R²': f'{r2_ss:.4f}',
            'RMSE': f'{rmse_ss:.4f}',
            'MAE': f'{mae_ss:.4f}',
            'Status': '🟣 Internal'
        })
    
    return pd.DataFrame(results)


def create_utility_comparison(df_real, df_synthetic, target_col='Target'):
    """สร้างตารางเปรียบเทียบ Utility Score"""
    
    # จัดลำดับคอลัมน์ให้ตรงกัน
    cols_order = df_real.columns.tolist()
    df_synthetic = df_synthetic[cols_order]
    
    X_real = df_real.drop(columns=[target_col])
    y_real = df_real[target_col]
    X_syn = df_synthetic.drop(columns=[target_col])
    y_syn = df_synthetic[target_col]
    
    X_real_train, X_real_test, y_real_train, y_real_test = train_test_split(
        X_real, y_real, test_size=0.2, random_state=42
    )
    
    # Train on Real
    model_real = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model_real.fit(X_real_train, y_real_train)
    r2_real = r2_score(y_real_test, model_real.predict(X_real_test))
    
    # Train on Synthetic
    model_syn = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model_syn.fit(X_syn, y_syn)
    r2_syn = r2_score(y_real_test, model_syn.predict(X_real_test))
    
    # Utility Score = (TSTR R²) / (Baseline R²)
    utility_score = (r2_syn / r2_real) * 100
    
    utility_data = {
        'Metric': [
            'Baseline R² (Real→Real)',
            'TSTR R² (Syn→Real)',
            'Utility Score (%)',
            'Performance Gap',
            'Quality Assessment'
        ],
        'Value': [
            f'{r2_real:.4f}',
            f'{r2_syn:.4f}',
            f'{utility_score:.2f}%',
            f'{abs(r2_real - r2_syn):.4f}',
            '✅ Excellent' if utility_score >= 90 else 
            '🟢 Good' if utility_score >= 75 else
            '🟡 Fair' if utility_score >= 60 else '🔴 Poor'
        ],
        'Interpretation': [
            'โมเดลฝึกด้วยข้อมูลจริง ทดสอบด้วยข้อมูลจริง',
            'โมเดลฝึกด้วยข้อมูลสังเคราะห์ ทดสอบด้วยข้อมูลจริง',
            'ประสิทธิภาพของข้อมูลสังเคราะห์เทียบกับข้อมูลจริง',
            'ความแตกต่างระหว่าง Baseline กับ TSTR',
            'คุณภาพโดยรวมของข้อมูลสังเคราะห์'
        ]
    }
    
    return pd.DataFrame(utility_data)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*100)
    print("📊 PERFORMANCE COMPARISON: Real Data vs Synthetic Data")
    print("="*100)
    
    # โหลดข้อมูล
    print("\n📥 Loading California Housing dataset...")
    data = fetch_california_housing()
    df = pd.DataFrame(data.data, columns=data.feature_names)
    df['Target'] = data.target
    print(f"   Dataset shape: {df.shape}")
    
    # สร้างข้อมูลสังเคราะห์
    print("\n🔄 Generating synthetic data...")
    pipeline = SyntheticPipeline(noise_scale=0.8)
    pipeline.fit(df)
    synthetic_df = pipeline.generate(n_samples=len(df))
    print(f"   Synthetic data shape: {synthetic_df.shape}")
    
    # ตาราง 1: Performance Comparison
    print("\n" + "─"*100)
    print("TABLE 1: Model Performance Comparison")
    print("─"*100)
    perf_table = create_performance_table(df, synthetic_df, target_col='Target')
    print(perf_table.to_string(index=False))
    
    # ตาราง 2: Utility Score
    print("\n" + "─"*100)
    print("TABLE 2: Utility Score Analysis")
    print("─"*100)
    utility_table = create_utility_comparison(df, synthetic_df, target_col='Target')
    print(utility_table.to_string(index=False))
    
    # สรุป
    print("\n" + "="*100)
    print("📝 SUMMARY")
    print("="*100)
    print("""
🔵 TSTR (Train on Synthetic, Test on Real):
   - วัดว่าข้อมูลสังเคราะห์สามารถใช้ฝึกโมเดลแทนข้อมูลจริงได้ดีแค่ไหน
   - R² ใกล้เคียง Baseline = ข้อมูลสังเคราะห์มีคุณภาพสูง

🔵 TRTS (Train on Real, Test on Synthetic):
   - วัดว่าข้อมูลสังเคราะห์มีลักษณะคล้ายข้อมูลจริงมากน้อยแค่ไหน
   - R² สูง = ข้อมูลสังเคราะห์มี pattern คล้ายข้อมูลจริง

🟢 Baseline (Real→Real):
   - ประสิทธิภาพสูงสุดที่เป็นไปได้
   - ใช้เป็นมาตรฐานในการเปรียบเทียบ

🟣 Internal (Syn→Syn):
   - วัดความสอดคล้องภายในของข้อมูลสังเคราะห์
   - R² สูง = ข้อมูลสังเคราะห์มี internal consistency

📊 Utility Score:
   - ≥ 90% = Excellent (ใช้แทนข้อมูลจริงได้เกือบเท่ากัน)
   - 75-89% = Good (ใช้งานได้ดี)
   - 60-74% = Fair (ใช้งานได้แต่มีข้อจำกัด)
   - < 60% = Poor (ควรปรับปรุง)
    """)
    print("="*100)
    
    # บันทึกตาราง
    perf_table.to_csv('performance_comparison.csv', index=False)
    utility_table.to_csv('utility_score.csv', index=False)
    print("\n✅ ตารางถูกบันทึกเป็น:")
    print("   - performance_comparison.csv")
    print("   - utility_score.csv")
    print("="*100)
