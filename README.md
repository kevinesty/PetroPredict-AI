# PetroPredict AI

Prototipo académico para explorar y clasificar **observaciones operacionales registradas** de pozos petroleros con señales del dataset 3W Petrobras 2.0.0. La salida es una clasificación de una observación; **no predice fallas futuras, no es un diagnóstico y no reemplaza la revisión de especialistas**.

## Problema y alcance

El proyecto estudia si señales de presión, temperatura y caudal permiten distinguir las etiquetas operacionales que acompañan a observaciones del dataset 3W. La aplicación facilita la exploración de registros, muestra el desempeño de modelos supervisados y clasifica los valores que ingresa el usuario. Es un prototipo demostrativo, no una herramienta validada para operación de campo. No se midieron beneficios económicos ni impacto operacional.

## Dataset y fuente

Se utilizó una muestra de **20,000 observaciones** del dataset público **3W Petrobras 2.0.0**. La ejecución de referencia auditó **72,558,918 filas etiquetadas en 2,228 archivos Parquet** y conservó 17 etiquetas, 489 grupos y 40 pozos reales identificados por nombre de archivo. Los orígenes observados en la muestra son POZO_REAL (10,019), SIMULATED (9,801) y DRAWN (180). Estos conteos describen la ejecución guardada, no garantizan representatividad estadística.

Fuentes oficiales y publicación:

