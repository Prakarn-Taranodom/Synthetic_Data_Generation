import numpy as np
import pandas as pd
import warnings
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.stats import ks_2samp
from scipy.spatial.distance import jensenshannon
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import r2_score
from sklearn.datasets import (
    fetch_california_housing, load_diabetes, load_breast_cancer,
    load_wine, load_iris, make_regression, make_classification
)
from pandas.api.types import is_numeric_dtype

warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
# GENERATOR (fixed)
# ─────────────────────────────────────────────
class UniversalGenerator:
    def __init__(self, noise_scale=1.0):
        """
        noise_scale: ตัวคูณ noise (1.0 = default, ลดลงถ้าต้องการ fidelity สูงขึ้น)
        """
        self.models = {}
        self.noise_std = {}
        self.col_bounds = {}   # เก็บ min/max ของแต่ละ col เพื่อ clamp
        self.dtypes = {}
        self.first_col_stats = {}
        self.columns = []
        self.noise_scale = noise_scale

    def validate_input(self, df):
        if df.isnull().values.any():
            missing = df.columns[df.isnull().any()].tolist()
            raise ValueError(f"Missing values in: {missing}")
        if len(df) < 50:
            raise ValueError("Need at least 50 rows.")

    def fit(self, df: pd.DataFrame):
        # reset state
        self.validate_input(df)
        self.models, self.noise_std, self.col_bounds, self.dtypes = {}, {}, {}, {}

        # ── Correlation Ordering (แก้ไข: รวม cat cols ด้วย) ──
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
        if len(num_cols) >= 2:
            corr_sum = df[num_cols].corr().abs().sum().sort_values(ascending=False)
            ordered  = list(corr_sum.index) + cat_cols
        else:
            ordered  = num_cols + cat_cols
        self.columns = pd.Index(ordered)
        df = df[self.columns]  # reorder ให้ตรงกับ self.columns

        # ── First column ──
        first_col = self.columns[0]
        self.col_bounds[first_col] = (df[first_col].min(), df[first_col].max())

        if is_numeric_dtype(df[first_col]):
            self.dtypes[first_col] = 'numeric'
            self.first_col_stats = {
                'mean': df[first_col].mean(),
                'std':  df[first_col].std()
            }
        else:
            self.dtypes[first_col] = 'categorical'
            self.first_col_stats = {
                'probs': df[first_col].value_counts(normalize=True)
            }

        # ── Sequential fit ──
        for i in range(1, len(self.columns)):
            target   = self.columns[i]
            features = list(self.columns[:i])
            is_num   = is_numeric_dtype(df[target])
            self.dtypes[target]     = 'numeric' if is_num else 'categorical'
            self.col_bounds[target] = (df[target].min(), df[target].max())

            X = df[features]
            y = df[target]

            if is_num:
                model = RandomForestRegressor(n_estimators=50, max_depth=5,
                                              random_state=42, n_jobs=-1)
                model.fit(X, y)
                self.noise_std[target] = float(np.std(y - model.predict(X)))
            else:
                model = RandomForestClassifier(n_estimators=50, max_depth=5,
                                               random_state=42, n_jobs=-1)
                model.fit(X, y)

            self.models[target] = model

        # ── ตรวจสอบ ──
        assert len(self.columns) == len(df.columns), \
            f"Missing cols: {set(df.columns) - set(self.columns)}"
        print(f"✅ Fitted {len(self.columns)} columns")

    def generate(self, n_samples: int) -> pd.DataFrame:
        out = pd.DataFrame()
        first_col = self.columns[0]

        if self.dtypes[first_col] == 'numeric':
            vals = np.random.normal(self.first_col_stats['mean'],
                                    self.first_col_stats['std'], n_samples)
            # clamp ไม่ให้เกิน range ของ raw data
            lo, hi     = self.col_bounds[first_col]
            out[first_col] = np.clip(vals, lo, hi)
        else:
            probs = self.first_col_stats['probs']
            out[first_col] = np.random.choice(probs.index, n_samples, p=probs.values)

        for col in self.columns[1:]:
            # ── BUG FIX: ใช้ list index แทน Index.get_loc ──
            col_idx  = list(self.columns).index(col)
            feat_cols = list(self.columns[:col_idx])
            X_syn    = out[feat_cols]
            lo, hi   = self.col_bounds[col]

            if self.dtypes[col] == 'numeric':
                pred  = self.models[col].predict(X_syn)
                noise = np.random.normal(0, self.noise_std[col] * self.noise_scale,
                                         n_samples)
                out[col] = np.clip(pred + noise, lo, hi)   # ← clamp ป้องกัน drift
            else:
                probs   = self.models[col].predict_proba(X_syn)
                classes = self.models[col].classes_
                out[col] = [np.random.choice(classes, p=p) for p in probs]

        return out


