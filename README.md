# Dashboard Interactivo: Análisis Exploratorio de Rotación de Empleados (IBM HR)

## Descripción del proyecto

Este proyecto transforma el Análisis Exploratorio de Datos (EDA) desarrollado en la Tarea 3 en una aplicación web interactiva construida con **Python** y **Streamlit**, orientada a audiencias no técnicas (directivos y líderes de Gestión Humana). El dashboard permite explorar los factores asociados a la rotación laboral mediante filtros dinámicos, métricas resumen, visualizaciones interactivas, validación estadística y una narrativa ejecutiva en lenguaje claro.

Para el análisis se utilizó el conjunto de datos **IBM HR Analytics Employee Attrition & Performance** (`WA_Fn-UseC_-HR-Employee-Attrition.csv`), compuesto por **1.470 registros de empleados y 35 variables** demográficas, salariales, de cargo, antigüedad y condiciones laborales. Se seleccionó este dataset porque permite contrastar de forma clara el perfil de los colaboradores que abandonan la organización frente a quienes permanecen en ella, facilitando la identificación de focos de atención para la retención del talento.

## 🚀 Acceso al Dashboard y Evidencia Visual

* **Dashboard en vivo (Streamlit Community Cloud):** https://dashboard-rotacion-hr-jju8jkwjnszxnno6x4vxds.streamlit.app/

<img width="1919" height="1079" alt="captura_dashboard" src="https://github.com/user-attachments/assets/514f4775-eba3-48c7-aa7c-e195513cf384" />
<img width="1919" height="1079" alt="captura_dashboard1" src="https://github.com/user-attachments/assets/85535e1e-98f6-4867-8fd1-481121a09dda" />


## Hallazgos principales del EDA:

* **Tasa general de rotación del 16,1%:** De los 1.470 empleados analizados, 237 dejaron la compañía y 1.233 permanecieron.
* **Fuerte asociación con las horas extra:** Quienes realizan horas extra presentan una tasa de rotación del **30,5%**, casi el triple que quienes cumplen jornada regular (**10,4%**), patrón consistente en todos los departamentos ($\chi^2 = 87,56$; $p < 0,001$).
* **Brecha salarial significativa:** Los empleados que salieron percibían un ingreso mensual promedio de **USD 4.787** (mediana USD 3.202) frente a **USD 6.833** (mediana USD 5.204) de quienes permanecieron ($t = -7,48$; $p < 0,001$).
* **Vulnerabilidad en etapas tempranas:** La mayor proporción de salidas se concentra en empleados jóvenes (18 a 29 años: **27,9%**) y durante sus primeros dos años en la empresa (**29,8%**).

## Instrucciones de instalación y ejecución local:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/felirodsa-tech/dashboard-rotacion-hr
