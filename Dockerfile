# Imagen base: Debian slim con Python 3.12 y uv ya instalados
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Carpeta de trabajo dentro del contenedor (se crea si no existe)
WORKDIR /app

# Copia todo el proyecto (main.py, test.db, pyproject.toml, uv.lock...)
COPY . .

# Instala las dependencias exactas de uv.lock y el propio proyecto
RUN uv sync --frozen

# Documenta que la app escucha en el puerto 8501 (el de Streamlit)
EXPOSE 8501

# Arranca Streamlit escuchando en todas las interfaces y sin abrir navegador
CMD ["uv", "run", "--frozen", "streamlit", "run", "main.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
