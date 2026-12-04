# Auditoría académica integral — PetroPredict AI

**Fecha:** 3 de diciembre de 2026  
**Alcance:** inspección de los artefactos existentes y pruebas no destructivas. No se reentrenó el modelo, no se descargó el dataset, no se modificaron la muestra ni las métricas, y no se publicó la aplicación.

## 1. Resumen ejecutivo

PetroPredict AI contiene un clasificador supervisado entrenado con una muestra del dataset oficial 3W Petrobras 2.0.0, un pipeline serializado que se carga y predice, una aplicación Streamlit, resultados comparativos reproducibles, pruebas, un writeup DOCX/PDF, una presentación y un guion. La evaluación usa una partición por grupos sin intersección de grupos de entrenamiento y prueba. El modelo Random Forest obtuvo Macro F1 de **0.6029**; HistGradientBoosting obtuvo mayor accuracy (**0.7278**) pero menor Macro F1 (**0.5804**).

La aplicación puede usarse para una demostración **local**, y las pruebas de Streamlit ejecutadas en el intérprete global terminaron sin errores. La rúbrica oficial confirma que una demostración en página web o video es obligatoria y que el producto debe presentarse en Kaggle.com o GitHub.com; no encontré evidencia de ninguno de esos enlaces. También encontré que `PetroPredict_AI_FINAL.zip` no contiene la versión actual de `app/app.py`, y que el README contiene una frase que contradice las métricas reales incluidas.

**Puntaje estimado actualizado: 11/20.** Usa los cinco criterios y máximos exactos del PDF oficial (4+3+3+4+6). Es una estimación, no una nota del docente.

**Veredicto: no preparado todavía para cumplir la rúbrica completa.** La app local puede servir de apoyo en una exposición presencial, pero no sustituye las entregas públicas de Kaggle/GitHub y web/video que exige el documento.

### Rúbrica oficial cotejada

Se revisaron visualmente las dos páginas completas del archivo localizado como `C:\Users\Kevin\Downloads\UPCH - ML - 2026-2-4-G - Proyecto Final.pdf` (el nombre no incluye el sufijo `(2)` mencionado en el mensaje; no apareció otra copia). El PDF está fechado 25/11/2026. Los cinco criterios y puntajes impresos son: Uso Efectivo de Modelo(s), 4; Dominio del problema, 3; Potencial de Impacto, 3; Viabilidad del Producto, 4; Ejecución y Comunicación, 6.

| Apartado oficial | Página | Requisitos que guían esta revisión |
|---|---:|---|
| Propósito de presentación | 1 | Desarrollar, documentar y presentar en Kaggle.com o GitHub.com un producto digital basado en Analytics/IA aplicado a Salud, Minería, Energía, Petróleo o Gas Natural. |
| 1. Uso Efectivo de Modelo(s) | 1 | Uso adecuado y potencial de modelos supervisados o no supervisados; al menos un modelo es obligatorio. Material indicado: reseña Markdown y descripción del modelo. |
| 2. Dominio del problema | 1 | Importancia y plausibilidad de IA; claridad del problema, necesidad no satisfecha, magnitud, usuario y mejora en su experiencia/recorrido. |
| 3. Potencial de Impacto | 2 | Impacto real o previsto dentro del dominio y claridad sobre cómo se calcularon las estimaciones. Material indicado: tablas, gráficos e insights de alto impacto. |
| 4. Viabilidad del Producto | 2 | Fine-tuning, análisis de desempeño, arquitectura orientada al usuario, desafíos de implementación y cómo superarlos, uso práctico más allá de benchmarks. Se destaca definir la arquitectura según las pautas vistas en clase. |
| 5. Ejecución y Comunicación | 2 | Presentación conforme a la plantilla proporcionada; demostración obligatoria en página web o video; Writeup con enlaces a fuentes; claridad, acabado, documentación técnica legible y calidad del código. Writeup mínimo 3 páginas; referencias pueden estar en `.md`. |

## 2. Estructura encontrada

