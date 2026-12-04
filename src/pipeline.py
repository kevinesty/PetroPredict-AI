from __future__ import annotations

import json
import re
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, precision_score, recall_score)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

FEATURES = ["P-ANULAR", "P-PDG", "P-TPT", "P-MON-CKP", "QGL", "T-TPT", "T-PDG"]
_EVENT_LABELS = {0:"Normal Operation",1:"Abrupt Increase of BSW",2:"Spurious Closure of DHSV",3:"Severe Slugging",4:"Flow Instability",5:"Rapid Productivity Loss",6:"Quick Restriction in PCK",7:"Scaling in PCK",8:"Hydrate in Production Line",9:"Hydrate in Service Line"}
LABELS = {**_EVENT_LABELS, **{k+100:f"{v} (transient)" for k,v in _EVENT_LABELS.items() if k>0}}

class FeatureSanitizer(BaseEstimator, TransformerMixin):
    """Replace infinities and cap extreme values using train-only quantiles."""
    def fit(self, X, y=None):
        a=np.asarray(X,dtype=np.float64).copy()
        a[~np.isfinite(a)]=np.nan
        self.lower_=np.nanquantile(a,.001,axis=0)
        self.upper_=np.nanquantile(a,.999,axis=0)
        self.lower_=np.where(np.isfinite(self.lower_),self.lower_,-1e10)
        self.upper_=np.where(np.isfinite(self.upper_),self.upper_,1e10)
        self.lower_=np.maximum(self.lower_,-1e10);self.upper_=np.minimum(self.upper_,1e10)
        return self
    def transform(self,X):
        a=np.asarray(X,dtype=np.float64).copy()
        a[~np.isfinite(a)]=np.nan
        return np.clip(a,self.lower_,self.upper_)

def source_of(name: str) -> str:
    n = name.upper()
    return "POZO_REAL" if n.startswith("WELL") else "SIMULATED" if n.startswith("SIMULATED") else "DRAWN" if n.startswith("DRAWN") else "UNKNOWN"

def group_of(path: Path) -> str:
    # Real wells are grouped by physical well; synthetic/drawn records by source instance.
    m = re.match(r"(WELL[-_][^_]+)", path.stem, re.I)
    return m.group(1) if m else path.stem

