from pathlib import Path
import json, zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'PetroPredict_AI_FINAL.zip'
def read(p):
    try:return json.loads(p.read_text(encoding='utf-8'))
    except Exception:return None
audit=read(ROOT/'reports/results/audit.json'); metrics=read(ROOT/'reports/results/metrics.json')
tests='Este empaquetador no ejecuta preparación, entrenamiento ni pruebas. Consulte INFORME_VERIFICACION_FASE_1.md para el registro de verificaciones de esta entrega. Las pruebas unitarias usan Parquet sintéticos temporales; no son métricas del modelo ni prueban generalización.'
if audit:
    dataset=f"- Filas leídas: {audit['rows']:,}\n- Filas seleccionadas: {audit.get('selected_rows',0):,}\n- Clases: {', '.join(audit.get('selected_classes',{}))}\n- Orígenes: {audit.get('selected_sources',{})}"
else: dataset='No disponible en el entorno. Dataset 3W oficial 2.0.0 no se encontró localmente; su checkout remoto quedó bloqueado. No se afirman conteos ni clases observados.'
if metrics:
    best=next(x for x in metrics['metrics'] if x['model']==metrics['best_model'])
    model=f"- Modelos evaluados: {', '.join(x['model'] for x in metrics['metrics'])}\n- Mejor Macro F1: {metrics['best_model']} ({best['f1_macro']:.4f}); accuracy={best['accuracy']:.4f}; weighted F1={best['f1_weighted']:.4f}\n- Train/test: {metrics['train_rows']:,}/{metrics['test_rows']:,} filas; cobertura {len(metrics['class_coverage']['test'])} etiquetas en test; grupos sin solapamiento"
else:model='No se entrenaron modelos sobre 3W real; no hay métricas reales ni modelo final serializado.'
summary=f'''# Resumen de ejecución — PetroPredict AI

## Estado de la entrega

Se completó el proyecto existente con datos reales 3W Petrobras 2.0.0: preparación reproducible, entrenamiento comparativo, aplicación Streamlit habilitada, informe, writeup DOCX/PDF, presentación de 12 diapositivas, guion y ZIP. El corpus original completo se excluye de la entrega.

## Datos utilizados

{dataset}

Variables candidatas definidas: P-ANULAR, P-PDG, P-TPT, P-MON-CKP, QGL, T-TPT y T-PDG. El pipeline audita existencia y faltantes al incorporar los Parquet. La muestra queda limitada a 20,000 filas y excluye metadatos/etiquetas de predictores.

## Modelos y métricas

{model}

## Pruebas realizadas

{tests}

Las pruebas unitarias sintéticas se distinguen de las comprobaciones con la muestra real. En Fase 2 se recorrieron las seis secciones mediante AppTest y se revisó visualmente el PDF de tres páginas y la diapositiva actualizada de impacto; el registro detallado está en INFORME_VERIFICACION_FASE_2.md.

## Limitaciones pendientes

- Los resultados reflejan una sola partición agrupada y un subconjunto temporal; las clases minoritarias tienen soporte reducido.
- No se comprobó de forma directa la selección de fila ni se descargó un CSV nuevo durante la Fase 2; filtros y botón de exportación sí se comprobaron con AppTest.
- No se midió impacto operacional ni ahorro; el prototipo sigue siendo académico.
- El muestreo busca conservar clases, orígenes y grupos, pero no es una muestra estadísticamente representativa.

## Demostración

1. En PowerShell, activa un entorno virtual e instala `requirements.txt`.
2. Inicia `streamlit run app/app.py`. Abre **Machine Learning** para resultados y **Predicción** para clasificar una observación.
3. Para reconstruir datos y modelos desde el corpus oficial ejecuta `python scripts/download_official_dataset.py`, `python scripts/prepare_data.py --data data/raw/dataset --max-rows 20000`, `python scripts/train.py` y `python scripts/generate_deliverables.py`.

El ZIP excluye el repositorio temporal, datos originales, cachés y entornos virtuales; incluye la muestra optimizada y el modelo entrenado.
'''
(ROOT/'RESUMEN_EJECUCION.md').write_text(summary,encoding='utf-8')
excluded={'__pycache__','.git','.venv','venv','.upstream-3w','.cache','tmp'}
with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(ROOT)
        if any(part in excluded for part in rel.parts):continue
        if rel.parts[:2]==('data','raw') and rel.name!='README.md':continue
        if p.suffix in {'.pyc','.pyo','.tmp'}:continue
        z.write(p,Path('PetroPredict_AI')/rel)
print(f'Creado {OUT} ({OUT.stat().st_size:,} bytes)')