| Ruta | Contenido y estado observado |
|---|---|
| `app/app.py` | Aplicación Streamlit: dashboard, exploración, eventos, métricas, predicción e información. Carga el pipeline real. |
| `data/raw/dataset/` | Directorios de eventos `0`–`9` con el corpus Parquet extraído. No se volvió a leer ni a descargar el corpus completo en esta auditoría. |
| `data/processed/sample.parquet` | Muestra de 20,000 filas y 33 columnas, con timestamp, etiquetas, metadatos de grupo/origen y señales. |
| `docs/` | Arquitectura y referencias del dataset. |
| `models/petro_predict_pipeline.joblib` | Pipeline serializado, aprox. 40.9 MB; se cargó y predijo correctamente. |
| `reports/results/audit.json` | Auditoría de 2,228 archivos y 72,558,918 filas etiquetadas, además de conteos de muestra y faltantes. |
| `reports/results/metrics.json` | Comparación de cinco modelos, informes por clase, matrices de confusión, cobertura, grupos y tiempos. |
| `scripts/` | Descarga oficial, preparación, entrenamiento, generación de documentos y empaquetado. |
| `src/pipeline.py` | Muestreo, agrupación, preprocesamiento, comparación y guardado del pipeline. |
| `tests/test_pipeline.py` | Dos pruebas `unittest`; usan Parquet sintéticos temporales para probar el flujo y metadatos. |
| Raíz | README, requisitos, informe de optimización, resumen, DOCX/PDF, PPTX y guion DOCX. |
| `PetroPredict_AI_FINAL.zip` | ZIP íntegro y sin Parquet originales, pero su `app/app.py` no coincide con la versión actual del proyecto. |

El directorio del proyecto también contiene un `.venv`, `.cache`, `.upstream-3w` y `tmp`; los directorios temporales están excluidos del ZIP. No se detectó un repositorio Git en la raíz inspeccionada.

## 3. Matriz de cumplimiento

| Criterio | Puntaje máximo | Puntaje estimado | Evidencia encontrada | Qué falta / referencia oficial |
|---|---:|---:|---|---|
| 1. Uso efectivo de modelos | 4 | **3.5** | Clasificación supervisada sobre muestra real; cinco modelos comparados; accuracy, precision/recall macro, Macro F1, Weighted F1, matrices y métricas por clase; split agrupado por pozo/instancia; pipeline cargado y predicción con probabilidades. | Una sola partición; soporte muy bajo para algunas clases; F1=0 en clases 4, 7 y 107; validación externa por pozos nuevos y evaluación repetida. PDF p. 1: uso adecuado, modelos supervisados/no supervisados y al menos un modelo; reseña MD y descripción. |
| 2. Dominio del problema | 3 | **2.0** | El writeup plantea clasificación de condiciones registradas y menciona equipos de producción, analistas, técnicos y supervisores. Distingue clasificación de pronóstico. | La necesidad y magnitud se describen de forma general: no hay entrevistas, validación de flujo de trabajo, incidencias operativas ni evidencia de mejora del recorrido del usuario. PDF p. 1: narrativa, necesidad no satisfecha, magnitud, usuario y mejora de experiencia. |
| 3. Potencial de impacto | 3 | **1.0** | Se presenta como herramienta exploratoria; se evitan ahorros o porcentajes no medidos. Propone Macro F1, cobertura, tiempos y errores como indicadores. | No hay impacto real ni estimación prevista calculada con método explícito, línea base o prueba de usuario; los indicadores propuestos son futuros, no impacto. PDF p. 2: impacto real/previsto y explicación del cálculo; tablas, gráficos e insights. |
| 4. Viabilidad del producto | 4 | **2.5** | Hay arquitectura documentada; Streamlit carga el pipeline; clasificación y probabilidades funcionan en AppTest global. Se analiza desempeño y se documentan limitaciones. | No hay evidencia de fine-tuning/optimización sistemática ni de arquitectura de solución según guía de clase; no se registran desafíos de implementación y cómo se resolvieron, ni validación práctica con usuarios. Es prototipo local. PDF p. 2: esos elementos y uso práctico más allá del benchmark. |
| 5. Ejecución y comunicación | 6 | **2.0** | Writeup PDF de 3 páginas (cumple mínimo), deck de 12 diapositivas, guion y enlaces fuente; el código está organizado. | No existe demostración web ni video comprobable, requisito explícito; no se encontró URL Kaggle/GitHub aunque el propósito lo pide (PDF p. 1). No se pudo comprobar ajuste a la plantilla de clase; ZIP desfasado y README contradictorio restan integridad de entrega. PDF p. 2: demo web/video, Writeup con enlaces y presentación según plantilla. |
| **Total estimado** | **20** | **11.0** | **4 + 3 + 3 + 4 + 6 = 20** | Estimación académica a partir de artefactos visibles, no calificación del docente. |

