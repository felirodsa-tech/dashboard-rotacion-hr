import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# -----------------------------------------------------------------------------
# 1. CONFIGURACIÓN GENERAL DE LA PÁGINA
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard EDA - Rotación de Empleados (IBM HR)",
    layout="wide",
    initial_sidebar_state="expanded"
)

sns.set_theme(
    style="whitegrid",
    rc={
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.alpha": 0.4,
        "axes.edgecolor": "#CCCCCC",
    },
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
        }
        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 6px;
            padding: 12px 16px;
            background-color: rgba(128, 128, 128, 0.03);
        }
        h1, h2, h3 {
            letter-spacing: -0.01em;
        }
    </style>
    """,
    unsafe_allow_html=True,
)
PALETA_ATTRITION = {"No": "#4C72B0", "Yes": "#DD8452"}


# -----------------------------------------------------------------------------
# 2. CARGA Y CACHÉ DE DATOS (DATASET DE TAREA 3)
# -----------------------------------------------------------------------------
@st.cache_data
def cargar_datos():
    df = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv", encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    # Categorización por etapas de edad usada en Tarea 3
    bins_edad = [17, 29, 39, 49, 60]
    etiquetas_edad = ["18-29", "30-39", "40-49", "50-60"]
    df["Age_group"] = pd.cut(df["Age"], bins=bins_edad, labels=etiquetas_edad)
    return df


df = cargar_datos()

# -----------------------------------------------------------------------------
# 3. ENCABEZADO DEL DASHBOARD
# -----------------------------------------------------------------------------
st.title("Análisis Exploratorio de la Rotación de Talento Humano")
st.markdown(
    "**Dataset:** IBM HR Analytics Employee Attrition & Performance (1.470 empleados) | "
    "**Audiencia:** Dirección y Gestión Humana"
)
st.divider()

# -----------------------------------------------------------------------------
# 4. SIDEBAR - FILTROS INTERACTIVOS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros de Exploración")
    st.caption("Ajusta los criterios para actualizar dinámicamente métricas, gráficos y pruebas.")

    # Filtro categórico 1: Departamento
    departamentos_disp = sorted(df["Department"].unique().tolist())
    dept_seleccionados = st.multiselect(
        "Departamento (Department):",
        options=departamentos_disp,
        default=departamentos_disp
    )

    # Filtro categórico 2: Horas extra
    overtime_opcion = st.selectbox(
        "Horas extra (OverTime):",
        options=["Todos", "Yes", "No"],
        index=0
    )

    # Filtro numérico 1: Rango de ingreso mensual
    min_inc, max_inc = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    rango_ingreso = st.slider(
        "Ingreso mensual (USD):",
        min_value=min_inc,
        max_value=max_inc,
        value=(min_inc, max_inc),
        step=250
    )

    # Filtro numérico 2: Rango de edad
    min_age, max_age = int(df["Age"].min()), int(df["Age"].max())
    rango_edad = st.slider(
        "Edad del empleado (años):",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age)
    )

# Aplicar filtros al DataFrame
df_filtrado = df[
    (df["Department"].isin(dept_seleccionados)) &
    (df["MonthlyIncome"].between(rango_ingreso[0], rango_ingreso[1])) &
    (df["Age"].between(rango_edad[0], rango_edad[1]))
].copy()

if overtime_opcion != "Todos":
    df_filtrado = df_filtrado[df_filtrado["OverTime"] == overtime_opcion]

if df_filtrado.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados. Amplía los rangos en el menú lateral.")
    st.stop()

# -----------------------------------------------------------------------------
# 5. SECCIÓN 1: EXPLORACIÓN DE DATOS Y MÉTRICAS CLAVE
# -----------------------------------------------------------------------------
st.header("1. Exploración de datos")

total_reg = len(df_filtrado)
tasa_rot = (df_filtrado["Attrition"] == "Yes").mean() * 100
media_ing = df_filtrado["MonthlyIncome"].mean()
std_ing = df_filtrado["MonthlyIncome"].std()
media_edad = df_filtrado["Age"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Registros activos", f"{total_reg:,}")
c2.metric("Tasa de rotación", f"{tasa_rot:.1f}%")
c3.metric("Ingreso medio (USD)", f"${media_ing:,.0f}")
c4.metric("Desv. estándar ingreso", f"${std_ing:,.0f}" if pd.notna(std_ing) else "N/A")
c5.metric("Edad promedio", f"{media_edad:.1f} años")

with st.expander("Ver tabla de datos filtrados", expanded=False):
    cols_vista = [
        "EmployeeNumber", "Department", "JobRole", "Age",
        "MonthlyIncome", "OverTime", "TotalWorkingYears", "YearsAtCompany", "Attrition"
    ]
    st.dataframe(df_filtrado[cols_vista], use_container_width=True, height=280)

st.divider()

# -----------------------------------------------------------------------------
# 6. SECCIÓN 2: VISUALIZACIONES (BASADAS EN TAREA 3 PARTE 3)
# -----------------------------------------------------------------------------
st.header("2. Visualizaciones del comportamiento de rotación")

col_g1, col_g2 = st.columns(2)

# Gráfico 1 (Tarea 3 - Gráfico 7): Tasa de rotación por departamento y horas extra
with col_g1:
    st.subheader("Tasa de rotación por área y horas extra")
    tasa_dept = (
        df_filtrado.assign(rot=(df_filtrado["Attrition"] == "Yes") * 100)
        .groupby(["Department", "OverTime"], as_index=False)
        .agg(tasa_rotacion=("rot", "mean"))
    )
    fig1, ax1 = plt.subplots(figsize=(7, 4.5))
    sns.barplot(
        data=tasa_dept,
        x="Department",
        y="tasa_rotacion",
        hue="OverTime",
        hue_order=["No", "Yes"],
        palette=PALETA_ATTRITION,
        ax=ax1
    )
    for cont in ax1.containers:
        ax1.bar_label(cont, fmt="%.1f%%", padding=3, fontsize=9)
    ax1.set_title("Porcentaje de salida según departamento y carga extra")
    ax1.set_xlabel("Departamento")
    ax1.set_ylabel("Tasa de rotación (%)")
    ax1.set_ylim(0, max(tasa_dept["tasa_rotacion"].max() * 1.18, 10))
    ax1.legend(title="¿Hace horas extra?")
    plt.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

# Gráfico 2 (Tarea 3 - Gráfico 2): Boxplot ingreso mensual según rotación
with col_g2:
    st.subheader("Distribución salarial según permanencia")
    fig2, ax2 = plt.subplots(figsize=(7, 4.5))
    sns.boxplot(
        data=df_filtrado,
        x="Attrition",
        y="MonthlyIncome",
        order=["No", "Yes"],
        palette=PALETA_ATTRITION,
        ax=ax2
    )
    ax2.set_title("Ingreso mensual de quienes permanecen vs. quienes salen")
    ax2.set_xlabel("¿Abandonó la empresa? (No = Permanece, Yes = Salió)")
    ax2.set_ylabel("Ingreso mensual (USD)")
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

col_g3, col_g4 = st.columns(2)

# Gráfico 3 (Tarea 3 - Gráfico 1): Empleados por cargo
with col_g3:
    st.subheader("Distribución de plantilla por cargo")
    orden_roles = df_filtrado["JobRole"].value_counts().index
    fig3, ax3 = plt.subplots(figsize=(7, 4.8))
    sns.countplot(
        data=df_filtrado,
        y="JobRole",
        hue="Attrition",
        order=orden_roles,
        hue_order=["No", "Yes"],
        palette=PALETA_ATTRITION,
        ax=ax3
    )
    ax3.set_title("Cantidad de empleados por cargo y estado de rotación")
    ax3.set_xlabel("Número de empleados")
    ax3.set_ylabel("Cargo")
    ax3.legend(title="¿Salió?")
    plt.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

# Gráfico 4 (Tarea 3 - Gráfico 4): Scatter ingreso vs experiencia total
with col_g4:
    st.subheader("Relación entre experiencia laboral e ingreso")
    fig4, ax4 = plt.subplots(figsize=(7, 4.8))
    sns.scatterplot(
        data=df_filtrado,
        x="TotalWorkingYears",
        y="MonthlyIncome",
        hue="Attrition",
        hue_order=["No", "Yes"],
        palette=PALETA_ATTRITION,
        alpha=0.65,
        ax=ax4
    )
    ax4.set_title("Ingreso mensual frente a años totales de experiencia")
    ax4.set_xlabel("Años totales de experiencia")
    ax4.set_ylabel("Ingreso mensual (USD)")
    ax4.legend(title="¿Salió?")
    plt.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

st.divider()

# -----------------------------------------------------------------------------
# 7. SECCIÓN 3: VALIDACIÓN ESTADÍSTICA (TAREA 3 PARTE 1)
# -----------------------------------------------------------------------------
st.header("3. Validación estadística")
st.markdown(
    "Contraste de hipótesis sobre los datos actualmente filtrados para verificar si las diferencias "
    "observadas son consistentes o producto del azar."
)

col_t1, col_t2 = st.columns(2)

with col_t1:
    st.subheader("Comparación de ingreso mensual (Prueba t de Welch)")
    yes_inc = df_filtrado.loc[df_filtrado["Attrition"] == "Yes", "MonthlyIncome"]
    no_inc = df_filtrado.loc[df_filtrado["Attrition"] == "No", "MonthlyIncome"]

    if len(yes_inc) >= 2 and len(no_inc) >= 2:
        t_stat, p_val_t = stats.ttest_ind(yes_inc, no_inc, equal_var=False)
        st.write(f"- **Ingreso promedio quienes salieron:** USD {yes_inc.mean():,.0f}")
        st.write(f"- **Ingreso promedio quienes permanecen:** USD {no_inc.mean():,.0f}")
        st.write(f"- **Estadístico t:** {t_stat:.2f} | **Valor p:** {p_val_t:.2e}")
        if p_val_t < 0.05:
            st.success(
                "**Interpretación en lenguaje claro:** Existe una diferencia real y consistente entre "
                "los salarios de ambos grupos. Quienes dejan la empresa ganan, en promedio, menos que "
                "quienes permanecen; esta brecha no se debe a simple casualidad."
            )
        else:
            st.info(
                "**Interpretación en lenguaje claro:** Con los filtros actuales, la diferencia salarial "
                "entre quienes salen y quienes permanecen no es lo suficientemente marcada como para "
                "descartar que ocurra por azar."
            )
    else:
        st.warning("Se requieren al menos 2 registros en cada grupo ('Yes' y 'No') para calcular la prueba t.")

with col_t2:
    st.subheader("Asociación entre horas extra y salida (Prueba Chi-cuadrado)")
    tabla_ot = pd.crosstab(df_filtrado["OverTime"], df_filtrado["Attrition"])
    if tabla_ot.shape == (2, 2) and (tabla_ot.values > 0).all():
        chi2, p_val_chi, _, _ = stats.chi2_contingency(tabla_ot)
        tasas_ot = pd.crosstab(df_filtrado["OverTime"], df_filtrado["Attrition"], normalize="index") * 100
        st.write(f"- **Rotación con horas extra:** {tasas_ot.loc['Yes', 'Yes']:.1f}%")
        st.write(f"- **Rotación sin horas extra:** {tasas_ot.loc['No', 'Yes']:.1f}%")
        st.write(f"- **Estadístico Chi-cuadrado:** {chi2:.2f} | **Valor p:** {p_val_chi:.2e}")
        if p_val_chi < 0.05:
            st.success(
                "**Interpretación en lenguaje claro:** Hacer horas extra está fuertemente ligado a una "
                "mayor salida de personal. La proporción de renuncias en quienes trabajan tiempo adicional "
                "triplica prácticamente a la de quienes cumplen jornada regular."
            )
        else:
            st.info(
                "**Interpretación en lenguaje claro:** En este subconjunto filtrado no se observa una "
                "relación clara entre hacer horas extra y abandonar la compañía."
            )
    else:
        st.info("Selecciona tanto 'Yes' como 'No' en el filtro de horas extra para evaluar la asociación completa.")

st.divider()

# -----------------------------------------------------------------------------
# 8. SECCIÓN 4: HALLAZGOS - NARRATIVA PARA AUDIENCIA NO TÉCNICA (COMPONENTE 2)
# -----------------------------------------------------------------------------
st.header("4. Hallazgos y recomendaciones ejecutivas")

st.markdown("""
### ¿Qué analicé?
Se analizó la información histórica del conjunto de datos IBM HR Analytics correspondiente a **1.470 empleados** de la organización. Se evaluaron variables relacionadas con su situación laboral actual tales como: área donde trabaja, nivel jerárquico al cual pertenece, edad, tiempo de servicio en la compañía, salario mensual y cumplimiento de horas extras. El objetivo principal fue determinar cuáles son las características del entorno laboral que diferencian a aquellos empleados que han decidido salir de la empresa respecto a los que continúan en ella. Esto permitirá tomar decisiones más informadas desde el área de Gestión Humana.
### ¿Qué encontré?
De todos los empleados en análisis, 16 por ciento (16,1%) dejaron la organización. Al hacer el análisis de los perfiles encontramos 3 características:
1- Relación entre Horas Extra y Rotación: De aquellos empleados que realizan horas extras hay un 30,5% que dejaron la organización. En cambio los que no tienen horas extras sólo representan un 10,4 %. Esta tendencia se da en todas las áreas pero está más presente en el Departamento de Ventas.
2- Ingresos y antigüedad de los que dejaron la organización: El monto medio mensual que percibían los que dejaron fue de USD $3.202 mientras que quienes permanecieron recibían USD $5.204. Además esta rotación está concentrada en los más jóvenes (entre 18 y 29 años) y en su primeros dos años en la empresa.
3- Estabilidad en Puestos Directivos: Los niveles Gerencial y de Dirección presentan mayores percepciones económicas e incluso presentan una permanencia casi total en la organización.
### ¿Qué significa?
La rotación no es homogénea a todo el negocio sino que está concentrada principalmente en el talento operativo y comercial durante sus primeros periodos de vinculación. Aunque no podemos asegurar que esta situación venga motivada exclusivamente por este tipo de factores (horas extras y bajo salario inicial), sí representan un claro factor de desgaste y pérdida de este tipo de talento aún en formación, incrementando así el costo de adquisición y la curva de aprendizaje.

