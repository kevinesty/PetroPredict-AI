# Informe de verificación — Fase 2 PetroPredict AI

**Fecha:** 3 de diciembre de 2026  
**Alcance:** validación de la aplicación y modelo existentes, revisión de Writeup y presentación, preparación de un guion de demostración y verificación del paquete actualizado. Se conservaron los datos, el modelo y las métricas experimentales originales. No se publicó material externo.

## Resultado ejecutivo

La aplicación se ejecutó en `.venv` con Streamlit 1.68.0. Se encontró y corrigió un defecto de resolución de importación: al ejecutar `app/app.py`, Python no tenía la raíz del proyecto en `sys.path`, y la carga de `petro_predict_pipeline.joblib` fallaba con `ModuleNotFoundError: No module named 'src'`. `app/app.py` ahora incorpora la raíz del proyecto antes de cargar el pipeline. Se preservó el archivo previo en `tmp/backups/app.py.phase2.original`.

AppTest en `.venv` terminó tras ejecutar cada una de las seis secciones; todas quedaron sin excepciones. Se verificaron filtros de Exploración, reinicio, controles de predicción y clasificación. Streamlit inició y el endpoint local de salud devolvió HTTP 200. En el navegador local se pudieron escribir los siete campos, usar incrementos/decrementos y ejecutar una predicción del modelo, que devolvió `Normal Operation (etiqueta 0)` para los valores de demostración ingresados.

El modelo guardado cargó y predijo con una fila real de la muestra. Las métricas guardadas no se cambiaron ni reentrenaron. El Writeup revisado tiene tres páginas y sus tablas concuerdan con `metrics.json`; se actualizó la redacción de impacto de la diapositiva 11 para distinguir evaluación del modelo de impacto operacional. Se creó un guion de demostración de cinco minutos.

## Aplicación, modelo y resultados reales

- Entorno validado: `.venv`, Python 3.12.4, Streamlit 1.68.0, scikit-learn 1.9.1 y pandas 3.1.2.
- Aplicación: `app/app.py`; seis secciones: Dashboard, Exploración, Eventos, Machine Learning, Predicción e Información.
- Muestra real existente: 20,000 filas; no se modificó `data/processed/sample.parquet`.
- Pipeline existente: `models/petro_predict_pipeline.joblib`, Random Forest y siete variables de entrada; no se modificó ni reentrenó.
- Partición guardada: 16,142 filas de train y 3,858 de test, con cero grupos superpuestos.
- Random Forest guardado: accuracy 0.5731, precision macro 0.6200, recall macro 0.6146, Macro F1 0.6029 y Weighted F1 0.5795.
- HistGradientBoosting registró mayor accuracy (0.7278) y Weighted F1 (0.6794), con Macro F1 inferior (0.5804). La elección de Random Forest se mantiene por Macro F1, no por accuracy.
- Se revisaron las cinco matrices guardadas: cada una es 17 × 17 y sus conteos suman 3,858 filas de test. La diagonal de Random Forest suma 2,211 aciertos (accuracy 0.5731); la de HistGradientBoosting suma 2,808 (accuracy 0.7278). No se sustituyeron las matrices.
- Random Forest tiene F1 igual a cero para clase 4 (soporte 279), clase 7 (soporte 2) y clase 107 (soporte 20). La clase 7 tiene evidencia de prueba extremadamente escasa; las otras dos indican fallos de clasificación en esta partición. No se alteraron estos resultados.

## Pruebas realizadas

| Prueba | Resultado | Evidencia y alcance |
|---|---|---|
| AppTest de las seis secciones en Streamlit 1.68 | Aprobada: cero excepciones en Dashboard, Exploración, Eventos, Machine Learning, Predicción e Información | Ejecutada en `.venv`. Incluyó una clasificación en Predicción y devolvió `Normal Operation (etiqueta 0)`. |
| Filtros de Exploración | Aprobados | AppTest filtró por disponibilidad `P-PDG`, clases 0/105 y origen `POZO_REAL`; las 30 filas de vista cumplieron las condiciones y `P-PDG` no tenía faltantes en esa vista. |
| Restablecer filtros | Aprobado | Retornó a “Todas las señales” y repuso las clases y orígenes disponibles. Sin excepciones. |
| Control CSV | Renderizado y presente en AppTest | AppTest detectó el botón “Descargar registros filtrados (CSV)”. El widget usa el resultado filtrado y exporta con `to_csv(index=False)`. No se pudo completar una descarga nueva mediante AppTest en esta fase. |
| Selección de fila y panel de observación | Parcial/no verificada directamente | La interfaz declara `on_select='rerun'` y `selection_mode='single-row'`, pero AppTest no expone interacción de selección para este dataframe. La navegación del navegador quedó anclada en Predicción; por ello no afirmo una prueba de selección de fila. |
| Siete campos de predicción en navegador | Aprobada | Se observaron los siete controles numéricos y se escribieron valores manualmente. |
| Botones +/− en navegador | Funcionan con una salvedad de precisión | Se pulsó Increment y luego Decrement en cada uno de los siete controles; todos respondieron. Las cuatro presiones retornaron exactamente al valor inicial (paso de 1,000); QGL usó 0.01. Las temperaturas usan paso 0.01 y, si el valor inicial tiene más precisión (p. ej., T-PDG 36.2347 o T-TPT 116.976), el ciclo ajustó al centésimo y no recuperó el valor inicial exacto. La escritura manual y el botón de clasificación conservaron los decimales ingresados. |
| Predicción en navegador local | Aprobada | Se pulsó “Clasificar observación” con valores manuales; la aplicación mostró la clase `Normal Operation (etiqueta 0)` y las tablas de resultado. El resultado es una demostración puntual, no una métrica. |
| HTTP local de Streamlit | Aprobada | Aplicación iniciada en `http://127.0.0.1:8765/`; endpoint de salud respondió HTTP 200 (`ok`). |
| Carga y predicción directa desde el artefacto | Aprobada | Joblib cargó el pipeline y produjo una predicción y 17 probabilidades sobre una fila existente de `sample.parquet`. |
| Métricas y grupos | Aprobada, solo lectura | Se leyó `metrics.json`: 17 clases reportadas; intersección entre grupos train/test igual a cero. Métricas preservadas sin recalcular. |
| `python -m unittest discover -s tests -v` | Aprobada: 2/2 | Estas pruebas generan Parquet sintéticos temporales para probar preparación, entrenamiento de prueba, serialización y grupos. No son métricas ni pruebas de desempeño con datos 3W. |
| `python -m compileall -q app src scripts tests` | Aprobada | Compilación sintáctica de fuentes. |
| `python -m pip check` | Aprobada | No encontró dependencias declaradas rotas en `.venv`. |