# ─────────────────────────────────────────────
# EVALUATOR (เพิ่ม JS divergence)
# ─────────────────────────────────────────────
class DataEvaluator:
    @staticmethod
    def frobenius(df_real, df_syn) -> float:
        """Frobenius norm ระหว่าง correlation matrix"""
        num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols) < 2:
            return float('nan')
        corr_r = df_real[num_cols].corr()
        corr_s = df_syn[num_cols].corr()
        return float(np.linalg.norm(corr_r - corr_s))

    @staticmethod
    def auto_detect_target(df: pd.DataFrame) -> str:
        """เลือก numeric column ที่มี variance สูงสุดเป็น target อัตโนมัติ"""
        num_cols = df.select_dtypes(include=[np.number]).columns
        return df[num_cols].var().idxmax()

    @staticmethod
    def tstr_r2(df_real, df_syn, target_col=None) -> float:
        """Train on Synthetic, Test on Real"""
        if target_col is None:
            target_col = DataEvaluator.auto_detect_target(df_real)
        num_cols = df_real.select_dtypes(include=[np.number]).columns.tolist()
        feat_cols = [c for c in num_cols if c != target_col]
        if not feat_cols:
            return float('nan')
        model = RandomForestRegressor(n_estimators=50, random_state=42, n_jobs=-1)
        model.fit(df_syn[feat_cols], df_syn[target_col])
        preds = model.predict(df_real[feat_cols])
        return float(r2_score(df_real[target_col], preds))

    @staticmethod
    def ks_mean(df_real, df_syn) -> float:
        """ค่าเฉลี่ย KS statistic (ต่ำ = ดี)"""
        stats = []
        for col in df_real.select_dtypes(include=[np.number]).columns:
            if col in df_syn.columns:
                s, _ = ks_2samp(df_real[col].dropna(), df_syn[col].dropna())
                stats.append(s)
        return float(np.mean(stats)) if stats else float('nan')


# ─────────────────────────────────────────────
# BENCHMARK RUNNER
# ─────────────────────────────────────────────
def load_all_datasets():
    from sklearn.datasets import fetch_openml
    from sklearn.preprocessing import LabelEncoder
    datasets = []

    # 1–5 เดิม ─────────────────────────────────────────────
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

    # 6–10 ใหม่ ─────────────────────────────────────────────
    real_configs = [
        ('titanic',        1, 'survived',  ['body', 'boat', 'home.dest', 'name', 'ticket']),
        ('adult',          2, 'class',     []),
        ('credit-g',       1, 'class',     []),
        ('vehicle',        1, 'Class',     []),
        ('bank-marketing', 1, 'y',         []),
    ]

    def encode_dataframe(df):
        """แปลง string/categorical columns → int ด้วย LabelEncoder"""
        df = df.copy()
        for col in df.columns:
            # แปลง Categorical dtype → string ก่อน
            if hasattr(df[col], 'cat'):
                df[col] = df[col].astype(str)
            # ถ้าเป็น object (string) → LabelEncoder
            if df[col].dtype == object:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
        return df

    for oml_name, ver, target_col, drop_cols in real_configs:
        try:
            raw = fetch_openml(oml_name, version=ver, as_frame=True, parser='auto')
            df  = raw.frame.copy()

            # drop cols ที่ไม่มีประโยชน์ (missing เยอะ / free text)
            if drop_cols:
                df.drop(columns=[c for c in drop_cols if c in df.columns],
                        inplace=True)

            df.dropna(inplace=True)
            df.reset_index(drop=True, inplace=True)

            # ── FIX: encode ทุก string col → int ──
            df = encode_dataframe(df)

            # fallback target
            if target_col not in df.columns:
                target_col = df.columns[-1]

            # sample ถ้าใหญ่เกิน
            if len(df) > 5000:
                df = df.sample(5000, random_state=42).reset_index(drop=True)

            if len(df) < 50:
                print(f"⚠ Skip {oml_name}: only {len(df)} rows after cleaning")
                continue

            datasets.append({
                'name':   oml_name.capitalize(),
                'df':     df,
                'target': target_col
            })
            print(f"✅ Loaded {oml_name:<20} {len(df):>5} rows, {len(df.columns):>3} cols")

        except Exception as e:
            print(f"⚠ Skip {oml_name}: {e}")

    return datasets


