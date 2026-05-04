"""
Main Entry Point - Synthetic Data Generation Pipeline
"""

import pandas as pd
from sklearn.datasets import fetch_california_housing
from src.pipeline import SyntheticPipeline


def main():
    """Main function - Quick demo"""
    print("\n" + "="*80)
    print("🚀 Synthetic Data Generation - Quick Demo")
    print("="*80)
    
    # Load sample dataset
    print("\n📥 Loading California Housing dataset...")
    data = fetch_california_housing()
    df = pd.DataFrame(data.data, columns=data.feature_names)
    df['Target'] = data.target
    print(f"   Dataset shape: {df.shape}")
    
    # Create pipeline
    print("\n🔧 Creating pipeline...")
    pipeline = SyntheticPipeline(noise_scale=0.8)
    
    # Run complete workflow
    print("\n▶️  Running pipeline: fit → generate → evaluate")
    synthetic_df = pipeline.run(df, n_samples=1000, target_col='Target')
    
    # Save results
    output_path = 'outputs/tables/synthetic_output.csv'
    synthetic_df.to_csv(output_path, index=False)
    print(f"\n💾 Synthetic data saved to: {output_path}")
    
    print("\n" + "="*80)
    print("✅ Demo Complete!")
    print("="*80)
    print("\n📚 Next steps:")
    print("   - Check examples/ folder for more demos")
    print("   - Run: python examples/demo_visualization.py")
    print("   - Run: python examples/demo_performance.py")
    print("   - Run: python examples/demo_benchmark.py")
    print("="*80)


if __name__ == "__main__":
    main()
