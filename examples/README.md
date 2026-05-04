# Examples - Synthetic Data Generation

ตัวอย่างการใช้งานต่างๆ สำหรับ Synthetic Data Generation

## 📁 ไฟล์ในโฟลเดอร์นี้

### 1. demo_visualization.py
แสดงกราฟเปรียบเทียบข้อมูลจริงกับสังเคราะห์

**Output:**
- `outputs/plots/California_Housing_correlation.png` - Correlation heatmaps
- `outputs/plots/California_Housing_distributions.png` - Distribution comparison
- `outputs/plots/California_Housing_scatter.png` - Scatter plots

**วิธีรัน:**
```bash
python examples/demo_visualization.py
```

---

### 2. demo_performance.py
เปรียบเทียบประสิทธิภาพระหว่างข้อมูลจริงกับสังเคราะห์

**Output:**
- `outputs/tables/performance_comparison.csv` - ตารางเปรียบเทียบ
- `outputs/tables/utility_score.csv` - Utility score analysis

**วิธีรัน:**
```bash
python examples/demo_performance.py
```

**ตารางที่ได้:**
- Model Performance Comparison (Real→Real, Syn→Real, Real→Syn, Syn→Syn)
- Utility Score Analysis

---

### 3. demo_benchmark.py
Benchmark 10 datasets พร้อมกราฟเปรียบเทียบ

**Output:**
- `outputs/plots/benchmark_10_datasets.png` - Frobenius + TSTR R² bar charts
- `outputs/plots/benchmark_ks_mean.png` - KS Mean bar chart
- `outputs/tables/benchmark_results.csv` - ตารางผลลัพธ์

**วิธีรัน:**
```bash
python examples/demo_benchmark.py
```

**Datasets:**
1. California Housing
2. Diabetes
3. Wine
4. Iris
5. Breast Cancer
6. Titanic
7. Adult
8. Credit-g
9. Vehicle
10. Bank-marketing

---

## 🎯 การใช้งาน

### ตัวอย่างพื้นฐาน:
```python
from src.pipeline import SyntheticPipeline
import pandas as pd

# โหลดข้อมูล
df = pd.read_csv('data/raw/your_data.csv')

# สร้าง pipeline
pipeline = SyntheticPipeline(noise_scale=0.8)

# รัน
synthetic_df = pipeline.run(df, n_samples=1000)

# บันทึก
synthetic_df.to_csv('outputs/tables/output.csv', index=False)
```

---

## 📊 Metrics

### Frobenius Norm
- วัดความแตกต่างของ correlation matrix
- **ต่ำ = ดี** (< 2.0 = Good)

### KS Mean
- วัดความคล้ายของ distribution
- **ต่ำ = ดี** (< 0.2 = Good)

### TSTR R²
- วัดประสิทธิภาพการใช้งาน (Train on Synthetic, Test on Real)
- **สูง = ดี** (> 0.7 = Good)

---

## 💡 Tips

1. **noise_scale** ควรอยู่ระหว่าง 0.5-1.5
   - 0.5 = High fidelity (ความเหมือนสูง)
   - 1.0 = Balanced (แนะนำ)
   - 1.5 = High privacy (ความเป็นส่วนตัวสูง)

2. **n_samples** ควรเป็น 50-100% ของข้อมูลจริง

3. ตรวจสอบ **missing values** ก่อนรัน

---

## 📁 Output Structure

```
outputs/
├── plots/          # กราฟทั้งหมด (.png)
├── tables/         # ตารางทั้งหมด (.csv)
└── reports/        # รายงานทั้งหมด (.txt, .md)
```
