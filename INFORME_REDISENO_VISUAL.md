# Informe de rediseño visual — PetroPredict AI

**Fecha:** 3 de diciembre de 2026  
**Alcance:** modernización visual de la app Streamlit existente. Se mantuvieron la muestra, el pipeline, el modelo, los resultados y el comportamiento de filtros, exportación y clasificación.

## Resultado

La interfaz usa ahora una identidad visual oscura de analítica industrial, con acento turquesa, tarjetas y gráficos consistentes, jerarquía tipográfica, navegación con iconos y formularios agrupados por tipo de señal. El rediseño mantiene los componentes nativos de Streamlit y no sustituye la aplicación por una maqueta.

## Archivos y respaldo

- `app/app.py`: estilos, distribución y presentaciones de gráficos y métricas; respaldo anterior a los cambios en `tmp/backups/app.py.phase3.original`.
- `.streamlit/config.toml`: nueva configuración del tema, paleta, tipografía, bordes, dataframe y sidebar. No existía un archivo previo de configuración que respaldar.
- `INFORME_REDISENO_VISUAL.md`: este informe.

No se modificó la lógica de los filtros ni del CSV, ni la preparación de datos, el entrenamiento, el modelo, las probabilidades o las métricas guardadas.

## Sistema visual implementado

- Fondo `#101827`, superficies `#172438`, acento `#14B8A6`, texto `#E2E8F0` y texto secundario `#94A3B8`.
- Encabezado de sección con degradado sutil, marca, título y subtítulo.
- Menú lateral con iconos, marca 3W 2.0.0 y estado del prototipo.
- Dashboard con tarjetas para filas, clases, Macro F1 y modelo; comparación de modelos destacando el modelo seleccionado.
- Exploración con gráficos de clase/origen, disponibilidad, correlación, auditoría y filtros dentro del mismo flujo.
- Eventos con gráficos temáticos para frecuencias y distribución por señal.
- Machine Learning con KPIs del modelo elegido, tabla comparativa, matriz de confusión y F1 por clase.
- Predicción agrupada en presión, caudal y temperatura; botón principal destacado; probabilidad visual para las 10 clases más probables y tabla con todas las probabilidades.
- Información distribuida entre tarjetas para dataset, usuario objetivo, arquitectura, metodología y limitaciones.
- Estilos adaptables para el encabezado, controles y gráficos; en anchos pequeños las columnas se apilan.

## Verificaciones

| Comprobación | Resultado |
|---|---|
| `.venv` Streamlit 1.68, AppTest de Dashboard, Exploración, Eventos, Machine Learning, Predicción e Información | Aprobada; cero excepciones. |
| Siete entradas de Predicción | Aprobadas; nombres y valores manuales presentes. |
| Incremento/decremento en siete entradas | Todos los controles respondieron. Presiones usan paso 1,000 y QGL 0.01. T-TPT/T-PDG conservan el paso previo de 0.01; al partir de más decimales, + y − pueden redondear el valor original al centésimo. El comportamiento no se alteró en este rediseño. |
| Clasificación | Aprobada mediante AppTest y navegador; Random Forest devolvió `Normal Operation (etiqueta 0)` con los valores ingresados y mostró probabilidades y variables. |
| Filtros de Exploración | AppTest filtró por `P-PDG`, clases 0/105 y `POZO_REAL`; los registros mostrados cumplieron la disponibilidad y los filtros. Restablecer filtros recuperó las selecciones iniciales. |
| Exportación CSV | Descarga desde el botón del navegador aprobada. El archivo de prueba tiene 19,489 filas × 33 columnas y conserva 355,900 valores ausentes como nulos. Está en Descargas; no se agregó al proyecto. |
| Escritorio | Revisado en navegador a 1440 × 900. Tarjetas, navegación, resumen y gráficos quedaron legibles. |
| Pantalla compacta | Revisada a 390 × 844. `scrollWidth` fue 390 px (igual al viewport) en Dashboard, Predicción, probabilidades y Exploración; sin desbordamiento horizontal de página. Las tablas anchas conservan su desplazamiento interno. |
| Acceso HTTP local | Streamlit inició en `127.0.0.1:8765`; `/_stcore/health` respondió HTTP 200 (`ok`). El servidor se detuvo al terminar las comprobaciones. |
| Sintaxis y configuración | `compileall` y lectura de configuración de Streamlit completaron sin errores. |

### Integridad de los artefactos experimentales

Se compararon los SHA-256 actuales contra las copias del ZIP previo al rediseño. Los tres coinciden exactamente:

- `reports/results/metrics.json`: `87F0ED4212771D20FE1383CAE3A3A100D9BC3737F1F404CDFEF0DB228BF426B6`.
- `models/petro_predict_pipeline.joblib`: `954120ED43B65E756DE85AD0B604A4FB1C956B36BD0915147AF8BE3C687AFEF0`.
- `data/processed/sample.parquet`: `1234A87D8DBF81699BF48DA6061D904317462CC4ED88458A84DB56C8BD499007`.

El registro de métricas sigue siendo el mismo: Random Forest con Macro F1 `0.6028546`, accuracy `0.5730949` y Weighted F1 `0.5794590`. No se reentrenó el modelo.

## Consideraciones

- La escala de probabilidad del gráfico se retiró porque duplicaba la información codificada en el eje; los valores y la tabla completa no cambian.
- Los gráficos de probabilidad muestran las diez clases con mayor probabilidad para conservar legibilidad móvil; la tabla mantiene las 17 clases.
- La app sigue siendo un prototipo académico. El rediseño no constituye validación operacional ni una evaluación de accesibilidad certificada.
- No se regeneró `PetroPredict_AI_FINAL.zip`; este encargo pidió el rediseño de la aplicación y el informe, no una nueva distribución del paquete.
