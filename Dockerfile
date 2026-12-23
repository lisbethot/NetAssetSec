FROM python:3.14-slim

ARG APP_VERSION=desarrollo
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Parches del sistema y un usuario sin privilegios (no corre como root)
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10001 --create-home app

WORKDIR /app

COPY requirements.txt .
# pip solo hace falta para instalar; se quita de la imagen final
RUN pip install --no-cache-dir --only-binary :all: --require-hashes -r requirements.txt \
    && pip uninstall -y setuptools pip
COPY app/ app/
COPY run.py seed.py datos_ejemplo.json ./

# La base SQLite se guarda en instance/, que debe poder escribir el usuario app
RUN mkdir -p /app/instance && chown -R app:app /app/instance

USER app

EXPOSE 8000

# Un solo proceso: el límite de intentos vive en la memoria de cada proceso
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:create_app()"]