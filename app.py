import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.ndimage import binary_erosion

# =====================================================
# CONFIGURACIÓN GENERAL
# =====================================================

st.set_page_config(
    page_title="Visualizador 3D Matemático",
    layout="wide"
)

RESOLUCION = 45

# =====================================================
# TÍTULO
# =====================================================

st.title("Visualizador 3D de Bicilindros y Tricilindros")

st.markdown("""
Este programa permite visualizar sólidos de Steinmetz en 3D,
calcular volumen, área superficial aproximada y comparar con
las fórmulas exactas obtenidas mediante integración matemática.
""")

st.markdown("---")

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.header("Configuración del sólido")

tipo = st.sidebar.selectbox(

    "Seleccione el caso",

    [
        "Bicilindro",
        "Tricilindro",
        "Tricilindro Asimétrico"
    ]
)

# =====================================================
# INPUTS NUMÉRICOS
# =====================================================

st.sidebar.subheader("Radios")

r = st.sidebar.number_input(

    "Radio General",

    min_value=0.0,
    max_value=20.0,

    value=0.0,

    step=0.5
)

r1 = st.sidebar.number_input(

    "Radio Z",

    min_value=0.0,
    max_value=20.0,

    value=0.0,

    step=0.5
)

r2 = st.sidebar.number_input(

    "Radio X",

    min_value=0.0,
    max_value=20.0,

    value=0.0,

    step=0.5
)

r3 = st.sidebar.number_input(

    "Radio Y",

    min_value=0.0,
    max_value=20.0,

    value=0.0,

    step=0.5
)

# =====================================================
# BOTÓN
# =====================================================

mostrar = st.button("Calcular y Visualizar")

# =====================================================
# EJECUTAR SOLO SI SE PRESIONA
# =====================================================

