import sqlite3
from contextlib import closing
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).parent / "test.db"

# Configuración de la página
st.set_page_config(
    page_title="Panel de ventas – Hugo López Rodríguez",
    page_icon="🛒",
    layout="wide",
)

st.title("Panel de ventas de la tienda – Hugo López Rodríguez")
st.write(
    "Esta página tiene cuatro secciones: unidades vendidas por producto, calidad de "
    "los datos (pedidos con y sin fecha), ventas del último mes con datos y ventas "
    "por categoría."
)

# --- ESTILO COMÚN DE LAS GRÁFICAS ---
# Misma paleta en todas las gráficas: "tableau20" tiene 20 colores distintos.
ESQUEMA_COLORES = "tableau20"
# Color para las gráficas de una sola serie (es el primer color de tableau20).
COLOR_PRINCIPAL = "#4C78A8"


# --- BASE DE DATOS (SQLite) ---
# SQLite no necesita un servidor: es un motor embebido que lee test.db directamente
# al abrir la conexión.
def ejecutar_query(sql: str, params: tuple = ()) -> pd.DataFrame:
    """Ejecuta una consulta parametrizada sobre test.db y devuelve un DataFrame."""
    with closing(sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)) as conexion:
        return pd.read_sql_query(sql, conexion, params=params)


QUERY_VENTAS = """
SELECT SUM(su.quantity) AS 'Total vendidas',
       CASE WHEN p.product_name IS NULL THEN su.product_id ELSE p.product_name END AS 'Producto'
FROM sales_uuid su
LEFT JOIN products_uuid p ON p.product_id = su.product_id
GROUP BY su.product_id;
"""

QUERY_FECHAS = """
SELECT
    CASE WHEN transaction_date IS NULL THEN 'Sin fecha' ELSE 'Con fecha' END AS estado,
    COUNT(*) AS pedidos
FROM sales_uuid
GROUP BY estado
ORDER BY pedidos DESC;
"""

QUERY_ULTIMO_MES = """
SELECT
    substr(su.transaction_date, 1, 10) AS dia,
    CASE WHEN p.product_name IS NULL THEN su.product_id ELSE p.product_name END AS producto,
    SUM(su.quantity) AS unidades
FROM sales_uuid su
LEFT JOIN products_uuid p ON p.product_id = su.product_id
WHERE su.transaction_date IS NOT NULL
  AND substr(su.transaction_date, 1, 7) =
      (SELECT substr(MAX(transaction_date), 1, 7) FROM sales_uuid)
GROUP BY dia, producto
ORDER BY dia, unidades DESC;
"""

QUERY_CATEGORIAS = """
SELECT
    CASE WHEN p.category IS NULL THEN 'Sin categoría' ELSE p.category END AS categoria,
    SUM(su.quantity) AS unidades
FROM sales_uuid su
LEFT JOIN products_uuid p ON p.product_id = su.product_id
GROUP BY categoria
ORDER BY unidades DESC;
"""


@st.cache_data(ttl=60, show_spinner="Consultando test.db...")
def cargar_ventas() -> pd.DataFrame:
    return ejecutar_query(QUERY_VENTAS)


# =====================================================================
# SECCIÓN: UNIDADES VENDIDAS POR PRODUCTO (consulta SQL sobre test.db)
# =====================================================================
st.header("Unidades vendidas por producto")

if not DB_PATH.exists():
    st.error(f"No se encuentra la base de datos en `{DB_PATH}`.")
else:
    try:
        ventas = cargar_ventas()
    except sqlite3.Error as e:
        st.error(f"Error al consultar la base de datos: {e}")
        ventas = None

    if ventas is not None:
        if ventas.empty:
            st.info("La consulta no devolvió resultados.")
        else:
            min_u = st.slider(
                "Mostrar productos con al menos X unidades vendidas",
                0, int(ventas["Total vendidas"].max()), 0,
            )
            filtrado = ventas[ventas["Total vendidas"] >= min_u].sort_values(
                "Total vendidas", ascending=False
            )

            m1, m2, m3 = st.columns(3)
            m1.metric("Productos distintos", f"{len(filtrado)}")
            m2.metric("Unidades vendidas", f"{int(filtrado['Total vendidas'].sum())}")
            if not filtrado.empty:
                mas_vendido = filtrado.iloc[0]
                m3.metric(
                    "Producto más vendido",
                    f"{mas_vendido['Producto']}",
                    f"{int(mas_vendido['Total vendidas'])} uds",
                    delta_color="off",
                )

            st.subheader("Top 15 productos por unidades vendidas")
            top = filtrado.head(15)
            st.altair_chart(
                alt.Chart(top).mark_bar(color=COLOR_PRINCIPAL).encode(
                    x=alt.X(
                        "Total vendidas:Q",
                        title="Unidades",
                        axis=alt.Axis(labelAngle=0),
                    ),
                    y=alt.Y("Producto:N", sort="-x", title="Producto"),
                    tooltip=["Producto", "Total vendidas"],
                ),
                use_container_width=True,
            )

            # Producto primero: es lo que el lector busca antes que la cifra.
            tabla = filtrado[["Producto", "Total vendidas"]]
            st.dataframe(tabla, use_container_width=True, hide_index=True)
            st.download_button(
                "⬇️ Descargar resultados (CSV)",
                tabla.to_csv(index=False).encode("utf-8"),
                file_name="ventas_por_producto.csv",
                mime="text/csv",
            )

        with st.expander("Ver consulta SQL ejecutada"):
            st.code(QUERY_VENTAS.strip(), language="sql")

