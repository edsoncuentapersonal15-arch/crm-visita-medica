from datetime import date, datetime, timedelta
import pandas as pd
import requests
import streamlit as st

# ==========================================
# CONFIGURACIÓN GENERAL Y ESTILO MOBILE-FIRST
# ==========================================
st.set_page_config(
    page_title="Ficha de Registro de Campo | Laboratorio VENA",
    page_icon="💧",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Oculta barras superiores, botones de edición y pie de página de Streamlit */
        [data-testid="stToolbar"],
        [data-testid="stHeader"],
        header[data-testid="stHeader"],
        .stAppDeployButton,
        #MainMenu,
        footer {
            display: none !important;
            visibility: hidden !important;
        }

        /* Fondo general blanco limpio y ancho optimizado para celular */
        .stApp {
            background-color: #F4F7FA;
        }
        .block-container {
            padding-top: 0.9rem;
            padding-bottom: 3rem;
            padding-left: 0.85rem;
            padding-right: 0.85rem;
            max-width: 680px;
        }

        /* Cabecera azul marino corporativo y blanco (referencia visual) */
        .vena-header {
            background: linear-gradient(135deg, #1B4363 0%, #245780 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 16px 18px;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            box-shadow: 0 4px 12px rgba(27, 67, 99, 0.18);
        }
        .vena-header-left {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .alma-logo-card {
            background-color: #FFFFFF;
            border-radius: 12px;
            padding: 8px 12px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-width: 78px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
        }
        .alma-wordmark {
            font-family: Georgia, 'Times New Roman', serif;
            font-size: 16px;
            font-weight: 700;
            letter-spacing: 2px;
            color: #0F172A;
            line-height: 1.05;
            margin-top: 2px;
        }
        .alma-sub {
            font-size: 6.5px;
            font-weight: 700;
            letter-spacing: 1.2px;
            color: #1B4363;
            text-transform: uppercase;
            margin-top: 1px;
        }
        .vena-title {
            font-size: 19px;
            font-weight: 800;
            letter-spacing: 0.4px;
            color: #FFFFFF;
            line-height: 1.2;
            margin: 0;
        }
        .vena-subtitle {
            font-size: 13px;
            font-weight: 500;
            color: #DCEAF6;
            margin-top: 3px;
        }

        /* Títulos de bloque en azul corporativo */
        .section-heading {
            color: #1B4363;
            font-size: 14px;
            font-weight: 800;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            margin-top: 0.3rem;
            margin-bottom: 0.75rem;
            padding-bottom: 6px;
            border-bottom: 2px solid #1B4363;
        }

        /* Tarjetas blancas con borde limpio */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px !important;
            border: 1px solid #D3E1ED !important;
            background-color: #FFFFFF !important;
            padding: 8px 12px !important;
            margin-bottom: 0.65rem !important;
            box-shadow: 0 2px 8px rgba(27, 67, 99, 0.05);
        }

        /* Inputs limpios en blanco con borde azul suave (evita zoom en iOS/Android con 16px) */
        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div,
        div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 1.5px solid #B7CEE0 !important;
            border-radius: 10px !important;
        }
        div[data-baseweb="input"] > div:focus-within,
        div[data-baseweb="textarea"] > div:focus-within,
        div[data-baseweb="select"] > div:focus-within {
            border-color: #1B4363 !important;
            box-shadow: 0 0 0 1px #1B4363 !important;
        }
        input, textarea, select {
            font-size: 16px !important;
            color: #0F172A !important;
        }

        /* Botón principal azul marino */
        div.stButton > button[kind="primary"] {
            min-height: 54px;
            font-size: 16px !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
            background-color: #1B4363 !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 4px 10px rgba(27, 67, 99, 0.22);
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #14334C !important;
        }

        /* Pestañas superiores */
        button[data-baseweb="tab"] {
            font-size: 15px !important;
            font-weight: 700 !important;
            color: #1B4363 !important;
            padding: 10px 14px !important;
        }

        /* Pie de tarjeta azul marino igual a referencia */
        .vena-footer-bar {
            background-color: #1B4363;
            color: #FFFFFF;
            border-radius: 10px;
            padding: 10px 14px;
            font-size: 12px;
            font-weight: 600;
            text-align: center;
            margin-top: 0.6rem;
        }

        /* Adaptación total a pantallas de celular */
        @media (max-width: 640px) {
            .vena-header {
                padding: 14px;
                gap: 10px;
            }
            .vena-title {
                font-size: 16px;
            }
            .vena-subtitle {
                font-size: 12px;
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
    "tipo_registro",
    "doctor",
    "distrito",
    "tipo_establecimiento",
    "nombre_establecimiento",
    "horario_visita",
    "zona",
    "especialidad",
    "autoriza_grabar",
    "accion_pitch",
    "sampling_realizado",
    "cantidad_sampling",
    "proxima_visita",
    "hidratante_receta",
    "marca_actual",
    "nivel_interes",
    "objecion",
    "farmacia_aliada",
    "encargado_farmacia",
    "stock_alma",
    "quiere_sell_in",
    "horario_atencion",
    "dias_atencion",
    "whatsapp",
    "farmacia_cercana_comp",
    "marcas_competencia",
    "rango_precios_comp",
    "cobertura",
    "sampling_cierre",
    "feedback_cierre",
    "observaciones",
]

DISTRITOS_LIMA = [
    "Ancón",
    "Ate",
    "Barranco",
    "Breña",
    "Carabayllo",
    "Chaclacayo",
    "Chorrillos",
    "Cieneguilla",
    "Comas",
    "El Agustino",
    "Independencia",
    "Jesús María",
    "La Molina",
    "La Victoria",
    "Lima (Cercado)",
    "Lince",
    "Los Olivos",
    "Lurigancho - Chosica",
    "Lurín",
    "Magdalena del Mar",
    "Miraflores",
    "Pachacámac",
    "Pucusana",
    "Pueblo Libre",
    "Puente Piedra",
    "Punta Hermosa",
    "Punta Negra",
    "Rímac",
    "San Bartolo",
    "San Borja",
    "San Isidro",
    "San Juan de Lurigancho",
    "San Juan de Miraflores",
    "San Luis",
    "San Martín de Porres",
    "San Miguel",
    "Santa Anita",
    "Santa María del Mar",
    "Santa Rosa",
    "Santiago de Surco",
    "Surquillo",
    "Villa El Salvador",
    "Villa María del Triunfo",
    "Callao (Provincia Constitucional)",
]

ZONAS_LIMA = [
    "Lima Centro",
    "Lima Sur",
    "Lima Norte",
    "Lima Este",
    "Lima Oeste",
]

ESPECIALIDADES = [
    "Dermo Clínico",
    "Dermo Pediátrico",
    "Cirujano Plástico",
    "Cirujano Estético",
    "Médico Estético",
    "Médico General",
    "Dermatóloga",
    "Pediatra",
]


@st.cache_data(ttl=15, show_spinner="Cargando base de médicos...")
def obtener_datos_nube():
  resp = requests.get(APPS_SCRIPT_URL, timeout=15)
  resp.raise_for_status()
  data = resp.json()

  visitas = data.get("visitas", [])
  if not visitas:
    df = pd.DataFrame(columns=COLUMNAS_VISITAS)
  else:
    df = pd.DataFrame(visitas)
    for col in COLUMNAS_VISITAS:
      if col not in df.columns:
        df[col] = ""
    df = df[COLUMNAS_VISITAS]

  return df


def guardar_visita_nube(fila_dict):
  resp = requests.post(APPS_SCRIPT_URL, json=fila_dict, timeout=15)
  resp.raise_for_status()
  resultado = resp.json()
  if resultado.get("status") != "ok":
    raise RuntimeError(resultado.get("mensaje", "Error desconocido al guardar"))
  obtener_datos_nube.clear()


# ==========================================
# CABECERA CORPORATIVA (AZUL MARINO Y BLANCO + LOGO ALMA)
# ==========================================
st.markdown(
    """
    <div class="vena-header">
        <div class="vena-header-left">
            <div class="alma-logo-card">
                <svg width="26" height="32" viewBox="0 0 100 125" xmlns="http://www.w3.org/2000/svg">
                    <path d="M50 4 C50 4 10 54 10 82 C10 104.5 27.9 121 50 121 C72.1 121 90 104.5 90 82 C90 79.5 89.8 77 89.4 74.6 C81 92 61 103 36 103 C31 103 26.5 102.5 22.5 101.6 C50 98 74 83 84.5 60 C73 36 50 4 50 4 Z" fill="#3674B5"/>
                </svg>
                <div class="alma-wordmark">ALMA</div>
                <div class="alma-sub">CLINICAL SKINCARE</div>
            </div>
            <div>
                <div class="vena-title">FICHA DE REGISTRO DE CAMPO</div>
                <div class="vena-subtitle">Laboratorio VENA</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
  df_visitas = obtener_datos_nube()
except Exception as err:
  st.error(f"No se pudo conectar con Google Sheets: {err}")
  st.info(
      "Verifica que la URL en Secrets termine en '/exec' y tenga acceso para"
      " 'Cualquier persona'."
  )
  st.stop()

tab_registro, tab_ruta = st.tabs(["📝 Ficha de Campo", "🎯 Ruta y Médicos"])

# ==========================================
# PESTAÑA 1: FICHA DE REGISTRO EN CAMPO
# ==========================================
with tab_registro:
  # ------------------------------------------
  # BLOQUE 1: DATOS DEL MÉDICO (2 MÓDULOS)
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">1. Datos del Médico</div>',
        unsafe_allow_html=True,
    )

    visitadora = st.text_input(
        "Visitadora Médica *",
        value=st.session_state.get("visitadora_guardada", ""),
        placeholder="Nombre de la visitadora",
    )
    if visitadora.strip():
      st.session_state["visitadora_guardada"] = visitadora.strip()

    modulo_medico = st.radio(
        "Seleccione el módulo de atención:",
        options=[
            "➕ Registrar Nuevo Doctor",
            "🔍 Consultar Doctor Registrado",
        ],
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

    if modulo_medico == "🔍 Consultar Doctor Registrado":
      if not medicos_existentes:
        st.info(
            "Aún no hay médicos registrados en la base. Cambia a 'Registrar"
            " Nuevo Doctor' para crear el primero."
        )
        doctor_nombre = st.text_input(
            "Nombre del Doctor *",
            placeholder="Ej. Dr. Carlos Mendoza",
        )
      else:
        doctor_nombre = st.selectbox(
            "Buscar / Seleccionar Doctor Registrado *",
            options=medicos_existentes,
        )
        historial_doc = df_visitas[
            df_visitas["doctor"].astype(str).str.strip() == doctor_nombre
        ]
        if not historial_doc.empty:
          datos_previos = historial_doc.iloc[-1].to_dict()
          st.info(
              f"📋 **Última visita:** {str(datos_previos.get('fecha_registro', ''))[:10]} | "
              f"**Especialidad:** {datos_previos.get('especialidad', '-')} | "
              f"**Distrito:** {datos_previos.get('distrito', '-')} | "
              f"**Interés:** {datos_previos.get('nivel_interes', '-')}"
          )
    else:
      doctor_nombre = st.text_input(
          "Nombre del Doctor *",
          placeholder="Ej. Dr. Carlos Mendoza",
      )

    col_m1, col_m2 = st.columns(2)
    with col_m1:
      distrito_previo = str(datos_previos.get("distrito", "")).strip()
      idx_distrito = (
          DISTRITOS_LIMA.index(distrito_previo)
          if distrito_previo in DISTRITOS_LIMA
          else DISTRITOS_LIMA.index("Miraflores")
      )
      distrito = st.selectbox(
          "Distrito (Lima) *",
          options=DISTRITOS_LIMA,
          index=idx_distrito,
      )
    with col_m2:
      tipos_estab = ["Clínica", "Hospital", "Consultorio"]
      estab_previo = str(datos_previos.get("tipo_establecimiento", "")).strip()
      idx_estab = (
          tipos_estab.index(estab_previo) if estab_previo in tipos_estab else 0
      )
      tipo_establecimiento = st.selectbox(
          "Tipo de Establecimiento *",
          options=tipos_estab,
          index=idx_estab,
      )

    col_m3, col_m4 = st.columns(2)
    with col_m3:
      nombre_establecimiento = st.text_input(
          "Nombre de Clínica / Hospital / Consultorio",
          value=str(datos_previos.get("nombre_establecimiento", "")),
          placeholder="Ej. Clínica Anglo Americana - Cons. 402",
      )
    with col_m4:
      horario_visita = st.text_input(
          "Horario de Visita *",
          value=str(datos_previos.get("horario_visita", "")),
          placeholder="Ej. 10:30 a.m. - 11:30 a.m.",
      )

    col_m5, col_m6, col_m7 = st.columns(3)
    with col_m5:
      zona_previa = str(datos_previos.get("zona", "")).strip()
      idx_zona = ZONAS_LIMA.index(zona_previa) if zona_previa in ZONAS_LIMA else 0
      zona = st.selectbox(
          "Zona *",
          options=ZONAS_LIMA,
          index=idx_zona,
      )
    with col_m6:
      esp_previa = str(datos_previos.get("especialidad", "")).strip()
      idx_esp = (
          ESPECIALIDADES.index(esp_previa)
          if esp_previa in ESPECIALIDADES
          else 0
      )
      especialidad = st.selectbox(
          "Especialidad *",
          options=ESPECIALIDADES,
          index=idx_esp,
      )
    with col_m7:
      opciones_grabar = ["Sí", "No", "Bajo condiciones"]
      grabar_previo = str(datos_previos.get("autoriza_grabar", "")).strip()
      idx_grabar = (
          opciones_grabar.index(grabar_previo)
          if grabar_previo in opciones_grabar
          else 1
      )
      autoriza_grabar = st.selectbox(
          "¿Autoriza grabar en su local? *",
          options=opciones_grabar,
          index=idx_grabar,
      )

  # ------------------------------------------
  # BLOQUE 2: PITCH Y SAMPLING
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">2. Pitch y Sampling</div>',
        unsafe_allow_html=True,
    )

    col_p1, col_p2 = st.columns(2)
    with col_p1:
      accion_pitch = st.selectbox(
          "Acción realizada *",
          options=[
              "Pitch realizado",
              "Sampling entregado",
              "Folleto entregado",
              "Entrega en mano",
          ],
      )
    with col_p2:
      sampling_realizado = st.selectbox(
          "¿Se realizó el sampling? *",
          options=["Sí", "No"],
      )

    col_p3, col_p4 = st.columns(2)
    with col_p3:
      cantidad_sampling = st.text_input(
          "Cantidad de sampling",
          placeholder="Ej. 6 unidades ALMA Urea 10%",
      )
    with col_p4:
      proxima_visita = st.date_input(
          "Fecha de próxima visita *",
          value=date.today() + timedelta(days=7),
      )

  # ------------------------------------------
  # BLOQUE 3: FEEDBACK DEL MÉDICO
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">3. Feedback del Médico</div>',
        unsafe_allow_html=True,
    )

    col_f1, col_f2 = st.columns(2)
    with col_f1:
      hidratante_receta = st.text_input(
          "¿Qué hidratante receta en la actualidad?",
          value=str(datos_previos.get("hidratante_receta", "")),
          placeholder="Ej. Emoliente con urea 10% / ceramidas",
      )
    with col_f2:
      marca_actual = st.text_input(
          "¿Qué marca usa actualmente?",
          value=str(datos_previos.get("marca_actual", "")),
          placeholder="Ej. Eucerin, Cetaphil, ISDIN, La Roche...",
      )

    col_f3, col_f4 = st.columns(2)
    with col_f3:
      nivel_interes = st.selectbox(
          "Nivel de interés *",
          options=["Alto", "Medio", "Bajo"],
      )
    with col_f4:
      objecion_sel = st.selectbox(
          "Objeción principal *",
          options=[
              "Precio",
              "No lo conoce",
              "Ya usa otra marca",
              "No hay en farmacia",
              "Sin objeción",
              "Otro",
          ],
      )

    otra_objecion_texto = ""
    if objecion_sel == "Otro":
      otra_objecion_texto = st.text_input(
          "Especifique la otra objeción *",
          placeholder="Escriba aquí el detalle de la objeción...",
      )

  # ------------------------------------------
  # BLOQUE 4: FARMACIA ALIADA
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">4. Farmacia Aliada</div>',
        unsafe_allow_html=True,
    )

    col_fa1, col_fa2 = st.columns(2)
    with col_fa1:
      farmacia_aliada = st.text_input(
          "Farmacia cercana",
          value=str(datos_previos.get("farmacia_aliada", "")),
          placeholder="Ej. Botica Dermatológica San Borja",
      )
    with col_fa2:
      encargado_farmacia = st.text_input(
          "Encargado de la farmacia",
          value=str(datos_previos.get("encargado_farmacia", "")),
          placeholder="Nombre del químico o encargado",
      )

    col_fa3, col_fa4 = st.columns(2)
    with col_fa3:
      stock_alma = st.selectbox(
          "¿Tiene ALMA en stock?",
          options=["No", "Sí", "No sabe"],
      )
    with col_fa4:
      quiere_sell_in = st.selectbox(
          "¿Quiere Sell-In?",
          options=["Sí", "No"],
      )

  # ------------------------------------------
  # BLOQUE 5: HORARIO DE ATENCIÓN Y CONTACTOS
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">5. Horario de Atención y Contactos</div>',
        unsafe_allow_html=True,
    )

    col_h1, col_h2, col_h3 = st.columns(3)
    with col_h1:
      horario_atencion = st.text_input(
          "Horario de atención",
          value=str(datos_previos.get("horario_atencion", "")),
          placeholder="Ej. 9:00 a.m. - 6:00 p.m.",
      )
    with col_h2:
      dias_atencion = st.text_input(
          "Días de atención",
          value=str(datos_previos.get("dias_atencion", "")),
          placeholder="Ej. Lunes, Miércoles y Viernes",
      )
    with col_h3:
      whatsapp = st.text_input(
          "Número de WhatsApp",
          value=str(datos_previos.get("whatsapp", "")),
          placeholder="Ej. 987 654 321",
      )

  # ------------------------------------------
  # BLOQUE 6: ANÁLISIS DE COMPETENCIA
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">6. Competencia en Punto Especialista</div>',
        unsafe_allow_html=True,
    )

    farmacia_cercana_comp = st.text_input(
        "Nombre de la farmacia más cercana",
        value=str(datos_previos.get("farmacia_cercana_comp", "")),
        placeholder="Ej. Inkafarma / Botica Magistral frente a clínica",
    )

    col_c1, col_c2 = st.columns(2)
    with col_c1:
      marcas_competencia = st.text_input(
          "Marcas líderes exhibidas / recetadas",
          value=str(datos_previos.get("marcas_competencia", "")),
          placeholder="Ej. Eucerin UreaRepair, CeraVe, Bioderma",
      )
    with col_c2:
      rango_precios_comp = st.text_input(
          "Precio promedio / formato competencia",
          value=str(datos_previos.get("rango_precios_comp", "")),
          placeholder="Ej. S/ 85 - S/ 120 (250 ml / 400 ml)",
      )

  # ------------------------------------------
  # BLOQUE 7: CIERRE DEL DÍA
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">7. Cierre del Día</div>',
        unsafe_allow_html=True,
    )

    col_cd1, col_cd2, col_cd3 = st.columns(3)
    with col_cd1:
      cobertura = st.text_input(
          "Cobertura",
          placeholder="Ej. 8/10 médicos",
      )
    with col_cd2:
      sampling_cierre = st.text_input(
          "Sampling total",
          placeholder="Ej. 18 muestras",
      )
    with col_cd3:
      feedback_cierre = st.text_input(
          "Feedback del día",
          placeholder="Ej. 5 interesados altos",
      )

    observaciones = st.text_area(
        "Observación / Compromiso del médico",
        height=95,
        placeholder="Ej. Evaluará muestras de ALMA Urea 10% en pacientes con xerosis durante 7 días...",
    )

  # ------------------------------------------
  # BOTÓN GUARDAR
  # ------------------------------------------
  if st.button(
      "💾 GUARDAR FICHA DE REGISTRO",
      type="primary",
      use_container_width=True,
  ):
    objecion_final = (
        f"Otro: {otra_objecion_texto.strip()}"
        if objecion_sel == "Otro"
        else objecion_sel
    )

    if not visitadora.strip():
      st.warning("⚠️ Por favor ingresa el nombre de la visitadora médica.")
    elif not str(doctor_nombre).strip():
      st.warning("⚠️ Por favor ingresa o selecciona el nombre del doctor.")
    elif objecion_sel == "Otro" and not otra_objecion_texto.strip():
      st.warning("⚠️ Por favor escribe el detalle en 'Especifique la otra objeción'.")
    else:
      try:
        nueva_fila = {
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "visitadora": visitadora.strip(),
            "tipo_registro": modulo_medico,
            "doctor": str(doctor_nombre).strip(),
            "distrito": distrito,
            "tipo_establecimiento": tipo_establecimiento,
            "nombre_establecimiento": nombre_establecimiento.strip(),
            "horario_visita": horario_visita.strip(),
            "zona": zona,
            "especialidad": especialidad,
            "autoriza_grabar": autoriza_grabar,
            "accion_pitch": accion_pitch,
            "sampling_realizado": sampling_realizado,
            "cantidad_sampling": cantidad_sampling.strip(),
            "proxima_visita": str(proxima_visita),
            "hidratante_receta": hidratante_receta.strip(),
            "marca_actual": marca_actual.strip(),
            "nivel_interes": nivel_interes,
            "objecion": objecion_final,
            "farmacia_aliada": farmacia_aliada.strip(),
            "encargado_farmacia": encargado_farmacia.strip(),
            "stock_alma": stock_alma,
            "quiere_sell_in": quiere_sell_in,
            "horario_atencion": horario_atencion.strip(),
            "dias_atencion": dias_atencion.strip(),
            "whatsapp": whatsapp.strip(),
            "farmacia_cercana_comp": farmacia_cercana_comp.strip(),
            "marcas_competencia": marcas_competencia.strip(),
            "rango_precios_comp": rango_precios_comp.strip(),
            "cobertura": cobertura.strip(),
            "sampling_cierre": sampling_cierre.strip(),
            "feedback_cierre": feedback_cierre.strip(),
            "observaciones": observaciones.strip(),
        }
        guardar_visita_nube(nueva_fila)
        st.success(
            f"✅ Registro de **{doctor_nombre}** guardado correctamente en Laboratorio VENA."
        )
        st.rerun()
      except Exception as err_save:
        st.error(f"Error al guardar: {err_save}")

  st.markdown(
      """
      <div class="vena-footer-bar">
          Laboratorio VENA • ALMA Clinical Skincare • Sincronizado en la nube
      </div>
      """,
      unsafe_allow_html=True,
  )

# ==========================================
# PESTAÑA 2: CONSULTA DE RUTA Y MÉDICOS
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
    interes_alto = int(
        (df_ultimo["nivel_interes"].astype(str).str.strip() == "Alto").sum()
    )

    with st.container(border=True):
      st.markdown(
          '<div class="section-heading">Resumen de Cobertura</div>',
          unsafe_allow_html=True,
      )
      m1, m2, m3 = st.columns(3)
      m1.metric("Médicos", len(df_ultimo))
      m2.metric("Hoy / Vencidos", pendientes_hoy)
      m3.metric("Interés Alto", interes_alto)

      col_r1, col_r2 = st.columns(2)
      with col_r1:
        filtro_zona = st.selectbox(
            "Filtrar por Zona",
            options=["Todas las zonas"] + ZONAS_LIMA,
        )
      with col_r2:
        buscar_txt = st.text_input(
            "Buscar médico o distrito",
            placeholder="Ej. Miraflores, Mendoza...",
        )

    df_lista = df_ultimo.copy()
    if filtro_zona != "Todas las zonas":
      df_lista = df_lista[df_lista["zona"].astype(str).str.strip() == filtro_zona]

    if buscar_txt.strip():
      q = buscar_txt.strip().lower()
      df_lista = df_lista[
          df_lista["doctor"].astype(str).str.lower().str.contains(q, na=False)
          | df_lista["distrito"].astype(str).str.lower().str.contains(q, na=False)
          | df_lista["nombre_establecimiento"]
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
            f'<div class="section-heading">{med["doctor"]} • {med.get("especialidad", "")}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            f"🏥 {med.get('tipo_establecimiento', '')}: {med.get('nombre_establecimiento', '-')} • "
            f"📍 {med.get('distrito', '')} ({med.get('zona', '')})"
        )
        st.write(
            f"**Interés:** {med.get('nivel_interes', '')} | **Objeción:** {med.get('objecion', '')} | "
            f"📅 **Próx. visita:** `{str(med.get('proxima_visita', ''))[:10]}`"
        )
        if str(med.get("whatsapp", "")).strip():
          st.write(
              f"📱 **WhatsApp:** {med['whatsapp']} | 🕒 **Atención:** {med.get('dias_atencion', '')} ({med.get('horario_atencion', '')})"
          )
        if str(med.get("farmacia_aliada", "")).strip():
          st.write(
              f"💊 **Farmacia:** {med['farmacia_aliada']} (Stock ALMA: {med.get('stock_alma', '-')}, Sell-In: {med.get('quiere_sell_in', '-')})"
          )
        if str(med.get("observaciones", "")).strip():
          st.info(f"📝 {med['observaciones']}")