def _class_representatives(values):
    """Return a midpoint from the longest contiguous run of each observed class."""
    values=np.asarray(values); runs={};start=0
    for end in range(1,len(values)+1):
        if end==len(values) or values[end]!=values[start]:
            label=int(values[start]);length=end-start
            if label not in runs or length>runs[label][0]:runs[label]=(length,(start+end-1)//2)
            start=end
    return [pos for _,pos in sorted(runs.values(),key=lambda x:x[1])]

def _split(X,y,groups,test_size,seed):
    # Repeat group holdouts and choose one with maximal label coverage on both sides.
    best=None; best_score=-1; classes=set(y.unique())
    for rs in range(seed,seed+80):
        a,b=next(GroupShuffleSplit(n_splits=1,test_size=test_size,random_state=rs).split(X,y,groups))
        score=len(set(y.iloc[a]) & classes)+len(set(y.iloc[b]) & classes)
        if score>best_score: best=(a,b);best_score=score
        if score==2*len(classes): break
    return best

def train(data_path: Path, model_path: Path, results_dir: Path, seed=42, test_size=.25):
    df=pd.read_parquet(data_path)
    features=[f for f in FEATURES if f in df.columns and df[f].notna().any() and df[f].nunique(dropna=True)>1]
    if not features: raise ValueError("No hay variables seleccionables en la muestra.")
    d=df.dropna(subset=["class"]).copy(); y=d["class"].astype(int); X=d[features].apply(pd.to_numeric,errors="coerce")
    groups=d["_group"].astype(str)
    tr,te=_split(X,y,groups,test_size,seed)
    imputer=lambda:SimpleImputer(strategy="median",add_indicator=True)
    clean=lambda:[("sanitize",FeatureSanitizer()),("imputer",imputer())]
    models={"DummyClassifier":Pipeline(clean()+[("model",DummyClassifier(strategy="most_frequent"))]),"Logistic Regression":Pipeline(clean()+[("scale",StandardScaler()),("model",LogisticRegression(max_iter=1000,class_weight="balanced",random_state=seed))]),"Decision Tree":Pipeline(clean()+[("model",DecisionTreeClassifier(max_depth=12,min_samples_leaf=5,class_weight="balanced",random_state=seed))]),"Random Forest":Pipeline(clean()+[("model",RandomForestClassifier(n_estimators=160,max_depth=18,min_samples_leaf=3,class_weight="balanced_subsample",n_jobs=-1,random_state=seed))]),"HistGradientBoosting":Pipeline(clean()+[("model",HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,l2_regularization=1.0,random_state=seed))])}
    metrics=[]; reports={}; matrices={}; best_name=None; best=-1; best_model=None
    for name,model in models.items():
        start=time.perf_counter(); model.fit(X.iloc[tr],y.iloc[tr]); fit=time.perf_counter()-start
        start=time.perf_counter(); pred=model.predict(X.iloc[te]); infer=(time.perf_counter()-start)/max(1,len(te))
        macro=f1_score(y.iloc[te],pred,average="macro",zero_division=0)
        metrics.append({"model":name,"train_seconds":fit,"inference_seconds_per_row":infer,"accuracy":accuracy_score(y.iloc[te],pred),"precision_macro":precision_score(y.iloc[te],pred,average="macro",zero_division=0),"recall_macro":recall_score(y.iloc[te],pred,average="macro",zero_division=0),"f1_macro":macro,"f1_weighted":f1_score(y.iloc[te],pred,average="weighted",zero_division=0)})
        reports[name]=classification_report(y.iloc[te],pred,output_dict=True,zero_division=0)
        labs=sorted(set(y.iloc[tr])|set(y.iloc[te])); matrices[name]={"labels":labs,"matrix":confusion_matrix(y.iloc[te],pred,labels=labs).tolist()}
        if name!="DummyClassifier" and macro>best: best=macro;best_name=name;best_model=model
    model_path.parent.mkdir(parents=True,exist_ok=True); results_dir.mkdir(parents=True,exist_ok=True)
    train_X=X.iloc[tr].replace([np.inf,-np.inf],np.nan)
    input_profile={f:{"median":float(train_X[f].median()) if train_X[f].notna().any() else 0.0,"min":float(train_X[f].min()) if train_X[f].notna().any() else None,"max":float(train_X[f].max()) if train_X[f].notna().any() else None} for f in features}
    joblib.dump({"model":best_model,"features":features,"labels":LABELS,"selected_model":best_name,"input_profile":input_profile},model_path)
    result={"best_model":best_name,"features":features,"label_names":LABELS,"rows":len(df),"train_rows":len(tr),"test_rows":len(te),"train_groups":sorted(set(groups.iloc[tr])),"test_groups":sorted(set(groups.iloc[te])),"class_coverage":{"train":sorted(set(y.iloc[tr].astype(int))),"test":sorted(set(y.iloc[te].astype(int))),"all":sorted(set(y.astype(int)))},"metrics":metrics,"reports":reports,"confusion_matrices":matrices,"sample_path":str(data_path),"model_path":str(model_path)}
    (results_dir/"metrics.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    return result

def prepare(data_root: Path, sample_path: Path, audit_path: Path, max_rows=20000, seed=42):
    if max_rows<=0 or max_rows>30000:raise ValueError('max_rows debe estar entre 1 y 30,000.')
    files=sorted(data_root.rglob("*.parquet")); audit={"files":len(files),"rows":0,"classes":{},"sources":{},"features":{},"instances":[]}
    # Two-pass scan: read at most one source file at a time; never concatenate the full corpus.
    candidates=[]; class_totals={}; source_totals={}; feat_missing={f:0 for f in FEATURES}; feat_seen={f:0 for f in FEATURES}
    for file_index,f in enumerate(files,1):
        if file_index%100==0 or file_index==len(files):print(f'Auditados {file_index:,}/{len(files):,} archivos',flush=True)
        try: d=pd.read_parquet(f)
        except Exception as e:
            audit.setdefault("read_errors",[]).append({"file":str(f),"error":str(e)}); continue
        if "class" not in d: continue
        d["class"]=pd.to_numeric(d["class"],errors="coerce"); d=d[d["class"].notna()]
        if d.empty: continue
        n=len(d); audit["rows"]+=n; source=source_of(f.name); source_totals[source]=source_totals.get(source,0)+n
        for k,v in d["class"].value_counts().items(): class_totals[str(int(k))]=class_totals.get(str(int(k)),0)+int(v)
        for feature in FEATURES:
            if feature in d:
                feat_seen[feature]+=n; feat_missing[feature]+=int(d[feature].isna().sum())
            else: feat_missing[feature]+=n
        counts=d["class"].value_counts(); dominant=int(counts.index[0])
        item={"path":f,"rows":n,"class":dominant,"folder_label":f.parent.name,"source":source,"group":group_of(f),"class_representatives":_class_representatives(d["class"].astype(int).to_numpy())}
        candidates.append(item)
        audit["instances"].append({"file":f.name,"event_folder":f.parent.name,"source":source,"rows":n,"group":item["group"]})
    audit["classes"]=class_totals; audit["sources"]=source_totals
    audit["features"]={f:{"present":feat_seen[f]>0,"missing_pct":100*feat_missing[f]/max(1,audit["rows"]),"nunique":None} for f in FEATURES}
    if not candidates: raise FileNotFoundError(f"No hay Parquet etiquetados en {data_root}.")
    # Pick instance files round-robin across labels and source, then sample at regular time intervals.
    rng=np.random.default_rng(seed); by_key={}
    # Folder labels 0-9 identify event types; class values inside files may also include normal and transient phases.
    for item in candidates: by_key.setdefault((item["folder_label"],item["source"]),[]).append(item)
    keys=list(by_key); rng.shuffle(keys)
    for group in by_key.values(): rng.shuffle(group)
    ordered=[]
    while any(by_key.values()):
        for key in keys:
            if by_key[key]: ordered.append(by_key[key].pop())
    selected=[]; budget=int(max_rows)
    for ix,item in enumerate(ordered):
        if budget<=0: break
        if (ix+1)%100==0 or ix+1==len(ordered):print(f'Muestreadas {ix+1:,}/{len(ordered):,} instancias; {max_rows-budget:,}/{max_rows:,} filas',flush=True)
        d=pd.read_parquet(item["path"])
        d=d.reset_index().rename(columns={d.index.name or "index":"timestamp"})
        d["class"]=pd.to_numeric(d["class"],errors="coerce"); d=d[d["class"].notna()]
        remaining_files=max(1,len(ordered)-ix)
        take=min(budget,len(d),max(1,int(np.ceil(budget/remaining_files))))
        reps=item["class_representatives"]
        if len(reps)>take: reps=[reps[i] for i in np.linspace(0,len(reps)-1,take,dtype=int)]
        idx=list(dict.fromkeys(reps))
        if len(idx)<take:
            for candidate in np.linspace(0,len(d)-1,min(len(d),take*5),dtype=int):
                if int(candidate) not in idx:idx.append(int(candidate))
                if len(idx)>=take:break
        idx=sorted(idx[:take])
        part=d.iloc[idx].copy(); part["_instance"]=str(item["path"].relative_to(data_root));part["_group"]=item["group"];part["_source"]=item["source"]
        selected.append(part);budget-=len(part)
    sample=pd.concat(selected,ignore_index=True).drop_duplicates(subset=["_instance","timestamp"])
    for feature in FEATURES:
        audit["features"][feature]["nunique_sample"]=int(sample[feature].nunique(dropna=True)) if feature in sample else 0
        audit["features"][feature]["constant_sample"]=bool(audit["features"][feature]["nunique_sample"]<=1)
    sample_path.parent.mkdir(parents=True,exist_ok=True); sample.to_parquet(sample_path,index=False,compression="brotli")
    audit["selected_rows"]=len(sample);audit["reduction_pct"]=100*(1-len(sample)/max(1,audit["rows"]))
    audit["selected_classes"]={str(int(k)):int(v) for k,v in sample["class"].value_counts().sort_index().items()}
    audit["selected_sources"]={str(k):int(v) for k,v in sample["_source"].value_counts().items()}
    audit["selected_instances"]=int(sample["_instance"].nunique());audit["selected_groups"]=int(sample["_group"].nunique())
    audit["selected_real_wells"]=int(sample.loc[sample["_source"]=="POZO_REAL","_group"].nunique())
    audit_path.parent.mkdir(parents=True,exist_ok=True);audit_path.write_text(json.dumps(audit,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
    report=sample_path.parents[2]/"INFORME_OPTIMIZACION_DATASET.md"
    class_lines="\n".join(f"| {k} | {v} |" for k,v in sorted(audit["selected_classes"].items(),key=lambda x:int(x[0])))
    source_lines="\n".join(f"| {k} | {v} |" for k,v in sorted(audit["selected_sources"].items()))
    groups=sample["_group"].nunique(); wells=sample.loc[sample["_source"]=="POZO_REAL","_group"].nunique()
    report.write_text(f"""# Informe de optimización del dataset

## Cantidades verificadas

- Archivos Parquet examinados: {audit['files']:,}
- Filas etiquetadas leídas: {audit['rows']:,}
- Filas seleccionadas: {audit['selected_rows']:,}
- Reducción: {audit['reduction_pct']:.2f}%
- Grupos en la muestra: {groups}
- Pozos reales identificados por nombre de archivo: {wells}

## Clases conservadas en la muestra

| Etiqueta `class` | Observaciones |
|---:|---:|
{class_lines}

## Fuentes observadas en la muestra

| Origen inferido del nombre | Observaciones |
|---|---:|
{source_lines}

## Variables candidatas

"""+"\n".join(f"- **{k}**: presente={v['present']}; faltantes={v['missing_pct']:.2f}% (sobre filas leídas)" for k,v in audit['features'].items())+"""

## Criterio y limitaciones

Se leyeron los Parquet de uno en uno. Las instancias se recorrieron de forma intercalada por carpeta de evento y origen. Dentro de cada archivo se conserva un punto medio del tramo contiguo más largo de cada clase observada, y se completa la cuota con posiciones espaciadas temporalmente. Esto mejora la posibilidad de conservar clases transitorias, pero no demuestra representatividad estadística ni garantiza que todas las clases sobrevivan a una cuota pequeña. El origen se infiere del nombre de archivo siguiendo la convención oficial. Inspeccione `reports/results/audit.json` para el detalle por instancia.
""",encoding="utf-8")
    return audit