# =====================================================================
# SECCIÓN: CALIDAD DE LOS DATOS (pedidos con y sin fecha)
# =====================================================================
st.header("Calidad de los datos: pedidos con y sin fecha")

if DB_PATH.exists():
    try:
        fechas = ejecutar_query(QUERY_FECHAS)
    except sqlite3.Error as e:
        st.error(f"Error al consultar la base de datos: {e}")
        fechas = None

    if fechas is not None:
        base = alt.Chart(fechas).encode(
            x=alt.X(
                "estado:N",
                sort="-y",
                title="Estado de la fecha",
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y("pedidos:Q", title="Número de pedidos"),
        )
        barras = base.mark_bar().encode(
            color=alt.Color(
                "estado:N",
                scale=alt.Scale(scheme=ESQUEMA_COLORES),
                legend=None,
            ),
            tooltip=["estado", "pedidos"],
        )
        numeros = base.mark_text(dy=-8).encode(text="pedidos:Q")
        st.altair_chart(barras + numeros, use_container_width=True)

        with st.expander("Ver consulta SQL ejecutada"):
            st.code(QUERY_FECHAS, language="sql")

# =====================================================================
# SECCIÓN: UNIDADES VENDIDAS POR PRODUCTO EN EL ÚLTIMO MES CON DATOS
# =====================================================================
st.header("Unidades vendidas por producto en el último mes con datos")

if DB_PATH.exists():
    try:
        ultimo_mes = ejecutar_query(QUERY_ULTIMO_MES)
    except sqlite3.Error as e:
        st.error(f"Error al consultar la base de datos: {e}")
        ultimo_mes = None

    if ultimo_mes is not None:
        if ultimo_mes.empty:
            st.info("No hay ventas con fecha en la base de datos.")
        else:
            st.altair_chart(
                alt.Chart(ultimo_mes).mark_bar(size=60).encode(
                    x=alt.X(
                        "dia:O",
                        sort="ascending",
                        title="Día",
                        axis=alt.Axis(labelAngle=0),
                    ),
                    y=alt.Y(
                        "unidades:Q",
                        title="Unidades vendidas",
                        axis=alt.Axis(format="d", tickMinStep=1),
                    ),
                    color=alt.Color(
                        "producto:N",
                        scale=alt.Scale(scheme=ESQUEMA_COLORES),
                        legend=alt.Legend(title="Producto"),
                    ),
                    tooltip=[
                        alt.Tooltip("dia:O", title="Día"),
                        alt.Tooltip("producto:N", title="Producto"),
                        alt.Tooltip("unidades:Q", title="Unidades"),
                    ],
                ),
                use_container_width=True,
            )

            mes = ultimo_mes["dia"].iloc[0][:7]
            total_unidades = int(ultimo_mes["unidades"].sum())
            dias_con_datos = ultimo_mes["dia"].nunique()
            st.info(
                f"El último mes con datos es **{mes}**. En ese mes solo hay "
                f"**{total_unidades} unidades vendidas** repartidas en "
                f"**{dias_con_datos} día(s)** con ventas registradas; por eso la "
                "gráfica muestra pocas barras."
            )

        with st.expander("Ver consulta SQL ejecutada"):
            st.code(QUERY_ULTIMO_MES, language="sql")

# =====================================================================
# SECCIÓN: VENTAS POR CATEGORÍA (todo el histórico)
# =====================================================================
st.header("Ventas por categoría (todo el histórico)")

if DB_PATH.exists():
    try:
        categorias = ejecutar_query(QUERY_CATEGORIAS)
    except sqlite3.Error as e:
        st.error(f"Error al consultar la base de datos: {e}")
        categorias = None

    if categorias is not None:
        if categorias.empty:
            st.info("La consulta no devolvió resultados.")
        else:
            categorias["porcentaje"] = (
                categorias["unidades"] / categorias["unidades"].sum()
            )
            orden_categorias = categorias.sort_values(
                "unidades", ascending=False
            )["categoria"].tolist()

            st.write(
                "Esta gráfica cuenta **todas** las ventas registradas, "
                "incluidos los pedidos sin fecha."
            )
            st.altair_chart(
                alt.Chart(categorias).mark_arc(innerRadius=60).encode(
                    theta=alt.Theta("unidades:Q", stack=True),
                    color=alt.Color(
                        "categoria:N",
                        sort=orden_categorias,
                        scale=alt.Scale(scheme=ESQUEMA_COLORES),
                        legend=alt.Legend(title="Categoría"),
                    ),
                    order=alt.Order("unidades:Q", sort="descending"),
                    tooltip=[
                        alt.Tooltip("categoria:N", title="Categoría"),
                        alt.Tooltip("unidades:Q", title="Unidades"),
                        alt.Tooltip("porcentaje:Q", title="Porcentaje", format=".1%"),
                    ],
                ),
                use_container_width=True,
            )

        with st.expander("Ver consulta SQL ejecutada"):
            st.code(QUERY_CATEGORIAS, language="sql")