### Incidencia con AppTest y Streamlit 1.68

La ejecución previa en sandbox se detenía al construir el socket interno de asyncio de Windows (Proactor), incluso con una prueba mínima de AppTest. El proceso quedaba bloqueado antes de terminar la prueba. Con el permiso de ejecución local requerido para socket local, AppTest en `.venv` Streamlit 1.68.0 sí completó y pasó las comprobaciones descritas. Esto no requirió degradar Streamlit ni modificar la aplicación para evitar AppTest.

### Evidencia de ejecución web y corrección

La primera carga de la página Predicción produjo `ModuleNotFoundError: No module named 'src'`, porque Streamlit ejecuta el script desde el subdirectorio `app`. Se añadió `ROOT` a `sys.path` en `app/app.py` antes de cargar el pipeline. Después, el navegador local mostró los siete campos y ejecutó una predicción real.

## Revisión académica y documental

- **Writeup DOCX/PDF:** lectura de párrafos y tablas; el PDF se renderizó y revisó visualmente en tres páginas. Contiene problema, objetivo, dataset y muestreo, metodología, grupos, modelos, métricas globales y por clase, arquitectura, usuarios objetivo, impacto potencial y limitaciones. No afirma ahorros ni validación de campo. Las tablas corresponden a las métricas originales guardadas. No se modificaron estos documentos.
- **Presentación:** 12 diapositivas. Se identificó en la diapositiva 11 la frase ambigua “Medimos rendimiento, cobertura, errores y tiempo”. Se corrigió a “La evaluación del modelo reporta métricas, cobertura por clase y tiempo de inferencia; no se ha medido impacto operacional ni ahorro.” Se mantuvo el número y diseño general de diapositivas. Respaldo previo en `tmp/backups/Presentacion_PetroPredict_AI.phase2.original.pptx`; la diapositiva modificada se renderizó y revisó.
- **Guion existente:** sus afirmaciones sobre impacto son prospectivas y no dicen que se hayan medido ahorros. Se mantiene sin sobrescribir.
- **Guion de demostración nuevo:** `Guion_Demostracion_5_minutos.md`, cronometraje y pasos concretos, métricas y limitaciones verificadas.

## Cambios de esta fase

1. `app/app.py`: incorporación de la raíz del proyecto a `sys.path`, para que el paquete `src` pueda importarse al iniciar Streamlit desde el directorio de la aplicación.
2. `Presentacion_PetroPredict_AI.pptx`: aclaración de impacto en diapositiva 11. El original se conserva bajo `tmp/backups/`.
3. `Guion_Demostracion_5_minutos.md`: guion académico de cinco minutos basado en resultados existentes.
4. `INFORME_VERIFICACION_FASE_2.md`: este registro de pruebas, hallazgos y limitaciones.

No se modificaron el dataset original ni la muestra, el pipeline de entrenamiento, el modelo, `metrics.json` ni los resultados experimentales.

## ZIP de entrega

Se regeneró `PetroPredict_AI_FINAL.zip` en el directorio padre del proyecto. El archivo tiene 30 miembros y pesa 8,668,411 bytes. `ZipFile.testzip()` devolvió `None`; contiene el modelo, la muestra reducida, el informe, el guion, la aplicación y la presentación actualizadas. No contiene ningún Parquet en `data/raw/` ni el directorio `tmp/` de respaldos.

## Pendientes y preparación para entrega

1. Verificar en navegador una interacción de selección de fila y una descarga CSV nueva; AppTest confirma filtros y presencia del widget, no completa esas dos acciones.
2. Grabar y revisar el video de presentación. Este informe y el guion no constituyen un video ni prueban una publicación web externa.
3. Resolver en la versión final los avisos deprecados `use_container_width` cuando corresponda, sin que afecten la ejecución actual.
4. Revisar versiones reproducibles en otra máquina y compatibilidad de joblib con el entorno de entrega.
5. La validez externa sigue limitada por una sola partición agrupada, desbalance de clases y representatividad no demostrada.
6. Si se quiere conservar precisión mayor a dos decimales al usar los botones de T-TPT/T-PDG, se requiere una decisión explícita de paso compatible con la resolución física reportada; no se alteraron en esta fase los tres campos que ya habían sido reportados como funcionales.

**Evaluación:** la aplicación local, el artefacto de modelo, los resultados guardados y los documentos principales están preparados para demostración controlada. La entrega no queda completa académicamente hasta grabar/revisar el video y cerrar las verificaciones directas de selección de fila y descarga CSV indicadas.
