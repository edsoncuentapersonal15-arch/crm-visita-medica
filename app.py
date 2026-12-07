from datetime import date, datetime, timedelta
import pandas as pd
import requests
import streamlit as st

# ==========================================
# CONFIGURACIÓN GENERAL Y ESTILO MODERNO
# ==========================================
st.set_page_config(
    page_title="Visita Médica CRM",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Oculta la barra superior de Streamlit (Share, estrella, lápiz, menú) y el pie de página */
        [data-testid="stToolbar"],
        [data-testid="stHeader"],
        header[data-testid="stHeader"],
        .stAppDeployButton,
        #MainMenu,
        footer {
            display: none !important;
            visibility: hidden !important;
        }

        /* Contenedor principal limpio y adaptable a móvil/escritorio */
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 3rem;
            padding-left: 1rem;
            padding-right: 1rem;
            max-width: 740px;
        }

        /* Cabecera estilo ficha médica moderna */
        .crm-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #EEF6FA;
            border: 1.5px solid #B8D8E8;
            border-radius: 16px;
            padding: 14px 20px;
            margin-bottom: 1.1rem;
        }
        .crm-brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .crm-icon-box {
            width: 44px;
            height: 44px;
            border-radius: 10px;
            background: #0F172A;
            color: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
        }
        .crm-brand-title {
            font-size: 15px;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.15;
        }
        .crm-brand-sub {
            font-size: 12px;
            color: #475569;
            line-height: 1.2;
        }
        .crm-main-title {
            font-size: 22px;
            font-weight: 900;
            letter-spacing: 0.5px;
            color: #0F172A;
            text-align: right;
        }

        /* Títulos de sección en azul clínico */
        .section-heading {
            color: #0B5ED7;
            font-size: 14px;
            font-weight: 800;
            letter-spacing: 0.6px;
            text-transform: uppercase;
            margin-top: 0.6rem;
            margin-bottom: 0.65rem;
            padding-bottom: 4px;
            border-bottom: 1.5px solid #E2EEF6;
        }

        /* Tarjeta contenedora limpia */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
            border: 1px solid #DCEAF2 !important;
            background-color: #FFFFFF !important;
            padding: 6px 10px !important;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }

        /* Inputs con estilo suave y redondeado */
        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div,
        div[data-baseweb="select"] > div {
            background-color: #F3F8FB !important;
            border: 1.5px solid #9EC5DC !important;
            border-radius: 12px !important;
        }
        input, textarea, select {
            font-size: 16px !important;
            color: #0F172A !important;
        }

        /* Botón principal */
        div.stButton > button[kind="primary"] {
            min-height: 52px;
            font-size: 16px !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
            background-color: #0B5ED7 !important;
            border: none !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #094BB0 !important;
        }

        /* Pestañas limpias */
        button[data-baseweb="tab"] {
            font-size: 15px !important;
            font-weight: 700 !important;
            padding: 10px 18px !important;
        }

        /* Apilar columnas en móviles pequeños */
        @media (max-width: 640px) {
            .crm-header {
                flex-direction: column;
                align-items: flex-start;
                gap: 8px;
            }
            .crm-main-title {
                text-align: left;
                font-size: 19px;
            }
            div[data-testid="stHorizontalBlock"] {
                flex-direction: column !important;
                gap: 0.25rem !important;
            }
            div[data-testid="stHorizontalBlock"] > div {
                width: 100% !important;
                flex: 1 1 100% !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

APPS_SCRIPT_URL = st.secrets["APPS_SCRIPT_URL"]

COLUMNAS_VISITAS = [
    "fecha_registro",
    "visitadora",
    "doctor",
    "especialidad",
    "clinica_consultorio",
    "direccion",
    "distrito",
    "telefono",
    "estado_compra",
    "nivel_interes",
    "prioridad",
    "lineas_abordadas",
    "proxima_visita",
    "observaciones",
]

LINEAS_DEFAULT = [
    "Limpieza Facial",
    "Fotoprotección",
    "Hidratación",
    "Antiedad",
    "Capilar",
    "Corporal",
]


@st.cache_data(ttl=15, show_spinner="Cargando base de médicos...")
def obtener_datos_nube():
  resp = requests.get(APPS_SCRIPT_URL, timeout=15)
  resp.raise_for_status()
  data = resp.json()

  visitas = data.get("visitas", [])
  lineas = data.get("lineas", []) or LINEAS_DEFAULT

  if not visitas:
    df = pd.DataFrame(columns=COLUMNAS_VISITAS)
  else:
    df = pd.DataFrame(visitas)
    for col in COLUMNAS_VISITAS:
      if col not in df.columns:
        df[col] = ""
    df = df[COLUMNAS_VISITAS]

  return df, lineas


def guardar_visita_nube(fila_dict):
  resp = requests.post(APPS_SCRIPT_URL, json=fila_dict, timeout=15)
  resp.raise_for_status()
  resultado = resp.json()
  if resultado.get("status") != "ok":
    raise RuntimeError(resultado.get("mensaje", "Error desconocido al guardar"))
  obtener_datos_nube.clear()


# ==========================================
# CABECERA MODERNA
# ==========================================
st.markdown(
    """
    <div class="crm-header">
        <div class="crm-brand">
            <div class="crm-icon-box">🩺</div>
            <div>
                <div class="crm-brand-title">Campo Médico</div>
                <div class="crm-brand-sub">Registro en tiempo real</div>
            </div>
        </div>
        <div class="crm-main-title">VISITA MÉDICA</div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
  df_visitas, opciones_lineas = obtener_datos_nube()
except Exception as err:
  st.error(f"No se pudo conectar con Google Sheets: {err}")
  st.info(
      "Verifica que la URL en Secrets termine en '/exec' y tenga acceso para"
      " 'Cualquier persona'."
  )
  st.stop()

tab_registro, tab_ruta = st.tabs(["📝 Formulario de Visita", "🎯 Mi Ruta CRM"])

# ==========================================
# PESTAÑA 1: FORMULARIO ESTRUCTURADO Y LIMPIO
# ==========================================
with tab_registro:
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">Información del Médico</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
      visitadora = st.text_input(
          "Visitadora médica *",
          value=st.session_state.get("visitadora_guardada", ""),
          placeholder="Ej. Valeria Quispe",
      )
      if visitadora.strip():
        st.session_state["visitadora_guardada"] = visitadora.strip()
    with col2:
      tipo_medico = st.radio(
          "Tipo de registro",
          options=["➕ Médico Nuevo", "🔄 Ya visitado"],
          horizontal=True,
      )

    medicos_existentes = (
        sorted(
            [
                str(m).strip()
                for m in df_visitas["doctor"].dropna().unique()
                if str(m).strip()
            ]
        )
        if not df_visitas.empty
        else []
    )

    datos_previos = {}
    col_doc, col_esp = st.columns([1.25, 0.75])
    with col_doc:
      if tipo_medico == "🔄 Ya visitado" and medicos_existentes:
        doctor_nombre = st.selectbox(
            "Nombre del Dermatólogo *",
            options=medicos_existentes,
        )
        ultimas = df_visitas[
            df_visitas["doctor"].astype(str).str.strip() == doctor_nombre
        ]
        if not ultimas.empty:
          datos_previos = ultimas.iloc[-1].to_dict()
      else:
        if tipo_medico == "🔄 Ya visitado" and not medicos_existentes:
          st.caption("Aún no hay médicos en la base; ingresa el primero.")
        doctor_nombre = st.text_input(
            "Nombre del Dermatólogo *",
            placeholder="Ej. Dr. Jorge Paredes",
        )
    with col_esp:
      especialidad = st.text_input(
          "Especialidad",
          value=str(datos_previos.get("especialidad", "") or "Dermatología"),
      )

    st.markdown(
        '<div class="section-heading">Ubicación del Consultorio</div>',
        unsafe_allow_html=True,
    )

    col_cli, col_tel = st.columns([1.2, 0.8])
    with col_cli:
      clinica_consultorio = st.text_input(
          "Clínica / Consultorio",
          value=str(datos_previos.get("clinica_consultorio", "")),
          placeholder="Ej. Clínica San Pablo - Cons. 304",
      )
    with col_tel:
      telefono = st.text_input(
          "Teléfono / WhatsApp",
          value=str(datos_previos.get("telefono", "")),
          placeholder="Ej. 987 654 321",
      )

    col_dir, col_dis = st.columns([1.25, 0.75])
    with col_dir:
      direccion = st.text_input(
          "Dirección *",
          value=str(datos_previos.get("direccion", "")),
          placeholder="Ej. Av. El Polo 789",
      )
    with col_dis:
      distrito = st.text_input(
          "Distrito",
          value=str(datos_previos.get("distrito", "")),
          placeholder="Ej. Santiago de Surco",
      )

    st.markdown(
        '<div class="section-heading">Diagnóstico y Seguimiento</div>',
        unsafe_allow_html=True,
    )

    opciones_compra = [
        "Nunca compró",
        "Alguna vez compró",
        "Sí compra actualmente",
        "Solo usa competencia",
    ]
    idx_compra = (
        opciones_compra.index(datos_previos["estado_compra"])
        if str(datos_previos.get("estado_compra", "")) in opciones_compra
        else 0
    )

    col_est, col_int = st.columns(2)
    with col_est:
      estado_compra = st.selectbox(
          "Estado de compra",
          options=opciones_compra,
          index=idx_compra,
      )
    with col_int:
      nivel_interes = st.selectbox(
          "Nivel de interés",
          options=[
              "❄️ Sin indicios",
              "🌤️ Tibio (evalúa muestras)",
              "🔥 Alto interés (quiere comprar)",
          ],
      )

    col_prio, col_prox = st.columns(2)
    with col_prio:
      prioridad = st.selectbox(
          "Prioridad de seguimiento",
          options=[
              "🔴 Alta (visitar en 7 días)",
              "🟡 Media (visitar en 15 días)",
              "🟢 Baja (visitar en 30 días)",
          ],
      )
    with col_prox:
      dias_sugeridos = (
          7 if "Alta" in prioridad else (15 if "Media" in prioridad else 30)
      )
      proxima_visita = st.date_input(
          "Próxima visita",
          value=date.today() + timedelta(days=dias_sugeridos),
      )

    st.markdown(
        '<div class="section-heading">Líneas y Detalles de Visita</div>',
        unsafe_allow_html=True,
    )

    lineas_abordadas = st.multiselect(
        "Líneas abordadas / Muestras entregadas",
        options=opciones_lineas,
        placeholder="Selecciona una o más líneas...",
    )

    observaciones = st.text_area(
        "Observaciones / Acuerdos de la visita",
        height=95,
        placeholder="Ej. Solicitó muestras de fotoprotector toque seco para prueba clínica...",
    )

    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    if st.button(
        "💾 Guardar Visita",
        type="primary",
        use_container_width=True,
    ):
      if not visitadora.strip():
        st.warning("⚠️ Por favor ingresa el nombre de la visitadora.")
      elif not str(doctor_nombre).strip():
        st.warning("⚠️ Por favor ingresa o selecciona el médico.")
      elif not direccion.strip():
        st.warning("⚠️ Por favor ingresa la dirección del consultorio.")
      else:
        try:
          nueva_fila = {
              "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M"),
              "visitadora": visitadora.strip(),
              "doctor": str(doctor_nombre).strip(),
              "especialidad": especialidad.strip(),
              "clinica_consultorio": clinica_consultorio.strip(),
              "direccion": direccion.strip(),
              "distrito": distrito.strip(),
              "telefono": telefono.strip(),
              "estado_compra": estado_compra,
              "nivel_interes": nivel_interes,
              "prioridad": prioridad,
              "lineas_abordadas": ", ".join(lineas_abordadas),
              "proxima_visita": str(proxima_visita),
              "observaciones": observaciones.strip(),
          }
          guardar_visita_nube(nueva_fila)
          st.success(f"✅ Visita a **{doctor_nombre}** guardada correctamente.")
          st.rerun()
        except Exception as err_save:
          st.error(f"Error al guardar: {err_save}")

# ==========================================
# PESTAÑA 2: TARJETAS DE SEGUIMIENTO CRM
# ==========================================
with tab_ruta:
  if df_visitas.empty:
    st.info("Aún no hay visitas registradas.")
  else:
    df_work = df_visitas.copy()
    df_work["fecha_prox_dt"] = pd.to_datetime(
        df_work["proxima_visita"].astype(str).str[:10], errors="coerce"
    )
    df_work["_orden"] = range(len(df_work))
    df_ultimo = (
        df_work.sort_values("_orden")
        .groupby(
            df_work["doctor"].astype(str).str.strip().str.lower(),
            as_index=False,
        )
        .last()
    )

    hoy_dt = pd.Timestamp(date.today())
    pendientes_hoy = int(
        (
            df_ultimo["fecha_prox_dt"].notna()
            & (df_ultimo["fecha_prox_dt"] <= hoy_dt)
        ).sum()
    )
    alta_prio = int(
        df_ultimo["prioridad"].astype(str).str.contains("Alta", na=False).sum()
    )

    with st.container(border=True):
      st.markdown(
          '<div class="section-heading">Resumen de Ruta</div>',
          unsafe_allow_html=True,
      )
      m1, m2, m3 = st.columns(3)
      m1.metric("Médicos", len(df_ultimo))
      m2.metric("Hoy / Vencidos", pendientes_hoy)
      m3.metric("Prioridad Alta", alta_prio)

      col_f1, col_f2 = st.columns([1.15, 0.85])
      with col_f1:
        filtro_rapido = st.selectbox(
            "Filtrar ruta",
            options=[
                "🔥 Todos por próxima fecha",
                "🔴 Solo Prioridad Alta",
                "⏰ Vencidos / Para hoy",
            ],
        )
      with col_f2:
        buscar_txt = st.text_input(
            "Buscar", placeholder="Doctor, distrito o clínica..."
        )

    df_lista = df_ultimo.copy()
    if filtro_rapido == "🔴 Solo Prioridad Alta":
      df_lista = df_lista[
          df_lista["prioridad"].astype(str).str.contains("Alta", na=False)
      ]
    elif filtro_rapido == "⏰ Vencidos / Para hoy":
      df_lista = df_lista[
          df_lista["fecha_prox_dt"].notna()
          & (df_lista["fecha_prox_dt"] <= hoy_dt)
      ]

    if buscar_txt.strip():
      q = buscar_txt.strip().lower()
      df_lista = df_lista[
          df_lista["doctor"].astype(str).str.lower().str.contains(q, na=False)
          | df_lista["distrito"].astype(str).str.lower().str.contains(q, na=False)
          | df_lista["clinica_consultorio"]
          .astype(str)
          .str.lower()
          .str.contains(q, na=False)
      ]

    df_lista = df_lista.sort_values(
        by="fecha_prox_dt", ascending=True, na_position="last"
    )

    for _, med in df_lista.iterrows():
      with st.container(border=True):
        st.markdown(
            '<div class="section-heading">Ficha de Seguimiento</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"**👨‍⚕️ {med['doctor']}** — *{med.get('especialidad', '')}*")
        st.caption(
            f"🏥 {med.get('clinica_consultorio') or 'Consultorio'} • 📍"
            f" {med.get('direccion', '')} ({med.get('distrito', '')})"
        )
        st.write(
            f"**Estado:** {med.get('estado_compra', '')} | **Interés:**"
            f" {med.get('nivel_interes', '')}"
        )
        st.write(
            f"**Prioridad:** {med.get('prioridad', '')} | 📅 **Próx. visita:**"
            f" `{str(med.get('proxima_visita', ''))[:10]}`"
        )
        if str(med.get("telefono", "")).strip():
          st.write(f"📞 **Teléfono:** {med['telefono']}")
        if str(med.get("lineas_abordadas", "")).strip():
          st.write(f"🧴 **Líneas:** {med['lineas_abordadas']}")
        if str(med.get("observaciones", "")).strip():
          st.info(f"📝 {med['observaciones']}")
