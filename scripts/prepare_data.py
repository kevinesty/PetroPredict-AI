import argparse
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.pipeline import prepare
p=argparse.ArgumentParser(); p.add_argument('--data',default='data/raw'); p.add_argument('--max-rows',type=int,default=20000); a=p.parse_args()
data=Path(a.data); data=data if data.is_absolute() else ROOT/data
print(prepare(data,ROOT/'data/processed/sample.parquet',ROOT/'reports/results/audit.json',a.max_rows))
