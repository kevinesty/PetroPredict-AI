# Informe de verificación — Fase 1 PetroPredict AI

**Fecha:** 3 de diciembre de 2026  
**Alcance:** inspección y alineación de archivos de entrega, README y ZIP. No se descargó ni modificó el dataset, no se reentrenó el modelo ni se alteraron las métricas o el diseño de la aplicación. No se publicó contenido externo.

## Resultado ejecutivo

La carpeta contiene la aplicación Streamlit, muestra 3W reducida, pipeline Random Forest serializado, métricas, auditoría, scripts, pruebas, writeup DOCX/PDF, presentación y guion. El ZIP previo estaba íntegro, pero desactualizado: su `app/app.py` tenía 9,878 bytes frente a 18,986 bytes en la carpeta local y no incluía las mejoras de Exploración actuales. Se actualizó el README, se corrigió el texto del empaquetador que afirmaba pruebas no ejecutadas por ese script y se generó un nuevo ZIP. El ZIP nuevo se validó después de generarlo.

Las métricas conservadas coinciden con `reports/results/metrics.json`; no se recalcularon. El modelo guardado carga en el entorno virtual y predice con una fila real de la muestra. Las pruebas unitarias pasan; estas usan datos sintéticos temporales. Streamlit AppTest con el Python global ejecutó la aplicación y envió una predicción sin excepciones. La misma prueba en `.venv` con Streamlit 1.68 no concluyó y se interrumpió; por ello el resultado exitoso corresponde solo a Streamlit 1.58 del Python global.

## Estructura inspeccionada

- `app/app.py`: aplicación con Dashboard, Exploración, Eventos, Machine Learning, Predicción e Información.
- `data/processed/sample.parquet`: muestra de 20,000 × 33 con etiquetas y metadatos de procedencia.
- `models/petro_predict_pipeline.joblib`: pipeline que contiene Random Forest y las siete variables de entrada.
- `src/pipeline.py`: preparación, muestreo, división por grupos, comparación, evaluación y serialización.
- `scripts/`: descarga oficial, preparación, entrenamiento, generación de materiales y empaquetado.
- `reports/results/metrics.json` y `audit.json`: resultados guardados y auditoría.
- `tests/test_pipeline.py`: dos pruebas unitarias.
- `docs/`: arquitectura y referencias.
- Raíz: README, resumen, informe de optimización, auditoría académica, Writeup DOCX/PDF, PowerPoint y guion.
- `data/raw/dataset/`: Parquet fuente presentes localmente. El ZIP debe excluir esos Parquet.

## Datos y modelo comprobados

- Fuente declarada: 3W Petrobras 2.0.0; 72,558,918 filas etiquetadas y 2,228 archivos en la auditoría guardada.
- Muestra: 20,000 filas, 17 clases, 2,228 instancias, 489 grupos y 40 pozos reales identificados por nombre. Orígenes: POZO_REAL 10,019; SIMULATED 9,801; DRAWN 180.
- Split experimental guardado: 16,142 train / 3,858 test; 17 clases en ambos lados y cero grupos solapados.
- Modelo elegido: Random Forest por Macro F1 = 0.6029 (accuracy = 0.5731, precision macro = 0.6200, recall macro = 0.6146, weighted F1 = 0.5795).
- HistGradientBoosting tiene la mayor accuracy (0.7278) y weighted F1 (0.6794), pero Macro F1 = 0.5804; no se altera la selección previa por Macro F1.
- El pipeline contiene las señales P-ANULAR, P-PDG, P-TPT, P-MON-CKP, QGL, T-TPT y T-PDG. Carga directa en `.venv` correcta; una fila de la muestra produjo clase 0 y probabilidades de forma (1, 17). Esta predicción de comprobación no es una métrica de rendimiento.

## Archivos modificados y copias preservadas

1. `README.md`: reemplazado por descripción de problema/alcance, fuente del dataset, arquitectura, Windows, comandos, resultados reales, estructura, dependencias y limitaciones.
2. `scripts/package_project.py`: se quitó una cadena de pruebas fija que decía que empaquetar había ejecutado entrenamiento, AppTest, compilación y validaciones. El resumen ahora indica que el empaquetador no ejecuta pruebas y remite a este informe.
3. `RESUMEN_EJECUCION.md`: regenerado por el script de empaquetado. Conserva conteos y métricas de los JSON y evita afirmar que el empaquetador acaba de ejecutar pruebas.
4. `PetroPredict_AI_FINAL.zip` en la carpeta padre: regenerado desde el proyecto alineado.

Las versiones previas de README, resumen y script están preservadas en `tmp/backups/`. El ZIP previo está preservado como `PetroPredict_AI_FINAL.zip.bak` junto al ZIP de entrega. Esas copias no se incluyen en el nuevo ZIP.

