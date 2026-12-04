# Incorporar dataset

Método oficial recomendado: desde la raíz del proyecto ejecuta `python scripts/download_official_dataset.py`. El script consulta el registro oficial de Figshare, descarga el ZIP de 3W 2.0.0, verifica el tamaño y MD5 publicados, y extrae solamente `dataset/` aquí. El archivo temporal se borra al completar la extracción.

Alternativamente, coloca aquí el directorio `dataset/` del repositorio oficial de Petrobras (subdirectorios 0–9 con Parquet). No renombres ni mezcles archivos; conserva nombres para identificar su fuente. Los datos se publican bajo CC BY 4.0. El dataset original no se incluye en el ZIP final del proyecto.
