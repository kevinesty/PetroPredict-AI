# Guion de demostración de PetroPredict AI — 5 minutos

**Duración objetivo:** 5:00.  
**Preparación:** iniciar `streamlit run app/app.py`, abrir el navegador y dejar cargadas la muestra, las métricas y el modelo. Mostrar que la aplicación es un prototipo académico.

## 0:00–0:40 | Problema y objetivo

“PetroPredict AI explora cómo señales operacionales registradas en pozos pueden asociarse con clases históricas del dataset 3W de Petrobras. El objetivo es clasificar una observación disponible; no estamos pronosticando una falla futura ni proponiendo un diagnóstico autónomo.”

En **Dashboard**, señalar que la aplicación trabaja con una muestra real de 20,000 observaciones y siete señales candidatas.

## 0:40–1:35 | Exploración y procedencia

En **Exploración**, mostrar distribución de clases y orígenes. Indicar que la muestra combina `POZO_REAL`, `SIMULATED` y `DRAWN`; cada fila conserva sus metadatos de procedencia. La reducción se hizo desde 72,558,918 filas etiquetadas distribuidas en 2,228 Parquet, según la auditoría guardada.

Mostrar la tabla de auditoría y aclarar que “Presente/Ausente” y “Constante/No constante” son indicadores, mientras que los porcentajes faltantes describen la muestra.

## 1:35–2:20 | Señales y datos faltantes

En **Vista de la muestra**, elegir una señal disponible y filtrar por clase y origen. Comentar que las filas priorizan observaciones con señales presentes, pero nunca se completan ni fabrican valores ausentes. Si hay tiempo, abrir el diccionario y distinguir señales de presión, temperatura, caudal y estados.

## 2:20–3:20 | Comparación de modelos

En **Machine Learning**, mostrar la tabla y la matriz de confusión. Se compararon DummyClassifier, Logistic Regression, Decision Tree, Random Forest e HistGradientBoosting en una partición agrupada por pozo o instancia.

“Random Forest fue seleccionado por Macro F1: 0.6029. Su accuracy es 0.5731 y Weighted F1 0.5795. HistGradientBoosting alcanzó mayor accuracy, 0.7278, pero menor Macro F1, 0.5804. Priorizamos Macro F1 para dar el mismo peso a las clases, aunque la cobertura desigual limita la conclusión.”

Señalar clases con F1 cero (etiquetas 4, 7 y 107) y sus soportes en test: 279, 2 y 20. La clase 7 tiene solo dos observaciones de prueba, por lo que esa estimación es especialmente inestable.

## 3:20–4:20 | Predicción de una observación

En **Predicción**, introducir los siete valores en las unidades indicadas; los valores del ejemplo se usan solo para demostrar el flujo. Pulsar exclusivamente **Clasificar observación**.

La aplicación carga el pipeline Random Forest serializado y muestra la clase estimada, probabilidades disponibles y los valores introducidos. Se puede usar el resultado de comprobación ya observado: “Normal Operation (etiqueta 0)”. No presentar esa salida individual como evidencia de exactitud.

## 4:20–5:00 | Interpretación y limitaciones

“El resultado es una clasificación puntual que requiere interpretación técnica. La evaluación corresponde a una partición agrupada y una muestra temporal limitada, con desbalance y diferencias entre orígenes. No se midieron ahorros ni impacto operacional. Antes de cualquier uso de campo serían necesarias validación experta y pruebas adicionales en grupos independientes.”

Cerrar indicando que datos, métricas, modelo y método quedan guardados para reproducibilidad y que la aplicación es demostrativa.

## Si hay preguntas

- **¿Por qué Random Forest?** Obtuvo el mayor Macro F1 entre los modelos evaluados; HistGradientBoosting obtuvo mejor accuracy.
- **¿Cómo se redujo el leakage?** Separación agrupada, sin compartir grupos entre entrenamiento y prueba; las etiquetas e identificadores no son predictores.
- **¿Qué significa una probabilidad?** Salida del clasificador para las clases aprendidas; no es certeza clínica/operacional ni probabilidad de falla futura.
- **¿Qué falta?** Evidencia de una demostración grabada, revisión experta y una evaluación más amplia de clases raras y nuevos pozos.