## Verificaciones ejecutadas

| Comprobación | Resultado | Tipo / alcance |
|---|---|---|
| `python -m unittest discover -s tests -v` con `.venv` | 2/2 aprobadas | Los Parquet son sintéticos temporales; valida funciones, no rendimiento con datos reales. |
| `python -m compileall -q app src scripts tests` con `.venv` | Aprobado | Parseo/compilación sintáctica de los módulos Python. |
| `python -m pip check` con `.venv` | No se encontraron requisitos rotos | Verifica consistencia declarada de dependencias instaladas; no certifica compatibilidad del joblib en otros entornos. |
| Carga del modelo con `.venv` | Aprobada | Pipeline joblib cargado desde el archivo de entrega local. |
| Predicción y probabilidades sobre una fila real de `sample.parquet` | Aprobada; una clase, `predict_proba` de forma (1, 17) | Comprobación funcional puntual, no evaluación estadística. |
| Streamlit AppTest con Python global / Streamlit 1.58 | Dashboard y Predicción sin excepciones; 7 campos; envío muestra “Clase estimada: Normal Operation (etiqueta 0)” y 2 tablas | Ejecuta la aplicación en AppTest; clasificación funcional con los valores iniciales del formulario. Emitió avisos deprecados por `use_container_width`. |
| Streamlit AppTest con `.venv` / Streamlit 1.68 | No concluyó tras más de 70 s; interrumpida | No aprobada ni declarada funcional en esa versión. |
| Generación de documentos | No ejecutada en esta fase | Se inspeccionaron los archivos existentes; los documentos originales no se regeneraron ni sobrescribieron. |
| ZIP nuevo | 28 miembros; aprox. 8.66 MB; integridad CRC aprobada (`testzip()` devuelve `None`); app coincide byte a byte; incluye muestra, modelo e informe; cero Parquet/ZIP en `data/raw/`; no incluye backups | Empaquetado verificado. |

## Inconsistencias observadas / pendientes

1. `Presentacion_PetroPredict_AI.pptx`, diapositiva 11, dice “Medimos rendimiento, cobertura, errores y tiempo”. La cobertura, métricas y tiempos aparecen en artefactos; la frase puede confundirse con medición de impacto o prueba operacional. Aclarar en la siguiente revisión que son métricas de evaluación del modelo y no impacto en campo.
2. El Writeup tiene un PDF de 3 páginas y tablas; no se regeneró ni se hizo render visual del DOCX/PDF en esta fase. El guion y la presentación contienen métricas redondeadas consistentes con `metrics.json` en las partes inspeccionadas.
3. `requirements.txt` declara rangos amplios y no fija la versión de scikit-learn, pese al modelo joblib. README deja documentadas las versiones usadas en esta comprobación; para otra máquina conviene fijar el entorno de inferencia.
4. En `app/app.py` quedan avisos de Streamlit por uso de `use_container_width`; no impidieron la ejecución con la versión global probada. No se cambió el diseño ni los widgets en esta fase.
5. El AppTest en Streamlit 1.68 permanece sin verificar; requiere repetirse en el entorno de destino. No se pudo afirmar arranque HTTP independiente mediante navegador/puerto local; la comprobación de esta fase fue AppTest.
6. No hay video ni despliegue público evidenciado en el proyecto. Se mantienen como tareas de siguientes fases según la rúbrica; no se publicó nada.
7. La ejecución real de preparación/entrenamiento guardada en los JSON es histórica; no se repitió en esta fase para preservar el modelo y resultados existentes.

## Pendientes para fases siguientes

1. Grabar y revisar una demostración de la aplicación; documentar en el video que se trata de clasificación de una observación y presentar sus límites.
2. Preparar publicación en GitHub o Kaggle y una URL/video según la rúbrica, previa revisión y aprobación de la publicación; no se ha realizado.
3. Revisar la presentación conforme a la plantilla oficial y ajustar la redacción de impacto sin atribuir mediciones de campo.
4. Estabilizar versiones de dependencias y repetir la prueba en la versión Streamlit prevista para la exposición.
5. Si se requiere nueva evaluación, hacerla como experimento nuevo y reportar resultados aparte, sin borrar las métricas actuales.

## ZIP de entrega

Ruta: `PetroPredict_AI_FINAL.zip` en el directorio padre de esta carpeta. Contiene código, configuración, muestra reducida, modelo, métricas, documentación, presentación y guion. Excluye `data/raw/*.parquet`, entornos virtuales, cachés y temporales. Se preservó el ZIP previo con sufijo `.bak`.