### Estado explícito de requisitos oficiales

| Requisito | Estado | Evidencia / brecha |
|---|---|---|
| Presentar un producto Analytics/IA aplicado al dominio y disponible en Kaggle o GitHub (propósito, p. 1) | **Parcial** | El prototipo trata señales del dominio petrolero, pero no se encontró publicación/enlace en ninguna plataforma. |
| Usar al menos un modelo adecuado; describirlo en reseña Markdown (criterio 1, p. 1) | **Cumplido en lo sustantivo** | Hay modelos supervisados reales comparados y un pipeline utilizable. La nota se reduce por generalización y clases débiles; confirmar que la reseña Markdown se incluya en la entrega final. |
| Explicar problema, necesidad no satisfecha, magnitud, usuario y mejora de experiencia (criterio 2, p. 1) | **Parcial** | Se define el problema y usuarios potenciales, pero la necesidad, magnitud y mejora no están validadas con evidencia. |
| Mostrar impacto real o estimado y explicar su cálculo (criterio 3, p. 2) | **No cumplido** | Solo se proponen indicadores futuros; no hay estimación calculada, método, baseline ni impacto medido. |
| Documentar fine-tuning, desempeño, arquitectura orientada al usuario, desafíos y uso práctico (criterio 4, p. 2) | **Parcial** | Desempeño y demo local están; no se acredita fine-tuning, arquitectura conforme a la pauta de clase, resolución de desafíos ni prueba práctica con usuarios. |
| Writeup mínimo 3 páginas y enlaces a fuentes (criterio 5, p. 2) | **Cumplido** | PDF de 3 páginas y fuentes presentes en los materiales del proyecto; referencias también pueden estar en `.md`, según la rúbrica. |
| Demo obligatoria en página web o video (criterio 5, p. 2) | **No cumplido** | No hay web desplegada ni video comprobable. Streamlit local no satisface por sí solo este punto. |
| Presentación conforme a plantilla y calidad de entrega/código (criterio 5, p. 2) | **Parcial / no verificable** | Deck y código existen, pero no hay plantilla de clase disponible para cotejar; además el ZIP está desactualizado. |

## 4. Evidencia técnica y resultados

### Datos y muestreo

- La auditoría registra **72,558,918** filas etiquetadas en **2,228** Parquet.
- La muestra tiene **20,000** filas, **2,228** instancias representadas, **489** grupos y **40** pozos reales según el nombre de archivo.
- Origen inferido en la muestra: `POZO_REAL` 10,019; `SIMULATED` 9,801; `DRAWN` 180.
- Etiquetas observadas: `0–9`, `101`, `102`, `105–109` (17 etiquetas). No están representadas todas las etiquetas transitorias posibles del dataset.
- Se incluyen metadatos de procedencia y timestamp en la muestra; el ZIP no incluye el dataset original.
- La selección conserva observaciones por instancia/clase y completa cuotas con posiciones temporales. Favorece cobertura, pero no demuestra representatividad estadística.

### Modelos y métricas guardadas

Valores de `reports/results/metrics.json`, redondeados a cuatro decimales:

| Modelo | Accuracy | Precision macro | Recall macro | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|
| DummyClassifier | 0.4435 | 0.0261 | 0.0588 | 0.0361 | 0.2725 |
| Logistic Regression | 0.4007 | 0.4259 | 0.6014 | 0.4304 | 0.4498 |
| Decision Tree | 0.3935 | 0.4804 | 0.6651 | 0.5059 | 0.4014 |
| Random Forest | 0.5731 | 0.6200 | 0.6146 | **0.6029** | 0.5795 |
| HistGradientBoosting | **0.7278** | 0.6668 | 0.5565 | 0.5804 | **0.6794** |

Random Forest es la selección coherente **si el criterio primario predefinido es Macro F1**. No es el mejor en accuracy ni en Weighted F1. El informe y la exposición deben explicar esta diferencia y no presentarlo como el mejor modelo en todas las métricas.

La partición contiene **16,142** filas de entrenamiento y **3,858** de prueba; se observaron las 17 etiquetas a ambos lados y **cero grupos compartidos**. Sin embargo, el informe por clase de Random Forest muestra límites importantes: clase 4, soporte 279 y F1=0; clase 7, soporte 2 y F1=0; clase 107, soporte 20 y F1=0. F1=1.0 en clases con soporte 5 no demuestra robustez. El único holdout no permite estimar variabilidad del resultado.

### Pruebas ejecutadas en esta auditoría

| Comprobación | Resultado |
|---|---|
| Parseo sintáctico de los 9 archivos Python del proyecto (`ast.parse`) | **OK** |
| `python -m unittest discover -s tests -v` | **2 pruebas aprobadas**. Los Parquet creados dentro de las pruebas son sintéticos y temporales; no prueban calidad de generalización con datos reales. |
| Carga del modelo y predicción sobre una fila de `sample.parquet` | **OK** en intérprete global y en `.venv`; RandomForestClassifier devolvió una clase y `predict_proba` forma `(1, 17)`. |
| Streamlit AppTest global (versión 1.58): Dashboard, Exploración, Machine Learning, Predicción e Información | **OK**, sin excepciones; envío del formulario produjo clasificación. |
| Streamlit AppTest global de la vista de muestra | **OK** para filtros, reset, selección de observación, valores ausentes, exportación CSV y procedencia; las pruebas no modificaron el Parquet. |
| AppTest de `.venv` (Streamlit 1.68) | **No concluido**: quedó ejecutándose más de 90 s y se interrumpió. No se declara aprobado. |
| Arranque HTTP del Streamlit en este sandbox | **No comprobado**: el acceso al socket local fue rechazado por los permisos del entorno, no por un error de la aplicación. |
| PDF | `pdfinfo` identifica **3 páginas A4**, requisito mínimo de extensión cumplido. |
| PPTX y DOCX | Se abrieron con sus bibliotecas Python; PPTX contiene 12 diapositivas y el DOCX incluye tablas de comparación y clase. |
| ZIP | `ZipFile.testzip()` devolvió `None`; no hay Parquet de `data/raw/`. El miembro `PetroPredict_AI/app/app.py` **difiere** del archivo actual (`9,878` bytes en ZIP contra `18,986` bytes localmente). |

La diferencia de Streamlit entre el intérprete global (`1.58.0`) y el entorno del proyecto (`1.68.0`) requiere una prueba final en la máquina de exposición. La carga directa del modelo sí se comprobó con `.venv`.

## 5. Errores, inconsistencias y riesgos

