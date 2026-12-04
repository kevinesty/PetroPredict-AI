# Resumen de ejecución — PetroPredict AI

## Estado de la entrega

Se completó el proyecto existente con datos reales 3W Petrobras 2.0.0: preparación reproducible, entrenamiento comparativo, aplicación Streamlit habilitada, informe, writeup DOCX/PDF, presentación de 12 diapositivas, guion y ZIP. El corpus original completo se excluye de la entrega.

## Datos utilizados

- Filas leídas: 72,558,918
- Filas seleccionadas: 20,000
- Clases: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 101, 102, 105, 106, 107, 108, 109
- Orígenes: {'POZO_REAL': 10019, 'SIMULATED': 9801, 'DRAWN': 180}

Variables candidatas definidas: P-ANULAR, P-PDG, P-TPT, P-MON-CKP, QGL, T-TPT y T-PDG. El pipeline audita existencia y faltantes al incorporar los Parquet. La muestra queda limitada a 20,000 filas y excluye metadatos/etiquetas de predictores.

## Modelos y métricas

- Modelos evaluados: DummyClassifier, Logistic Regression, Decision Tree, Random Forest, HistGradientBoosting
- Mejor Macro F1: Random Forest (0.6029); accuracy=0.5731; weighted F1=0.5795
- Train/test: 16,142/3,858 filas; cobertura 17 etiquetas en test; grupos sin solapamiento

## Pruebas realizadas

Este empaquetador no ejecuta preparación, entrenamiento ni pruebas. Consulte INFORME_VERIFICACION_FASE_1.md para el registro de verificaciones de esta entrega. Las pruebas unitarias usan Parquet sintéticos temporales; no son métricas del modelo ni prueban generalización.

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