### ¿Qué se recomendaría?
* **Auditar la carga de horas extra en Ventas y operaciones:** Revisar la distribución de tareas y turnos en los equipos 
  con mayor frecuencia de tiempo adicional para prevenir el agotamiento laboral.
* **Fortalecer el acompañamiento en los primeros 24 meses:** Implementar planes de inducción, mentoría y revisión de 
  planes de carrera para empleados nuevos y menores de 30 años, etapa donde ocurre la mayor fuga de talento.
* **Revisar competitividad salarial en cargos de entrada:** Evaluar las bandas salariales de los puestos operativos 
  (como representantes de ventas y técnicos de laboratorio) frente al mercado para mejorar la retención temprana.
""")

# Dos visualizaciones en lenguaje no técnico integradas en la narrativa (Requisito Componente 2)
st.subheader("Resumen visual para la toma de decisiones")
col_n1, col_n2 = st.columns(2)

with col_n1:
    df["Tenure_group"] = pd.cut(
        df["YearsAtCompany"],
        bins=[-1, 2, 5, 10, df["YearsAtCompany"].max()],
        labels=["0 a 2 años", "3 a 5 años", "6 a 10 años", "Más de 10 años"]
    )
    rot_antig = (
        df.groupby("Tenure_group", observed=True)["Attrition"]
        .apply(lambda s: (s == "Yes").mean() * 100)
        .reset_index(name="Porcentaje_Salida")
    )
    fig_n1, ax_n1 = plt.subplots(figsize=(6.5, 4))
    sns.barplot(data=rot_antig, x="Tenure_group", y="Porcentaje_Salida", color="#DD8452", ax=ax_n1)
    for cont in ax_n1.containers:
        ax_n1.bar_label(cont, fmt="%.1f%%", padding=3)
    ax_n1.set_title("¿Cuándo se van los empleados? Rotación según antigüedad")
    ax_n1.set_xlabel("Tiempo en la empresa")
    ax_n1.set_ylabel("Porcentaje de empleados que salen (%)")
    ax_n1.set_ylim(0, 36)
    plt.tight_layout()
    st.pyplot(fig_n1)
    plt.close(fig_n1)

with col_n2:
    rot_ot_global = (
        df.groupby("OverTime")["Attrition"]
        .apply(lambda s: (s == "Yes").mean() * 100)
        .reset_index(name="Porcentaje_Salida")
    )
    rot_ot_global["Etiqueta"] = rot_ot_global["OverTime"].map(
        {"No": "Sin horas extra", "Yes": "Con horas extra"}
    )
    fig_n2, ax_n2 = plt.subplots(figsize=(6.5, 4))
    sns.barplot(
        data=rot_ot_global,
        x="Etiqueta",
        y="Porcentaje_Salida",
        palette=["#4C72B0", "#DD8452"],
        ax=ax_n2
    )
    for cont in ax_n2.containers:
        ax_n2.bar_label(cont, fmt="%.1f%%", padding=3)
    ax_n2.set_title("Impacto de las horas extra en la salida de personal")
    ax_n2.set_xlabel("Condición de jornada laboral")
    ax_n2.set_ylabel("Porcentaje de empleados que salen (%)")
    ax_n2.set_ylim(0, 36)
    plt.tight_layout()
    st.pyplot(fig_n2)
    plt.close(fig_n2)