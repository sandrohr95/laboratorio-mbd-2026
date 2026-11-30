# Solución: imagen del cargador del catálogo musical
FROM python:3.13-slim

WORKDIR /app

# Primero las dependencias: esta capa se reutiliza mientras requirements.txt no cambie
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código. Los datos NO se copian: se montan desde compose.yaml
COPY cargar_canciones.py .

CMD ["python", "cargar_canciones.py"]