1. **ZIP desactualizado.** El ZIP es íntegro, pero incorpora una versión anterior de la aplicación; por lo tanto no contiene las mejoras actuales de Exploración (filtros, selección de observaciones, diccionario y CSV). Si el profesor ejecuta el ZIP, verá una app distinta a la carpeta de trabajo.
2. **README inconsistente.** En `README.md`, la frase “No hay cifras precargadas” contradice el `metrics.json` real incluido y el texto anterior que comunica resultados de Random Forest e HistGradientBoosting. Debe reemplazarse por una explicación de que las métricas corresponden a una ejecución real guardada.
4. **Rendimiento de clases minoritarias.** F1 igual a cero en clases 4, 7 y 107 debe comunicarse y tratarse como limitación, no ocultarse con accuracy. La clase 7 tiene solo dos ejemplos de prueba.
5. **Validación limitada.** Se reporta un único holdout agrupado. La búsqueda de hasta 80 particiones para maximizar cobertura de etiquetas usa las etiquetas al escoger el split; está documentada, pero no reemplaza validación cruzada agrupada repetida ni un holdout de pozos independientes predefinido.
6. **Selección de predictores previa al split.** `train()` decide qué características conservar según presencia y número de valores únicos calculados sobre toda la muestra antes de hacer el split. En esta ejecución están presentes las siete variables, pero el patrón debería trasladarse al conjunto de entrenamiento/pipeline para evitar usar información del test en ejecuciones futuras.
7. **Nombres de clase en tablas del writeup.** En `scripts/generate_deliverables.py`, `label_names` viene de JSON con claves de texto, pero `nice_class()` busca con `int(code)`. La búsqueda no encuentra los nombres y las tablas por clase pueden mostrar códigos numéricos en vez de las etiquetas descriptivas.
8. **Probabilidades sin calibración documentada.** La app muestra `predict_proba` de Random Forest; no se encontró calibración ni validación de la calidad de esas probabilidades. Conviene llamarlas probabilidades del modelo y evitar interpretarlas como confianza calibrada.
9. **Portabilidad del modelo.** `requirements.txt` deja `scikit-learn>=1.5` sin fijar versión. El modelo actual carga con scikit-learn 1.9.1, pero la serialización de sklearn no garantiza compatibilidad entre versiones. Una instalación diferente podría no cargar el artefacto.
10. **Impacto no probado.** No hay integración con sistemas de operación, evaluación en flujo de trabajo, prueba de campo ni beneficios económicos medidos. Esto limita las afirmaciones de impacto real y viabilidad operacional, conforme al criterio 3 (p. 2).
11. **Revisión visual DOCX pendiente.** La generación y lectura estructural del DOCX funcionaron, pero el render a imágenes no se pudo ejecutar en el entorno anterior porque faltó `soffice.exe` (LibreOffice). El PDF está disponible y tiene tres páginas.

## 6. Plan de mejora priorizado

### Críticas

| Archivo/entregable | Problema | Solución propuesta | Beneficio |
|---|---|---|---|
| Publicación + demo + plantilla | No se encontró URL Kaggle/GitHub ni demo web/video; el uso de plantilla de clase no es verificable. | Preparar repositorio de entrega, demo en video o web y cotejar el deck con la plantilla del curso antes de presentar. | Atiende el propósito (p. 1) y el criterio de Ejecución y Comunicación (p. 2). |
| `PetroPredict_AI_FINAL.zip` | No refleja la app vigente. | Regenerar el ZIP desde el proyecto actual y verificar que el hash del miembro `app/app.py` coincida, `testzip()` sea `None` y no incluya `data/raw/*.parquet`. | Entrega una demostración reproducible igual a la app auditada. |
| `README.md` | La frase sobre ausencia de métricas precargadas está obsoleta. | Aclarar que `reports/results/metrics.json` contiene métricas de la ejecución real y describir cómo regenerarlas. | Evita contradicción ante el profesor. |
| URL/video de demostración | No existe evidencia accesible desde la entrega. | Grabar una demo verificable o desplegar la app y agregar el enlace a los materiales de entrega. | Cubre el requisito obligatorio de demo del criterio 5, p. 2. |
| `src/pipeline.py`, `tests/` | Un único holdout y clases con F1=0. | Añadir validación cruzada agrupada repetida y reportar media/desviación por clase; conservar el holdout actual como referencia y añadir nuevos pozos de prueba cuando sea posible. | Estima mejor la variabilidad y descubre límites de generalización. |

### Importantes

