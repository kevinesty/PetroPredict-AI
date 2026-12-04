import argparse
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.pipeline import train
p=argparse.ArgumentParser(); p.add_argument('--sample',default='data/processed/sample.parquet'); a=p.parse_args()
sample=Path(a.sample); sample=sample if sample.is_absolute() else ROOT/sample
print(train(sample,ROOT/'models/petro_predict_pipeline.joblib',ROOT/'reports/results'))
