# Panel de ventas de la tienda

Autor: Hugo López Rodríguez

## Descripción del proyecto (Project Description)

He realizado una página web con Streamlit para que el jefe de una tienda, sin conocimientos técnicos, vea de forma clara los datos más importantes de su negocio. Los datos salen de una base de datos SQLite (test.db) mediante consultas SQL, y debajo de cada gráfica se puede ver la consulta usada.

| Sección | Qué muestra |
| --- | --- |
| Unidades vendidas por producto | Métricas generales, el top 15 de productos más vendidos y una tabla filtrable que se puede descargar en CSV. |
| Calidad de los datos: pedidos con y sin fecha | Cuántos pedidos tienen fecha y cuántos no. |
| Unidades vendidas por producto en los últimos 30 días con datos | Unidades vendidas cada día de los 30 días anteriores a la última venta, con un color por producto. |
| Ventas por categoría (todo el histórico) | Gráfica de tarta con las unidades de cada categoría, incluidos los pedidos sin fecha. |

## Cómo instalar (How to install)

Requisitos: tener instalado uv, Podman o Docker (y git si quieres clonar el repositorio; si no, puedes descargar el ZIP).

Para obtener el código, clona el repositorio:

```bash
git clone https://github.com/hugojedi739/HLR_practica1trimestre.git
cd HLR_practica1trimestre
```

O descarga el ZIP desde GitHub (Code > Download ZIP), descomprímelo y entra en la carpeta HLR_practica1trimestre-main.

## Cómo ejecutar (How to execute)

**Opción A: con uv**

```bash
uv run streamlit run main.py
```

La primera vez, uv descarga Python y las librerías, así que tarda un poco más.

**Opción B: con Podman**

```bash
podman build -t tienda-dashboard .
podman run --rm -p 8501:8501 tienda-dashboard
```

La primera vez, podman build descarga la imagen base, así que tarda unos minutos.

**Opción C: con Docker**

```bash
docker build -t tienda-dashboard .
docker run --rm -p 8501:8501 tienda-dashboard
```

Igual que con Podman, la primera vez docker build descarga la imagen base y tarda unos minutos. Docker tiene que estar arrancado (en Windows, abre Docker Desktop antes).

En todos los casos, abre http://localhost:8501 en el navegador.

> **Nota:** si `localhost` no abre (pasa en WSL), usa http://127.0.0.1:8501.

Para parar la aplicación, pulsa `Ctrl+C` en la terminal.

## Estructura del repositorio

- `main.py`: la aplicación de Streamlit con las consultas SQL y las gráficas.
- `test.db`: la base de datos SQLite con las ventas y los productos.
- `Dockerfile`: las instrucciones para construir la imagen del contenedor.
- `pyproject.toml`: los datos del proyecto y sus dependencias.
- `uv.lock`: las versiones exactas de las dependencias.