| Archivo | Problema | Solución propuesta | Beneficio |
|---|---|---|---|
| `src/pipeline.py` | Filtro de características calcula cardinalidad sobre muestra completa. | Ajustar selección de características solo con train dentro del pipeline o fijar explícitamente las siete variables. | Reduce riesgo de fuga metodológica en nuevos conjuntos. |
| `scripts/generate_deliverables.py` | `nice_class()` consulta claves JSON con tipo equivocado. | Convertir claves del mapa a `int` al cargar o buscar `str(code)`, con prueba del nombre esperado. | Vuelve comprensibles las tablas por evento. |
| `requirements.txt` y README | Versión de sklearn no está fijada aunque se distribuye un joblib. | Documentar y fijar versiones probadas de Python/sklearn; separar instalación de entrenamiento de entorno de inferencia si hace falta. | Reduce fallos de carga en otra computadora. |
| `Writeup`, deck y app | La narrativa del problema es general. | Añadir un escenario de usuario concreto y explicar decisión que apoya la clasificación, sin afirmar que sustituye el juicio técnico. | Mejora dominio del problema y exposición. |
| `Writeup`/guion | Se proponen indicadores de impacto, pero falta procedimiento. | Definir cómo medir cobertura, tiempo de revisión, falsos positivos/negativos y utilidad con usuarios; no inventar un resultado hasta medirlo. | Hace evaluable el impacto futuro. |
| `.venv`/app local | AppTest no terminó con Streamlit 1.68 en esta auditoría. | Reprobar en la máquina objetivo con la misma versión y abrir cada página en navegador antes de exponer. | Evita una sorpresa por diferencias de entorno. |

### Opcionales

- Añadir una diapositiva final breve de fuentes y limitaciones, con enlace al dataset oficial.
- Mostrar la clase descriptiva junto al código en las tablas por clase.
- Preparar una observación de demostración con origen, grupo y disponibilidad visible; no ocultar los valores ausentes.
- Ensayar una respuesta clara a “¿por qué Random Forest si HistGradientBoosting tiene mayor accuracy?”: la decisión prioriza Macro F1 por desbalance.

## 7. Lista previa a la presentación

1. Crear una entrega pública en Kaggle.com o GitHub.com y enlazarla: requisito de propósito, PDF p. 1.
2. Preparar y enlazar una demostración en web o video: requisito obligatorio de Ejecución y Comunicación, PDF p. 2.
3. Regenerar el ZIP actual y comprobar que contenga la app vigente sin el corpus original.
4. Revisar la presentación contra la plantilla del curso; no se halló la plantilla en los artefactos auditados.
5. Corregir la frase contradictoria del README y el nombre descriptivo de las clases en el writeup.
6. Reforzar dominio e impacto con usuario/problema validados y un protocolo cuantitativo de estimación; no reportar impacto como medido hasta medirlo.
7. Verificar la aplicación con el `.venv` de exposición. Presentar con transparencia el desempeño bajo/cero por clase y las limitaciones del holdout; no llamar confianza calibrada a las probabilidades.

## 8. Fuentes comprobadas

- [Repositorio oficial Petrobras/3W](https://github.com/petrobras/3W)
- [Estructura oficial del dataset 3W](https://github.com/petrobras/3W/blob/main/3W_DATASET_STRUCTURE.md)
- [Configuración oficial `dataset.ini` (variables, unidades y etiquetas)](https://github.com/petrobras/3W/blob/main/dataset/dataset.ini)
- [Registro 3W Dataset 2.0.0 en Figshare](https://doi.org/10.6084/m9.figshare.29205836.v1)
- Rúbrica oficial del curso: `C:\Users\Kevin\Downloads\UPCH - ML - 2026-2-4-G - Proyecto Final.pdf` (p. 1: propósito y criterios 1–2; p. 2: criterios 3–5). Se cotejaron visualmente ambas páginas completas. El archivo disponible no tiene el sufijo `(2)` del nombre mencionado.

La interfaz de la app y los documentos declaran esta fuente. El ZIP excluye el dataset completo y conserva la muestra optimizada.
