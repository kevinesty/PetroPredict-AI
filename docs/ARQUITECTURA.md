# Arquitectura PetroPredict AI

```mermaid
flowchart TD
 A[Dataset oficial 3W · Parquet] --> B[Auditoría por archivo / instancia]
 B --> C[Muestreo temporal · máximo 20,000 filas]
 C --> D[Columnas numéricas y etiquetas]
 D --> E[Separación por pozo o instancia]
 E --> F[Imputación ajustada en train]
 F --> G[Dummy · Logistic · Tree · Random Forest · HistGradientBoosting]
 G --> H[Métricas, matrices y cobertura]
 H --> I[Pipeline joblib]
 I --> J[Aplicación Streamlit]
 J --> K[Clasificación de observación ingresada]
```

`src/pipeline.py` realiza auditoría, selección y entrenamiento. `scripts/` expone comandos reproducibles. `app/app.py` presenta la muestra y los resultados y habilita la predicción únicamente cuando existe el modelo guardado. Las fuentes del dataset se conservan como metadatos para análisis, no como variables de entrada.