- [Repositorio oficial Petrobras/3W](https://github.com/petrobras/3W)
- [Estructura del dataset](https://github.com/petrobras/3W/blob/main/3W_DATASET_STRUCTURE.md)
- [Diccionario oficial `dataset.ini`](https://github.com/petrobras/3W/blob/main/dataset/dataset.ini)
- [Publicación 3W Dataset 2.0.0 en Figshare](https://doi.org/10.6084/m9.figshare.29205836.v1), licencia CC BY 4.0

El proyecto contiene la muestra reducida, no el corpus original completo. El directorio `data/raw/` local puede contener los Parquet completos para reproducir la preparación; el empaquetador excluye los archivos de datos originales.

## Arquitectura y tecnologías

Flujo: Parquet 3W → auditoría por archivo/instancia → muestreo temporal con tope de 20,000 filas → separación por grupo → preprocesamiento ajustado durante el entrenamiento → comparación y evaluación → pipeline serializado con joblib → aplicación Streamlit.

Tecnologías principales: Python, pandas, PyArrow, scikit-learn, joblib, Streamlit y Plotly. La interfaz tiene Dashboard, Exploración, Eventos, Machine Learning, Predicción e Información. El modelo guardado es un pipeline de Random Forest. Las siete señales de entrada son P-ANULAR, P-PDG, P-TPT, P-MON-CKP, QGL, T-TPT y T-PDG. Los metadatos de identidad, origen y tiempo no se usan como predictores.

## Instalación y ejecución en Windows

Desde PowerShell, en la carpeta del proyecto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app/app.py
```

Abre la dirección local que muestra Streamlit (normalmente `http://localhost:8501`). En **Machine Learning** puedes revisar las métricas guardadas; en **Predicción** ingresa las señales y pulsa **Clasificar observación**. Para reproducir la demostración, registra la pantalla mostrando primero las métricas y luego una clasificación con los valores ingresados y el resultado.

### Despliegue en Streamlit Community Cloud

El punto de entrada es `app/app.py`. Para desplegar, publica este proyecto en un repositorio GitHub y crea una app en [Streamlit Community Cloud](https://share.streamlit.io/) con estos valores:

- **Repositorio:** `PetroPredict-AI`
- **Rama:** `main`
- **Archivo principal:** `app/app.py`
- **Versión de Python:** `3.12` (selecciónala en Advanced settings)
- **Dependencias:** `requirements.txt` en la raíz

La configuración visual está en `.streamlit/config.toml`, también en la raíz del repositorio. La app no necesita secretos ni credenciales: el modelo, la muestra reducida y los resultados deben estar incluidos en GitHub. No subas `data/raw/`, `.streamlit/secrets.toml` ni archivos de credenciales. El archivo serializado de scikit-learn requiere la versión fijada en `requirements.txt`; mantenla alineada con el entorno con el que se creó el modelo. La aplicación solo será pública después de publicar el repositorio y completar el despliegue en Community Cloud.

### Reconstruir la muestra y entrenar

Para descargar desde la distribución oficial verificada por el script:

```powershell
python scripts/download_official_dataset.py
```

El método consulta Figshare y verifica el archivo publicado. Alternativamente, coloca el directorio oficial `dataset/` con sus subdirectorios de eventos y archivos Parquet dentro de `data/raw/`. Luego ejecuta:

```powershell
python scripts/prepare_data.py --data data/raw --max-rows 20000
python scripts/train.py
python scripts/generate_deliverables.py
```

La preparación y el entrenamiento **reemplazan** sus artefactos generados (muestra, auditoría, métricas y modelo); no ejecutes estos comandos si solo quieres usar la demostración ya preparada. Las métricas descritas abajo corresponden a los archivos experimentales actualmente incluidos.

## Modelos evaluados y resultados reales

Los resultados de `reports/results/metrics.json` proceden de una partición agrupada guardada con 16,142 registros de entrenamiento y 3,858 de prueba; no hubo grupos compartidos y las 17 etiquetas observadas estuvieron presentes en test. Se compararon DummyClassifier, Logistic Regression, Decision Tree, Random Forest e HistGradientBoosting. Valores redondeados a cuatro decimales:

| Modelo | Accuracy | Precision macro | Recall macro | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|
| DummyClassifier | 0.4435 | 0.0261 | 0.0588 | 0.0361 | 0.2725 |
| Logistic Regression | 0.4007 | 0.4259 | 0.6014 | 0.4304 | 0.4498 |
| Decision Tree | 0.3935 | 0.4804 | 0.6651 | 0.5059 | 0.4014 |
| Random Forest | 0.5731 | 0.6200 | 0.6146 | **0.6029** | 0.5795 |
| HistGradientBoosting | **0.7278** | 0.6668 | 0.5565 | 0.5804 | **0.6794** |

Random Forest es el modelo elegido por **Macro F1**, que asigna el mismo peso a cada clase. HistGradientBoosting obtuvo mayor accuracy y Weighted F1, pero menor Macro F1. Ningún modelo es el mejor en todas las métricas. La matriz de confusión y métricas por clase están en `reports/results/metrics.json` y se muestran en la aplicación.

## Estructura del proyecto

```text
app/app.py                         Aplicación Streamlit
data/raw/                          Dataset fuente local (excluido del ZIP)
data/processed/sample.parquet      Muestra reducida de referencia
src/pipeline.py                    Auditoría, muestreo, split y entrenamiento
scripts/                           Descarga, preparación, entrenamiento y empaquetado
models/petro_predict_pipeline.joblib Pipeline de clasificación serializado
reports/results/audit.json        Auditoría del dataset y la muestra
reports/results/metrics.json      Comparación, métricas y matrices
docs/                              Arquitectura y referencias
tests/                             Pruebas unitarias del pipeline
Writeup_PetroPredict_AI.*          Writeup académico
Presentacion_PetroPredict_AI.pptx  Presentación
Guion_Exposicion_PetroPredict_AI.docx Guion de exposición
```

## Dependencias

Las dependencias de ejecución y generación de entregables están declaradas en `requirements.txt`. Las versiones instaladas y usadas en la auditoría local fueron Python 3.12.4, scikit-learn 1.9.1, Streamlit 1.68.0, pandas 3.1.2, PyArrow 26.0.1, Plotly 7.2.0 y joblib 1.6.0. La serialización joblib de scikit-learn puede depender de la versión; para usar el pipeline distribuido, conserva un entorno compatible.

Para correr las pruebas unitarias:

```powershell
python -m unittest discover -s tests -v
```

Estas pruebas crean Parquet **sintéticos temporales** para probar funciones del pipeline; no son evidencia de rendimiento del modelo. La verificación del modelo y la app con la muestra real se documenta en `INFORME_VERIFICACION_FASE_1.md`.

## Limitaciones conocidas

- Es una sola partición agrupada sobre una muestra temporal, no validación cruzada ni validación de campo.
- Hay clases escasas y algunas con F1 bajo o igual a cero; revisar los resultados por clase antes de interpretar una predicción.
- La muestra conserva diversidad de clases, grupos y fuentes, pero no es estadísticamente representativa del dataset completo.
- Las fuentes real, simulada y dibujada pueden tener distribuciones distintas.
- Las probabilidades de Random Forest no están documentadas como calibradas.
- La app es local; no se ha publicado ni validado con usuarios o en flujo operacional.
- No se estimaron ahorros ni se midió impacto económico u operacional.
- No se deben interpretar etiquetas como predicción de un evento futuro.
