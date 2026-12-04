import tempfile
import unittest
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from src.pipeline import prepare, train, source_of, group_of

class PipelineTests(unittest.TestCase):
    def test_source_and_group_metadata(self):
        self.assertEqual(source_of('WELL-0001_20190101.parquet'),'POZO_REAL')
        self.assertEqual(source_of('SIMULATED_01.parquet'),'SIMULATED')
        self.assertEqual(group_of(Path('WELL-0001_20190101.parquet')),'WELL-0001')

    def test_prepare_train_save_load_predict(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); raw=root/'raw'
            for cls in [0,1]:
                for g in range(8):
                    n=40; idx=pd.date_range('2020-01-01',periods=n,freq='min')
                    df=pd.DataFrame({'P-ANULAR':np.linspace(1,2,n)+cls*4+g/10,'P-PDG':np.linspace(2,3,n)+cls*5,'P-TPT':np.linspace(3,4,n),'P-MON-CKP':np.linspace(4,5,n),'QGL':np.linspace(5,6,n),'T-TPT':np.linspace(10,11,n),'T-PDG':np.linspace(20,21,n),'class':cls},index=idx)
                    name=f'WELL-{cls*100+g:04d}_20200101.parquet'
                    folder=raw/str(cls);folder.mkdir(parents=True,exist_ok=True);df.to_parquet(folder/name)
            sample=root/'data/processed/sample.parquet'; audit=prepare(raw,sample,root/'reports/results/audit.json',max_rows=500,seed=3)
            self.assertLessEqual(audit['selected_rows'],500)
            self.assertGreaterEqual(len(audit['selected_classes']),2)
            res=train(sample,root/'models/model.joblib',root/'reports/results',seed=4,test_size=.25)
            self.assertTrue(res['best_model'])
            bundle=joblib.load(root/'models/model.joblib')
            prediction=bundle['model'].predict(pd.read_parquet(sample)[bundle['features']].head(1))
            self.assertEqual(len(prediction),1)
            self.assertTrue(set(res['train_groups']).isdisjoint(res['test_groups']))

if __name__=='__main__': unittest.main()
