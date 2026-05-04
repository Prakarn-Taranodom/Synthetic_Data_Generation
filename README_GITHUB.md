# 🎲 Synthetic Data Generation

**Privacy-preserving synthetic data generation using machine learning techniques**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Active](https://img.shields.io/badge/Status-Active-success.svg)](https://github.com/Prakarn-Taranodom/Synthetic_Data_Generation)

---

## 📖 Overview

This project generates **high-quality synthetic data** that preserves the statistical properties of real data while protecting privacy. It uses a **Chain Rule-based autoregressive approach** with RandomForest models to capture complex dependencies between variables.

### 🎯 Key Features

- ✅ **Preserves correlations** between columns
- ✅ **Handles mixed data types** (numeric + categorical)
- ✅ **Adjustable privacy-fidelity tradeoff** via noise scaling
- ✅ **Multiple quality metrics** (Frobenius, KS, TSTR R²)
- ✅ **Benchmarked on 10 diverse datasets**
- ✅ **Modular architecture** for easy extension

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/Prakarn-Taranodom/Synthetic_Data_Generation.git
cd Synthetic_Data_Generation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from src.pipeline import SyntheticPipeline
import pandas as pd

# Load your data
df = pd.read_csv('data/raw/your_data.csv')

# Generate synthetic data
pipeline = SyntheticPipeline(noise_scale=0.8)
synthetic_df = pipeline.run(df, n_samples=1000)

# Save results
synthetic_df.to_csv('outputs/tables/synthetic_output.csv', index=False)
```

### Run Demo

```bash
# Quick demo
python main.py

# Full benchmark (10 datasets)
python scripts/run_full_benchmark.py

# Visualization
python examples/demo_visualization.py
```

---

## 📊 Methodology

### Chain Rule Approach

Our generator uses an **autoregressive chain rule** to model joint distributions:

```
P(X₁, X₂, ..., Xₙ) = P(X₁) × P(X₂|X₁) × P(X₃|X₁,X₂) × ... × P(Xₙ|X₁,...,Xₙ₋₁)
```

**Steps:**
1. **Correlation Ordering:** Sort columns by correlation strength
2. **Marginal Distribution:** Model first column P(X₁)
3. **Conditional Models:** Train RandomForest for each P(Xᵢ|X₁,...,Xᵢ₋₁)
4. **Sequential Generation:** Generate columns one by one
5. **Noise Injection:** Add calibrated noise for privacy

### Quality Metrics

| Metric | Description | Target |
|--------|-------------|--------|
| **Frobenius Norm** | Correlation structure preservation | < 2.0 (Good) |
| **KS Mean** | Distribution similarity | < 0.2 (Good) |
| **TSTR R²** | Predictive utility (Train on Synthetic, Test on Real) | > 0.7 (Good) |

---

## 📈 Benchmark Results

### Performance on 10 Datasets

| Dataset | Rows | Cols | Frobenius | KS Mean | TSTR R² | Status |
|---------|------|------|-----------|---------|---------|--------|
| **California Housing** | 20,640 | 9 | 1.28 | 0.22 | 0.53 | 🟡 Fair |
| **Diabetes** | 442 | 11 | 1.45 | 0.14 | 0.50 | 🟡 Fair |
| **Wine** | 178 | 14 | 2.00 | 0.13 | 0.82 | 🟢 Good |
| **Iris** | 150 | 5 | 0.59 | 0.19 | **0.96** | ✅ Excellent |
| **Breast Cancer** | 569 | 31 | 5.77 | 0.16 | 0.84 | 🟢 Good |
| **Titanic** | 270 | 9 | 1.19 | 0.36 | 0.32 | 🔴 Poor |
| **Adult** | 5,000 | 15 | 0.79 | 0.36 | 0.28 | 🔴 Poor |
| **Credit-g** | 1,000 | 21 | 1.52 | 0.38 | 0.06 | 🔴 Poor |
| **Vehicle** | 846 | 19 | 2.58 | 0.14 | 0.74 | 🟢 Good |
| **Bank-marketing** | 5,000 | 17 | 1.50 | 0.38 | 0.14 | 🔴 Poor |
| **Average** | - | - | **1.87** | **0.25** | **0.52** | 🟡 Fair |

**Best Performance:** Iris dataset (R²=0.96) - Simple structure, strong correlations  
**Challenging:** Credit-g, Bank-marketing - Complex categorical relationships

---

## 📊 Visual Results

### Correlation Preservation

![Correlation Heatmaps](outputs/plots/California_Housing_correlation.png)

*Left: Real data | Middle: Synthetic data | Right: Absolute difference*

**Analysis:** Synthetic data successfully preserves correlation structure (Frobenius=1.28)

---

### Distribution Similarity

![Distribution Comparison](outputs/plots/California_Housing_distributions.png)

*Histogram comparison for each feature with KS statistics*

**Analysis:** Distributions closely match (KS Mean=0.22), indicating good statistical fidelity

---

### Benchmark Comparison

![Benchmark Results](outputs/plots/benchmark_full.png)

*Left: Frobenius Norm (lower=better) | Right: TSTR R² (higher=better)*

**Key Insights:**
- ✅ **Iris, Wine, Breast Cancer:** Excellent performance (R²>0.8)
- 🟡 **California Housing, Diabetes:** Fair performance (R²~0.5)
- 🔴 **Credit-g, Bank-marketing:** Poor performance (R²<0.3) - Need deep learning

---

## 🏗️ Project Structure

```
Synthetic_Data_Generation/
├── src/                          # Core modules
│   ├── generator.py              # UniversalGenerator (Chain Rule)
│   ├── validator.py              # DataEvaluator (Quality metrics)
│   ├── pipeline.py               # SyntheticPipeline (Orchestrator)
│   └── utils.py                  # Helper functions
│
├── examples/                     # Usage examples
│   ├── demo_visualization.py     # Visual comparison
│   ├── demo_performance.py       # Performance tables
│   └── demo_benchmark.py         # Quick benchmark
│
├── scripts/                      # Executable scripts
│   └── run_full_benchmark.py     # Full benchmark (10 datasets)
│
├── outputs/                      # Results
│   ├── plots/                    # Visualizations
│   └── tables/                   # CSV files
│
├── data/                         # Data folders
│   ├── raw/                      # Input data
│   ├── profiles/                 # Statistical profiles
│   └── synthetic/                # Generated data
│
├── tests/                        # Unit tests (TODO)
├── main.py                       # Entry point
└── README.md                     # This file
```

---

## 🎯 Use Cases

### 1. **Data Sharing**
Share synthetic data instead of sensitive real data for:
- Research collaboration
- Public datasets
- Third-party analytics

### 2. **Testing & Development**
Generate realistic test data for:
- Software testing
- ML model development
- Database testing

### 3. **Privacy Compliance**
Meet privacy regulations:
- GDPR compliance
- PDPA compliance
- Data anonymization

### 4. **Data Augmentation**
Increase dataset size for:
- Training ML models
- Balancing imbalanced datasets
- Rare event simulation

---

## 🔧 Configuration

### Noise Scale Parameter

```python
pipeline = SyntheticPipeline(noise_scale=0.8)
```

| Value | Privacy | Fidelity | Use Case |
|-------|---------|----------|----------|
| 0.5 | Low | High | Maximum similarity to real data |
| 0.8 | Medium | Medium | **Recommended balance** |
| 1.0 | Medium | Medium | Default setting |
| 1.5 | High | Low | Maximum privacy protection |

---

## 📚 Examples

### Example 1: Generate Synthetic Data

```python
from src.pipeline import SyntheticPipeline
import pandas as pd

# Load data
df = pd.read_csv('data/raw/customer_data.csv')

# Create pipeline
pipeline = SyntheticPipeline(noise_scale=0.8)

# Generate 1000 synthetic samples
synthetic_df = pipeline.run(df, n_samples=1000)

# Results automatically saved to outputs/
```

### Example 2: Evaluate Quality

```python
from src.validator import DataEvaluator

# Evaluate quality
metrics = DataEvaluator.evaluate(df_real, df_synthetic)

print(f"Frobenius: {metrics['frobenius']:.4f}")
print(f"KS Mean: {metrics['ks_mean']:.4f}")
print(f"TSTR R²: {metrics['tstr_r2']:.4f}")
```

### Example 3: Custom Generation

```python
from src.generator import UniversalGenerator

# Create generator
gen = UniversalGenerator(noise_scale=0.8)

# Fit on real data
gen.fit(df_real)

# Generate multiple batches
batch1 = gen.generate(n_samples=500)
batch2 = gen.generate(n_samples=500)
```

---

## 🗺️ Roadmap

### Current: Phase 1 (Foundation) ✅
- [x] Chain Rule-based generator
- [x] Quality evaluation metrics
- [x] Benchmark on 10 datasets
- [x] Modular architecture

### Phase 2: Performance Enhancement 🚧
- [ ] **Phase 2A:** Time series support (ARIMA-GARCH)
- [ ] **Phase 2B:** Gaussian Copula implementation
- [ ] **Phase 2C:** Deep learning models (LSTM, VAE, GAN)

**Target Metrics:**
- Frobenius < 0.5 (current: 1.87)
- KS Mean < 0.1 (current: 0.25)
- TSTR R² > 0.75 (current: 0.52)

### Phase 3: Privacy & Compliance 📋
- [ ] Differential Privacy
- [ ] PDPA compliance
- [ ] Privacy budget management

### Phase 4: Production Deployment 🚀
- [ ] REST API (FastAPI)
- [ ] Web UI (React)
- [ ] Docker deployment

See [ROADMAP.md](ROADMAP.md) for detailed plans.

---

## 📊 Performance Analysis

### Strengths
✅ **Simple datasets** (Iris, Wine) - Excellent performance (R²>0.8)  
✅ **Correlation preservation** - Maintains relationships between variables  
✅ **Distribution matching** - Closely replicates statistical properties  
✅ **Fast generation** - Efficient for datasets <10k rows

### Limitations
⚠️ **Complex categorical data** - Struggles with high-cardinality categories  
⚠️ **Large datasets** - Memory intensive for >100k rows  
⚠️ **Deep dependencies** - RandomForest limited for complex patterns  
⚠️ **Time series** - No temporal modeling (Phase 2A)

### Improvements Needed
🔧 Replace RandomForest with **deep learning** (Phase 2C)  
🔧 Implement **Gaussian Copula** for better correlations (Phase 2B)  
🔧 Add **differential privacy** mechanisms (Phase 3)  
🔧 Optimize for **large-scale data** (parallel processing)

---

## 🧪 Testing

```bash
# Run all tests (TODO)
pytest tests/

# Run specific test
pytest tests/test_generator.py

# With coverage
pytest --cov=src tests/
```

---

## 📖 Documentation

- **[README.md](README.md)** - This file
- **[ROADMAP.md](ROADMAP.md)** - Development roadmap
- **[STATUS.md](STATUS.md)** - Current project status
- **[examples/README.md](examples/README.md)** - Usage examples

---

## 🤝 Contributing

Contributions are welcome! Areas needing help:

1. **Deep learning models** (LSTM, VAE, GAN)
2. **Time series generation** (ARIMA-GARCH)
3. **Privacy mechanisms** (Differential Privacy)
4. **Unit tests** (pytest)
5. **Documentation** (tutorials, examples)

**How to contribute:**
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Contact

**Prakarn Taranodom**
- GitHub: [@Prakarn-Taranodom](https://github.com/Prakarn-Taranodom)
- Project: [Synthetic_Data_Generation](https://github.com/Prakarn-Taranodom/Synthetic_Data_Generation)

---

## 🙏 Acknowledgments

- **scikit-learn** - RandomForest models
- **pandas** - Data manipulation
- **matplotlib/seaborn** - Visualization
- **scipy** - Statistical tests

---

## 📚 References

### Papers
- [Modeling Tabular Data using Conditional GAN](https://arxiv.org/abs/1907.00503)
- [Synthesizing Tabular Data using Generative Adversarial Networks](https://arxiv.org/abs/1811.11264)

### Libraries
- [SDV (Synthetic Data Vault)](https://github.com/sdv-dev/SDV)
- [CTGAN](https://github.com/sdv-dev/CTGAN)
- [Synthpop](https://www.synthpop.org.uk/)

---

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Last Updated:** 2024-01-05  
**Version:** 1.0.0  
**Status:** 🟢 Active Development