if mostrar:

    # =================================================
    # VALIDACIÓN
    # =================================================

    if (
        tipo != "Tricilindro Asimétrico"
        and r <= 0
    ):

        st.error("El radio debe ser mayor que 0.")

    elif (
        tipo == "Tricilindro Asimétrico"
        and (r1 <= 0 or r2 <= 0 or r3 <= 0)
    ):

        st.error("Todos los radios deben ser mayores que 0.")

    else:

        # =============================================
        # BICILINDRO
        # =============================================

        if tipo == "Bicilindro":

            limite = r

            puntos = np.linspace(-r, r, RESOLUCION)

            X, Y, Z = np.meshgrid(
                puntos,
                puntos,
                puntos
            )

            solido = (
                (X**2 + Y**2 <= r**2)
                &
                (X**2 + Z**2 <= r**2)
            )

            titulo = f"Bicilindro (r={r})"

            # =========================================
            # FÓRMULAS EXACTAS
            # =========================================

            volumen_exacto = (16 * r**3) / 3

            area_exacta = 16 * r**2

            integral_volumen = r"""
            V = \int_{-r}^{r} 4(r^2 - x^2)\,dx
            """

            integral_area = r"""
            A = 16r^2
            """

        # =============================================
        # TRICILINDRO
        # =============================================

        elif tipo == "Tricilindro":

            limite = r

            puntos = np.linspace(-r, r, RESOLUCION)

            X, Y, Z = np.meshgrid(
                puntos,
                puntos,
                puntos
            )

            solido = (
                (X**2 + Y**2 <= r**2)
                &
                (Y**2 + Z**2 <= r**2)
                &
                (X**2 + Z**2 <= r**2)
            )

            titulo = f"Tricilindro (r={r})"

            # =========================================
            # APROXIMACIONES ANALÍTICAS
            # =========================================

            volumen_exacto = 8 * (2 - np.sqrt(2)) * r**3

            area_exacta = 24 * (2 - np.sqrt(2)) * r**2

            integral_volumen = r"""
            V = \iiint_{S} dV
            """

            integral_area = r"""
            A = \iint_{S} dS
            """

        # =============================================
        # TRICILINDRO ASIMÉTRICO
        # =============================================

        else:

            limite = max(r1, r2, r3)

            puntos = np.linspace(
                -limite,
                limite,
                RESOLUCION
            )

            X, Y, Z = np.meshgrid(
                puntos,
                puntos,
                puntos
            )

            solido = (
                (X**2 + Y**2 <= r1**2)
                &
                (Y**2 + Z**2 <= r2**2)
                &
                (X**2 + Z**2 <= r3**2)
            )

            titulo = (
                f"Tricilindro Asimétrico "
                f"(rz={r1}, rx={r2}, ry={r3})"
            )

        # =============================================
        # VOLUMEN NUMÉRICO
        # =============================================

        dx = (2 * limite) / (RESOLUCION - 1)

        volumen_numerico = np.sum(solido) * dx**3

        # =============================================
        # ÁREA NUMÉRICA
        # =============================================

        erosion = binary_erosion(solido)

        frontera = solido ^ erosion

        area_numerica = np.sum(frontera) * dx**2

        # =============================================
        # RESULTADOS
        # =============================================

        st.subheader("Resultados Matemáticos")

        col1, col2 = st.columns(2)

        # =============================================
        # MÉTODO NUMÉRICO
        # =============================================

        with col1:

            st.markdown("### Método Numérico")

            st.write(
                f"Volumen aproximado: "
                f"{volumen_numerico:.4f}"
            )

            st.write(
                f"Área aproximada: "
                f"{area_numerica:.4f}"
            )

        # =============================================
        # MÉTODO ANALÍTICO
        # =============================================

        with col2:

            # =========================================
            # SOLO MOSTRAR SI NO ES ASIMÉTRICO
            # =========================================

            if tipo != "Tricilindro Asimétrico":

                st.markdown("### Método Analítico")

                st.write(
                    f"Volumen exacto: "
                    f"{volumen_exacto:.4f}"
                )

                st.write(
                    f"Área exacta: "
                    f"{area_exacta:.4f}"
                )

            else:

                st.info(
                    "El tricilindro asimétrico "
                    "se resolvió mediante "
                    "aproximación numérica."
                )

        # =============================================
        # ERROR PORCENTUAL
        # =============================================

        if tipo != "Tricilindro Asimétrico":

            st.markdown("---")

            st.subheader("Error porcentual")

            error_volumen = abs(
                (volumen_exacto - volumen_numerico)
                / volumen_exacto
            ) * 100

            error_area = abs(
                (area_exacta - area_numerica)
                / area_exacta
            ) * 100

            st.write(
                f"Error del volumen: "
                f"{error_volumen:.4f}%"
            )

            st.write(
                f"Error del área: "
                f"{error_area:.4f}%"
            )

        # =============================================
        # INTEGRALES
        # =============================================

        if tipo != "Tricilindro Asimétrico":

            st.markdown("---")

            st.subheader("Integrales Matemáticas")

            st.latex(integral_volumen)

            st.latex(integral_area)

        # =============================================
        # PREPARAR DATOS
        # =============================================

        valores = solido.astype(float)

        # =============================================
        # FIGURA 3D
        # =============================================

        fig = go.Figure(

            data=go.Volume(

                x=X.flatten(),
                y=Y.flatten(),
                z=Z.flatten(),

                value=valores.flatten(),

                isomin=0.1,
                isomax=1,

                opacity=0.1,

                surface_count=20,

                colorscale='Viridis'
            )
        )

        # =============================================
        # CONFIGURACIÓN VISUAL
        # =============================================

        fig.update_layout(

            title=titulo,

            scene=dict(

                xaxis_title='Eje X',
                yaxis_title='Eje Y',
                zaxis_title='Eje Z',

                aspectmode='cube',

                bgcolor='rgb(245,245,245)'
            ),

            paper_bgcolor='white',

            height=850
        )

        # =============================================
        # MOSTRAR GRÁFICO
        # =============================================

        st.markdown("---")

        st.subheader("Visualización 3D")

        st.plotly_chart(
            fig,
            use_container_width=True
        )