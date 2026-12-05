from datetime import date, datetime, timedelta
import pandas as pd
import requests
import streamlit as st

# ==========================================
# CONFIGURACIÓN MOBILE-FIRST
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
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 3rem;
            padding-left: 0.9rem;
            padding-right: 0.9rem;
            max-width: 540px;
        }
        input, textarea, select {
            font-size: 16px !important;
        }
        div.stButton > button {
            min-height: 52px;
            font-size: 17px !important;
            font-weight: 600 !important;
            border-radius: 12px !important;
        }
        div[role="radiogroup"] > label {
            background-color: #F8F9FA;
            border: 1px solid #E0E4E8;
            border-radius: 10px;
            padding: 10px 14px;
            margin-bottom: 6px;
            width: 100%;
            cursor: pointer;
        }
        button[data-baseweb="tab"] {
            font-size: 16px !important;
            padding: 10px 16px !important;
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


st.markdown("## 🩺 Visita Médica")
st.caption("Registro rápido en campo • Conectado en la nube")

try:
  df_visitas, opciones_lineas = obtener_datos_nube()
except Exception as err:
  st.error(f"No se pudo conectar con Google Sheets: {err}")
  st.info(
      "Verifica que la URL en Secrets termine en '/exec' y tenga acceso para"
      " 'Cualquier persona'."
  )
  st.stop()

tab_registro, tab_ruta = st.tabs(["📝 Registrar", "🎯 Mi Ruta CRM"])

# ==========================================
# PESTAÑA 1: TARJETA MÓVIL DE REGISTRO
# ==========================================
with tab_registro:
  with st.container(border=True):
    st.markdown("#### 1️⃣ Identificación")
    visitadora = st.text_input(
        "Tu nombre (Visitadora) *",
        value=st.session_state.get("visitadora_guardada", ""),
        placeholder="Ej. Valeria Quispe",
    )
    if visitadora.strip():
      st.session_state["visitadora_guardada"] = visitadora.strip()

    tipo_medico = st.radio(
        "¿El médico ya está en la base?",
        options=["➕ Médico Nuevo", "🔄 Médico ya visitado"],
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
    if tipo_medico == "🔄 Médico ya visitado" and medicos_existentes:
      doctor_nombre = st.selectbox(
          "Selecciona el Dermatólogo *",
          options=medicos_existentes,
      )
      ultimas = df_visitas[
          df_visitas["doctor"].astype(str).str.strip() == doctor_nombre
      ]
      if not ultimas.empty:
        datos_previos = ultimas.iloc[-1].to_dict()
    else:
      if tipo_medico == "🔄 Médico ya visitado" and not medicos_existentes:
        st.info("Aún no hay médicos registrados. Ingresa el primero:")
      doctor_nombre = st.text_input(
          "Nombre del Dermatólogo *",
          placeholder="Ej. Dr. Jorge Paredes",
      )

    especialidad = st.text_input(
        "Especialidad",
        value=str(datos_previos.get("especialidad", "") or "Dermatología"),
    )

  with st.container(border=True):
    st.markdown("#### 2️⃣ Ubicación del Consultorio")
    clinica_consultorio = st.text_input(
        "Clínica / Consultorio / Hospital",
        value=str(datos_previos.get("clinica_consultorio", "")),
        placeholder="Ej. Clínica San Pablo - Cons. 304",
    )
    direccion = st.text_input(
        "Dirección *",
        value=str(datos_previos.get("direccion", "")),
        placeholder="Ej. Av. El Polo 789",
    )
    distrito = st.text_input(
        "Distrito",
        value=str(datos_previos.get("distrito", "")),
        placeholder="Ej. Santiago de Surco",
    )
    telefono = st.text_input(
        "Celular / WhatsApp del consultorio",
        value=str(datos_previos.get("telefono", "")),
        placeholder="Ej. 987 654 321",
    )

  with st.container(border=True):
    st.markdown("#### 3️⃣ Diagnóstico de la Visita")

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
    estado_compra = st.radio(
        "¿Compra nuestros productos?",
        options=opciones_compra,
        index=idx_compra,
    )

    nivel_interes = st.radio(
        "Indicios de compra / Interés",
        options=[
            "❄️ Sin indicios",
            "🌤️ Tibio (evalúa muestras)",
            "🔥 Alto interés (quiere comprar)",
        ],
    )

    prioridad = st.radio(
        "Prioridad de seguimiento",
        options=[
            "🔴 Alta (visitar en 7 días)",
            "🟡 Media (visitar en 15 días)",
            "🟢 Baja (visitar en 30 días)",
        ],
    )

    lineas_abordadas = st.multiselect(
        "Líneas presentadas / Muestras entregadas",
        options=opciones_lineas,
        placeholder="Toca para elegir líneas...",
    )

    dias_sugeridos = (
        7 if "Alta" in prioridad else (15 if "Media" in prioridad else 30)
    )
    proxima_visita = st.date_input(
        "Fecha de próxima visita",
        value=date.today() + timedelta(days=dias_sugeridos),
    )

    observaciones = st.text_area(
        "Nota clave de la visita",
        height=80,
        placeholder="Ej. Solicitó muestras de fotoprotector toque seco...",
    )

  if st.button(
      "💾 Guardar Visita",
      type="primary",
      use_container_width=True,
  ):
    if not visitadora.strip():
      st.warning("⚠️ Por favor ingresa tu nombre.")
    elif not str(doctor_nombre).strip():
      st.warning("⚠️ Por favor ingresa o selecciona el médico.")
    elif not direccion.strip():
      st.warning("⚠️ Por favor ingresa la dirección del centro médico.")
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
        st.success(f"✅ Visita a **{doctor_nombre}** registrada en la nube.")
        st.rerun()
      except Exception as err_save:
        st.error(f"Error al guardar: {err_save}")

# ==========================================
# PESTAÑA 2: TARJETAS MÓVILES DE SEGUIMIENTO CRM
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

    st.info(
        f"📌 **{len(df_ultimo)} médicos** en base • **{pendientes_hoy}** para"
        f" visitar hoy/vencidos • **{alta_prio}** prioridad alta"
    )

    filtro_rapido = st.radio(
        "Ver lista de:",
        options=[
            "🔥 Todos por próxima fecha",
            "🔴 Solo Prioridad Alta",
            "⏰ Vencidos / Para hoy",
        ],
        horizontal=True,
    )

    buscar_txt = st.text_input(
        "Buscar doctor o distrito", placeholder="Ej. Surco, Pérez..."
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
        st.markdown(f"### 👨‍⚕️ {med['doctor']}")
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
        if str(med.get("lineas_abordadas", "")).strip():
          st.write(f"🧴 **Líneas:** {med['lineas_abordadas']}")
        if str(med.get("observaciones", "")).strip():
          st.info(f"📝 {med['observaciones']}")