def run_benchmark(n_synthetic=1000, noise_scale=1.0):
    datasets  = load_all_datasets()
    gen       = UniversalGenerator(noise_scale=noise_scale)
    results   = []
    errors    = []

    print(f"{'Dataset':<22} {'Rows':>6} {'Cols':>5} {'Frobenius':>10} {'KS mean':>9} {'TSTR R²':>9}")
    print("─" * 68)

    for ds in datasets:
        name, df, target = ds['name'], ds['df'], ds['target']
        try:
            gen.fit(df)
            syn_df = gen.generate(n_synthetic)
                        # เช็คตรงนี้ถ้าอยากมั่นใจ
            assert len(syn_df.columns) == len(df.columns), \
                f"{name}: syn={len(syn_df.columns)} != real={len(df.columns)}"

            frob = DataEvaluator.frobenius(df, syn_df)
            ks   = DataEvaluator.ks_mean(df, syn_df)
            r2   = DataEvaluator.tstr_r2(df, syn_df, target_col=target)

            results.append({
                'Dataset':   name,
                'Rows':      len(df),
                'Cols':      len(df.columns),
                'Frobenius': round(frob, 4),
                'KS_mean':   round(ks, 4),
                'TSTR_R2':   round(r2, 4),
            })
            print(f"{name:<22} {len(df):>6} {len(df.columns):>5} {frob:>10.4f} {ks:>9.4f} {r2:>9.4f}")

        except Exception as e:
            errors.append({'Dataset': name, 'Error': str(e)})
            print(f"{name:<22} ⚠ SKIPPED — {e}")

    print("─" * 68)
    if errors:
        print(f"\n⚠ {len(errors)} dataset(s) skipped: {[e['Dataset'] for e in errors]}")

    return pd.DataFrame(results), pd.DataFrame(errors) if errors else None


def plot_benchmark(results_df):
    """วาด bar chart เปรียบเทียบ Frobenius และ TSTR R² ทุก dataset"""
    fig = plt.figure(figsize=(14, 5))
    gs  = gridspec.GridSpec(1, 2, figure=fig, wspace=0.35)

    names = results_df['Dataset']
    x     = np.arange(len(names))
    w     = 0.55

    # Frobenius (lower = better)
    ax1 = fig.add_subplot(gs[0])
    bars = ax1.bar(x, results_df['Frobenius'], width=w, color='#3B8BD4', alpha=0.85)
    ax1.set_title('Frobenius Norm  (↓ lower = better)', fontsize=12)
    ax1.set_xticks(x); ax1.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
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
    bars2  = ax2.bar(x, results_df['TSTR_R2'], width=w, color=colors, alpha=0.85)
    ax2.set_title('TSTR R²  (↑ higher = better)', fontsize=12)
    ax2.set_xticks(x); ax2.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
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
    plt.savefig('benchmark_result.png', dpi=150, bbox_inches='tight')
    plt.show()

# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────
results_df, errors_df = run_benchmark(n_synthetic=1000, noise_scale=0.8)

print("\n📊 Summary:")
print(results_df.to_string(index=False))

plot_benchmark(results_df)

