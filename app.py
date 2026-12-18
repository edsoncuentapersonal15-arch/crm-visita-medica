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
    "correo_usuario",
    "tipo_registro",
    "doctor",
    "distrito",
    "tipo_establecimiento",
    "nombre_establecimiento",
    "horario_visita",
    "zona",
    "especialidad",
    "autoriza_grabar",
    "desea_capacitacion",
    "fecha_capacitacion",
    "hora_capacitacion",
    "break_capacitacion",
    "capacidad_auditorio",
    "lugar_capacitacion",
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

COLUMNAS_INVENTARIO = [
    "fecha_registro",
    "fecha_movimiento",
    "visitadora",
    "correo_usuario",
    "tipo_producto",
    "nombre_producto",
    "cantidad",
    "tipo_movimiento",
    "observaciones",
]

TIPOS_PRODUCTO_INVENTARIO = [
    "muestra",
    "ficha tecnica",
    "targeta ALMA",
    "bolsas ALMA",
    "lapiceros",
    "folletos / brochures",
    "banners / afiches",
    "otro merch",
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


@st.cache_data(ttl=15, show_spinner="Cargando base de datos...")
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

  usuarios = data.get("usuarios", [])
  df_usuarios = (
      pd.DataFrame(usuarios)
      if usuarios
      else pd.DataFrame(columns=["correo", "contraseña", "nombre"])
  )

  movimientos = data.get("inventario", data.get("movimientos", []))
  if not movimientos:
    df_inv = pd.DataFrame(columns=COLUMNAS_INVENTARIO)
  else:
    df_inv = pd.DataFrame(movimientos)
    for col in COLUMNAS_INVENTARIO:
      if col not in df_inv.columns:
        df_inv[col] = ""
    df_inv = df_inv[COLUMNAS_INVENTARIO]

  return df, df_usuarios, df_inv


def construir_resumen_correo(fila_dict):
  lineas = [
      "RESUMEN DE FICHA DE REGISTRO DE CAMPO - LABORATORIO VENA",
      "=" * 55,
      f"Fecha de registro: {fila_dict.get('fecha_registro', '')}",
      (
          f"Usuario / Visitadora: {fila_dict.get('visitadora', '')} "
          f"({fila_dict.get('correo_usuario', '')})"
      ),
      f"Tipo de registro: {fila_dict.get('tipo_registro', '')}",
      (
          f"Doctor: {fila_dict.get('doctor', '')} | "
          f"Especialidad: {fila_dict.get('especialidad', '')}"
      ),
      (
          f"Establecimiento: {fila_dict.get('tipo_establecimiento', '')} - "
          f"{fila_dict.get('nombre_establecimiento', '')}"
      ),
      (
          f"Distrito / Zona: {fila_dict.get('distrito', '')} / "
          f"{fila_dict.get('zona', '')}"
      ),
      (
          f"Horario de visita: {fila_dict.get('horario_visita', '')} | "
          f"Autoriza grabar: {fila_dict.get('autoriza_grabar', '')}"
      ),
      (
          f"Desea capacitación: {fila_dict.get('desea_capacitacion', '')} | "
          f"Fecha: {fila_dict.get('fecha_capacitacion', '')} | "
          f"Hora: {fila_dict.get('hora_capacitacion', '')}"
      ),
      (
          f"Break (compartir): {fila_dict.get('break_capacitacion', '')} | "
          f"Capacidad auditorio: {fila_dict.get('capacidad_auditorio', '')} | "
          f"Lugar: {fila_dict.get('lugar_capacitacion', '')}"
      ),
      "-" * 55,
      "PITCH Y SAMPLING:",
      f"Acciones: {fila_dict.get('accion_pitch', '')}",
      (
          f"Sampling realizado: {fila_dict.get('sampling_realizado', '')} | "
          f"Cantidad: {fila_dict.get('cantidad_sampling', '')}"
      ),
      f"Próxima visita: {fila_dict.get('proxima_visita', '')}",
      "-" * 55,
      "FEEDBACK DEL MÉDICO:",
      f"Hidratante que receta: {fila_dict.get('hidratante_receta', '')}",
      f"Marca actual: {fila_dict.get('marca_actual', '')}",
      (
          f"Nivel de interés: {fila_dict.get('nivel_interes', '')} | "
          f"Objeción: {fila_dict.get('objecion', '')}"
      ),
      "-" * 55,
      "FARMACIA ALIADA Y CONTACTOS:",
      (
          f"Farmacia cercana: {fila_dict.get('farmacia_aliada', '')} | "
          f"Encargado: {fila_dict.get('encargado_farmacia', '')}"
      ),
      (
          f"Stock ALMA: {fila_dict.get('stock_alma', '')} | "
          f"Quiere Sell-In: {fila_dict.get('quiere_sell_in', '')}"
      ),
      (
          f"Horario atención: {fila_dict.get('horario_atencion', '')} | "
          f"Días: {fila_dict.get('dias_atencion', '')} | "
          f"WhatsApp: {fila_dict.get('whatsapp', '')}"
      ),
      "-" * 55,
      "COMPETENCIA Y CIERRE DEL DÍA:",
      (
          "Farmacia más cercana (comp.): "
          f"{fila_dict.get('farmacia_cercana_comp', '')}"
      ),
      (
          f"Marcas competencia: {fila_dict.get('marcas_competencia', '')} | "
          f"Rango precios: {fila_dict.get('rango_precios_comp', '')}"
      ),
      (
          f"Cobertura: {fila_dict.get('cobertura', '')} | "
          f"Sampling cierre: {fila_dict.get('sampling_cierre', '')}"
      ),
      f"Observaciones / Compromiso: {fila_dict.get('observaciones', '')}",
  ]
  return "\n".join(lineas)


def guardar_visita_nube(
    fila_dict, correo_destino, resumen_texto, movimientos_descuento=None
):
  payload = dict(fila_dict)
  payload["destinatario_correo"] = correo_destino
  payload["asunto_correo"] = (
      f"Resumen Ficha de Campo: {fila_dict.get('doctor', '')} "
      f"({fila_dict.get('fecha_registro', '')})"
  )
  payload["cuerpo_correo"] = resumen_texto
  if movimientos_descuento:
    payload["movimientos_inventario"] = movimientos_descuento

  resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=15)
  resp.raise_for_status()
  resultado = resp.json()
  if resultado.get("status") != "ok":
    raise RuntimeError(resultado.get("mensaje", "Error desconocido al guardar"))
  obtener_datos_nube.clear()


def guardar_movimiento_inventario_nube(movimiento_dict):
  payload = {
      "pestana_destino": "Inventario",
      "movimiento_inventario": movimiento_dict,
  }
  resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=15)
  resp.raise_for_status()
  resultado = resp.json()
  if resultado.get("status") != "ok":
    raise RuntimeError(resultado.get("mensaje", "Error desconocido al guardar"))
  obtener_datos_nube.clear()


def extraer_cantidad_numerica(texto_cantidad):
  if texto_cantidad is None:
    return 0.0
  limpio = str(texto_cantidad).strip()
  if not limpio:
    return 0.0
  digitos = ""
  punto_usado = False
  for ch in limpio:
    if ch.isdigit():
      digitos += ch
    elif ch in [".", ","] and not punto_usado and digitos:
      digitos += "."
      punto_usado = True
    elif digitos:
      break
  try:
    return float(digitos) if digitos else 0.0
  except ValueError:
    return 0.0


def descontar_automatico_inventarios(
    fecha_reg,
    visitadora_nom,
    correo_usr,
    doctor_nom,
    sampling_realizado_txt,
    producto_sampling_txt,
    cantidad_sampling_txt,
    merch_entregado_bool,
    tipo_merch_txt,
    cantidad_merch_txt,
):
  descuentos = []
  cant_samp = extraer_cantidad_numerica(cantidad_sampling_txt)
  if sampling_realizado_txt == "Sí" and cant_samp > 0:
    descuentos.append({
        "fecha_registro": fecha_reg,
        "fecha_movimiento": str(date.today()),
        "visitadora": visitadora_nom,
        "correo_usuario": correo_usr,
        "tipo_producto": "muestra",
        "nombre_producto": str(producto_sampling_txt or "").strip()
        or "Muestra ALMA",
        "cantidad": cant_samp,
        "tipo_movimiento": "SALIDA",
        "observaciones": f"Entrega en visita a {doctor_nom}".strip(),
    })

  cant_merch = extraer_cantidad_numerica(cantidad_merch_txt)
  if merch_entregado_bool and str(tipo_merch_txt or "").strip() and cant_merch > 0:
    descuentos.append({
        "fecha_registro": fecha_reg,
        "fecha_movimiento": str(date.today()),
        "visitadora": visitadora_nom,
        "correo_usuario": correo_usr,
        "tipo_producto": str(tipo_merch_txt).strip(),
        "nombre_producto": "",
        "cantidad": cant_merch,
        "tipo_movimiento": "SALIDA",
        "observaciones": f"Merch entregado en visita a {doctor_nom}".strip(),
    })

  return descuentos


def construir_cuadro_reporte_stock(df_inv_usuario):
  if df_inv_usuario.empty:
    return pd.DataFrame(
        columns=["Registro", "Entregadas", "Stock", "Faltan pedir"]
    )

  filas_resumen = []
  df_tmp = df_inv_usuario.copy()
  df_tmp["tipo_prod_norm"] = (
      df_tmp["tipo_producto"].astype(str).str.strip().str.lower()
  )
  df_tmp["nombre_prod_norm"] = df_tmp["nombre_producto"].astype(str).str.strip()
  df_tmp["mov_norm"] = (
      df_tmp["tipo_movimiento"].astype(str).str.strip().str.upper()
  )
  df_tmp["cant_num"] = pd.to_numeric(df_tmp["cantidad"], errors="coerce").fillna(
      0.0
  )

  for (t_prod, n_prod), grupo in df_tmp.groupby(
      ["tipo_prod_norm", "nombre_prod_norm"], dropna=False
  ):
    entradas = grupo[grupo["mov_norm"] == "ENTRADA"]["cant_num"].sum()
    entregadas = grupo[grupo["mov_norm"] == "SALIDA"]["cant_num"].sum()
    stock_actual = entradas - entregadas
    faltan_pedir = max(0.0, entregadas - entradas)

    if t_prod == "muestra":
      etiqueta = (
          f"{n_prod} ({t_prod})" if n_prod else f"Muestra sin nombre ({t_prod})"
      )
    elif t_prod == "otro merch":
      etiqueta = f"{n_prod} ({t_prod})" if n_prod else t_prod
    else:
      etiqueta = t_prod

    filas_resumen.append({
        "Registro": etiqueta,
        "Entregadas": round(entregadas, 2),
        "Stock": round(stock_actual, 2),
        "Faltan pedir": round(faltan_pedir, 2),
    })

  return pd.DataFrame(filas_resumen)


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
  df_visitas, df_usuarios, df_inventario = obtener_datos_nube()
except Exception as err:
  st.error(f"No se pudo conectar con Google Sheets: {err}")
  st.info(
      "Verifica que la URL en Secrets termine en '/exec' y tenga acceso para"
      " 'Cualquier persona'."
  )
  st.stop()

# ==========================================
# INICIO DE SESIÓN CON HOJA DE USUARIOS
# ==========================================
if "usuario_logueado" not in st.session_state:
  st.session_state["usuario_logueado"] = None

if not st.session_state["usuario_logueado"]:
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">Inicio de Sesión de Usuario</div>',
        unsafe_allow_html=True,
    )
    correo_login = st.text_input(
        "Correo electrónico",
        placeholder="visitadora@laboratoriovenaperu.com",
    )
    password_login = st.text_input(
        "Contraseña",
        type="password",
        placeholder="Ingrese su contraseña",
    )
    if st.button("🔐 Ingresar", type="primary", use_container_width=True):
      correo_limpio = correo_login.strip().lower()
      pass_limpia = password_login.strip()

      if df_usuarios.empty:
        st.error(
            "No se encontraron usuarios en la pestaña 'Usuarios' de Google"
            " Sheets."
        )
      else:
        coincidencias = df_usuarios[
            (
                df_usuarios["correo"].astype(str).str.strip().str.lower()
                == correo_limpio
            )
            & (df_usuarios["contraseña"].astype(str).str.strip() == pass_limpia)
        ]
        if not coincidencias.empty:
          fila_usr = coincidencias.iloc[0].to_dict()
          nombre_usr = str(fila_usr.get("nombre", "")).strip() or str(
              fila_usr.get("correo", "")
          ).strip()
          st.session_state["usuario_logueado"] = {
              "correo": str(fila_usr.get("correo", "")).strip(),
              "nombre": nombre_usr,
          }
          st.rerun()
        else:
          st.error("Correo o contraseña incorrectos.")
  st.stop()

usuario_actual = st.session_state["usuario_logueado"]
correo_usuario_activo = usuario_actual["correo"]
nombre_usuario_activo = usuario_actual["nombre"]

col_usr_info, col_usr_salir = st.columns([1.5, 0.5])
with col_usr_info:
  st.caption(
      f"👤 Sesión activa: **{nombre_usuario_activo}**"
      f" ({correo_usuario_activo})"
  )
with col_usr_salir:
  if st.button("Cerrar sesión", use_container_width=True):
    st.session_state["usuario_logueado"] = None
    st.rerun()

if "form_reset_id" not in st.session_state:
  st.session_state["form_reset_id"] = 0

if "inv_reset_id" not in st.session_state:
  st.session_state["inv_reset_id"] = 0

if (
    "registro_guardado_msg" in st.session_state
    and st.session_state["registro_guardado_msg"]
):
  st.success(st.session_state["registro_guardado_msg"])
  st.session_state["registro_guardado_msg"] = ""

rid = st.session_state["form_reset_id"]
irid = st.session_state["inv_reset_id"]

tab_registro, tab_ruta, tab_inventario, tab_reporte_stock = st.tabs([
    "📝 Ficha de Campo",
    "🎯 Ruta y Médicos",
    "📦 Registro de inventario",
    "📊 Reporte de stock",
])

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
        "Visitadora Médica",
        value=nombre_usuario_activo,
        placeholder="Nombre de la visitadora",
        key=f"visitadora_{rid}",
    )

    modulo_medico = st.radio(
        "Seleccione el módulo de atención:",
        options=[
            "➕ Registrar Nuevo Doctor",
            "🔍 Consultar Doctor Registrado",
        ],
        horizontal=True,
        key=f"modulo_medico_{rid}",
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
            "Nombre del Doctor",
            placeholder="Ej. Dr. Carlos Mendoza",
            key=f"doctor_nombre_texto_alt_{rid}",
        )
      else:
        doctor_nombre = st.selectbox(
            "Buscar / Seleccionar Doctor Registrado",
            options=medicos_existentes,
            key=f"doctor_nombre_sel_{rid}",
        )
        historial_doc = df_visitas[
            df_visitas["doctor"].astype(str).str.strip() == doctor_nombre
        ]
        if not historial_doc.empty:
          datos_previos = historial_doc.iloc[-1].to_dict()
          st.info(
              "📋 **Última visita:**"
              f" {str(datos_previos.get('fecha_registro', ''))[:10]} |"
              f" **Especialidad:** {datos_previos.get('especialidad', '-')} |"
              f" **Distrito:** {datos_previos.get('distrito', '-')} |"
              f" **Interés:** {datos_previos.get('nivel_interes', '-')}"
          )
    else:
      doctor_nombre = st.text_input(
          "Nombre del Doctor",
          placeholder="Ej. Dr. Carlos Mendoza",
          key=f"doctor_nombre_nuevo_{rid}",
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
          "Distrito (Lima)",
          options=DISTRITOS_LIMA,
          index=idx_distrito,
          key=f"distrito_{rid}",
      )
    with col_m2:
      tipos_estab = ["Clínica", "Hospital", "Consultorio"]
      estab_previo = str(datos_previos.get("tipo_establecimiento", "")).strip()
      idx_estab = (
          tipos_estab.index(estab_previo) if estab_previo in tipos_estab else 0
      )
      tipo_establecimiento = st.selectbox(
          "Tipo de Establecimiento",
          options=tipos_estab,
          index=idx_estab,
          key=f"tipo_establecimiento_{rid}",
      )

    col_m3, col_m4 = st.columns(2)
    with col_m3:
      nombre_establecimiento = st.text_input(
          "Nombre de Clínica / Hospital / Consultorio",
          value=str(datos_previos.get("nombre_establecimiento", "")),
          placeholder="Ej. Clínica Anglo Americana - Cons. 402",
          key=f"nombre_establecimiento_{rid}",
      )
    with col_m4:
      horario_visita = st.text_input(
          "Horario de Visita",
          value=str(datos_previos.get("horario_visita", "")),
          placeholder="Ej. 10:30 a.m. - 11:30 a.m.",
          key=f"horario_visita_{rid}",
      )

    col_m5, col_m6, col_m7 = st.columns(3)
    with col_m5:
      zona_previa = str(datos_previos.get("zona", "")).strip()
      idx_zona = (
          ZONAS_LIMA.index(zona_previa) if zona_previa in ZONAS_LIMA else 0
      )
      zona = st.selectbox(
          "Zona",
          options=ZONAS_LIMA,
          index=idx_zona,
          key=f"zona_{rid}",
      )
    with col_m6:
      esp_previa = str(datos_previos.get("especialidad", "")).strip()
      idx_esp = (
          ESPECIALIDADES.index(esp_previa)
          if esp_previa in ESPECIALIDADES
          else 0
      )
      especialidad = st.selectbox(
          "Especialidad",
          options=ESPECIALIDADES,
          index=idx_esp,
          key=f"especialidad_{rid}",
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
          "¿Autoriza grabar en su local?",
          options=opciones_grabar,
          index=idx_grabar,
          key=f"autoriza_grabar_{rid}",
      )

    desea_capacitacion = st.selectbox(
        "¿Desea capacitación?",
        options=["No", "Sí"],
        key=f"desea_capacitacion_{rid}",
    )

    fecha_capacitacion_str = ""
    hora_capacitacion = ""
    break_capacitacion = ""
    capacidad_auditorio = ""
    lugar_capacitacion = ""

    if desea_capacitacion == "Sí":
      col_cap1, col_cap2 = st.columns(2)
      with col_cap1:
        fecha_cap_val = st.date_input(
            "Fecha de la capacitación",
            value=date.today() + timedelta(days=7),
            key=f"fecha_cap_{rid}",
        )
        fecha_capacitacion_str = str(fecha_cap_val)
      with col_cap2:
        hora_capacitacion = st.text_input(
            "Hora de la capacitación",
            placeholder="Ej. 04:00 p.m.",
            key=f"hora_cap_{rid}",
        )

      col_cap3, col_cap4 = st.columns(2)
      with col_cap3:
        break_capacitacion = st.text_input(
            "¿Desea algún break (compartir)?",
            placeholder="Ej. Sí, coffee break / bocaditos",
            key=f"break_cap_{rid}",
        )
      with col_cap4:
        capacidad_auditorio = st.text_input(
            "Capacidad del auditorio",
            placeholder="Ej. 25 personas",
            key=f"capacidad_aud_{rid}",
        )

      lugar_capacitacion = st.text_input(
          "Lugar de la capacitación",
          placeholder="Ej. Auditorio Clínica / Consultorio",
          key=f"lugar_cap_{rid}",
      )

  # ------------------------------------------
  # BLOQUE 2: PITCH Y SAMPLING
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">2. Pitch y Sampling</div>',
        unsafe_allow_html=True,
    )

    for key_btn in [
        "btn_sel_pitch",
        "btn_sel_sampling",
        "btn_sel_folleto",
    ]:
      if key_btn not in st.session_state:
        st.session_state[key_btn] = False

    st.caption("Seleccione una, varias o todas las acciones realizadas:")
    b_col1, b_col2, b_col3 = st.columns(3)
    with b_col1:
      label_pitch = (
          "✅ Pitch realizado"
          if st.session_state["btn_sel_pitch"]
          else "Pitch realizado"
      )
      if st.button(
          label_pitch, key=f"toggle_pitch_{rid}", use_container_width=True
      ):
        st.session_state["btn_sel_pitch"] = not st.session_state["btn_sel_pitch"]
        st.rerun()

    with b_col2:
      label_sampling = (
          "✅ Sampling entregado"
          if st.session_state["btn_sel_sampling"]
          else "Sampling entregado"
      )
      if st.button(
          label_sampling, key=f"toggle_sampling_{rid}", use_container_width=True
      ):
        st.session_state["btn_sel_sampling"] = not st.session_state[
            "btn_sel_sampling"
        ]
        st.rerun()

    with b_col3:
      label_merch = (
          "✅ Merch entregado"
          if st.session_state["btn_sel_folleto"]
          else "Merch entregado"
      )
      if st.button(
          label_merch, key=f"toggle_folleto_{rid}", use_container_width=True
      ):
        st.session_state["btn_sel_folleto"] = not st.session_state[
            "btn_sel_folleto"
        ]
        st.rerun()

    acciones_marcadas = []
    if st.session_state["btn_sel_pitch"]:
      acciones_marcadas.append("Pitch realizado")
    if st.session_state["btn_sel_sampling"]:
      acciones_marcadas.append("Sampling entregado")
    if st.session_state["btn_sel_folleto"]:
      acciones_marcadas.append("Merch entregado")

    accion_pitch = ", ".join(acciones_marcadas)

    productos_sampling_inv = (
        sorted(
            [
                str(p).strip()
                for p in df_inventario[
                    df_inventario["tipo_producto"]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    == "muestra"
                ]["nombre_producto"]
                .dropna()
                .unique()
                if str(p).strip()
            ]
        )
        if not df_inventario.empty
        else []
    )

    tipos_merch_inv = (
        sorted(
            [
                str(t).strip()
                for t in df_inventario["tipo_producto"].dropna().unique()
                if str(t).strip() and str(t).strip().lower() != "muestra"
            ]
        )
        if not df_inventario.empty
        else []
    )

    sampling_realizado = "Sí" if st.session_state["btn_sel_sampling"] else "No"
    producto_sampling_sel = ""
    cantidad_sampling_num = 0.0

    if st.session_state["btn_sel_sampling"]:
      col_s1, col_s2 = st.columns(2)
      with col_s1:
        if productos_sampling_inv:
          producto_sampling_sel = st.selectbox(
              "Producto de sampling (Inventario)",
              options=productos_sampling_inv,
              key=f"producto_sampling_sel_{rid}",
          )
        else:
          st.warning("No hay muestras registradas en Inventario.")
          producto_sampling_sel = st.text_input(
              "Nombre de muestra",
              placeholder="Ej. ALMA Urea 10%",
              key=f"producto_sampling_txt_{rid}",
          )
      with col_s2:
        cantidad_sampling_num = st.number_input(
            "Cantidad entregada de sampling",
            min_value=0.0,
            step=1.0,
            value=0.0,
            key=f"cantidad_sampling_num_{rid}",
        )

    cantidad_sampling = (
        f"{cantidad_sampling_num:g} - {producto_sampling_sel}".strip(" -")
        if st.session_state["btn_sel_sampling"]
        else ""
    )

    tipo_merch_sel = ""
    cantidad_merch_num = 0.0

    if st.session_state["btn_sel_folleto"]:
      col_me1, col_me2 = st.columns(2)
      with col_me1:
        if tipos_merch_inv:
          tipo_merch_sel = st.selectbox(
              "Tipo de merch (Inventario)",
              options=tipos_merch_inv,
              key=f"tipo_merch_sel_{rid}",
          )
        else:
          st.warning("No hay tipos de merch registrados en Inventario.")
          tipo_merch_sel = st.text_input(
              "Tipo de merch",
              placeholder="Ej. folletos / brochures",
              key=f"tipo_merch_txt_{rid}",
          )
      with col_me2:
        cantidad_merch_num = st.number_input(
            "Cantidad entregada de merch",
            min_value=0.0,
            step=1.0,
            value=0.0,
            key=f"cantidad_merch_num_{rid}",
        )

    proxima_visita = st.date_input(
        "Fecha de próxima visita",
        value=date.today() + timedelta(days=7),
        key=f"proxima_visita_{rid}",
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
          key=f"hidratante_receta_{rid}",
      )
    with col_f2:
      marca_actual = st.text_input(
          "¿Qué marca usa actualmente?",
          value=str(datos_previos.get("marca_actual", "")),
          placeholder="Ej. Eucerin, Cetaphil, ISDIN, La Roche...",
          key=f"marca_actual_{rid}",
      )

    col_f3, col_f4 = st.columns(2)
    with col_f3:
      nivel_interes = st.selectbox(
          "Nivel de interés",
          options=["Alto", "Medio", "Bajo"],
          key=f"nivel_interes_{rid}",
      )
    with col_f4:
      objecion_sel = st.selectbox(
          "Objeción principal",
          options=[
              "Precio",
              "No lo conoce",
              "Ya usa otra marca",
              "No hay en farmacia",
              "Sin objeción",
              "Otro",
          ],
          key=f"objecion_sel_{rid}",
      )

    otra_objecion_texto = ""
    if objecion_sel == "Otro":
      otra_objecion_texto = st.text_input(
          "Especifique la otra objeción",
          placeholder="Escriba aquí el detalle de la objeción...",
          key=f"otra_objecion_{rid}",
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
          key=f"farmacia_aliada_{rid}",
      )
    with col_fa2:
      encargado_farmacia = st.text_input(
          "Encargado de la farmacia",
          value=str(datos_previos.get("encargado_farmacia", "")),
          placeholder="Nombre del químico o encargado",
          key=f"encargado_farmacia_{rid}",
      )

    col_fa3, col_fa4 = st.columns(2)
    with col_fa3:
      stock_alma = st.selectbox(
          "¿Tiene ALMA en stock?",
          options=["No", "Sí", "No sabe"],
          key=f"stock_alma_{rid}",
      )
    with col_fa4:
      quiere_sell_in = st.selectbox(
          "¿Quiere Sell-In?",
          options=["Sí", "No"],
          key=f"quiere_sell_in_{rid}",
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
          key=f"horario_atencion_{rid}",
      )
    with col_h2:
      dias_atencion = st.text_input(
          "Días de atención",
          value=str(datos_previos.get("dias_atencion", "")),
          placeholder="Ej. Lunes, Miércoles y Viernes",
          key=f"dias_atencion_{rid}",
      )
    with col_h3:
      whatsapp = st.text_input(
          "Número de WhatsApp",
          value=str(datos_previos.get("whatsapp", "")),
          placeholder="Ej. 987 654 321",
          key=f"whatsapp_{rid}",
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
        key=f"farmacia_cercana_comp_{rid}",
    )

    col_c1, col_c2 = st.columns(2)
    with col_c1:
      marcas_competencia = st.text_input(
          "Marcas líderes exhibidas / recetadas",
          value=str(datos_previos.get("marcas_competencia", "")),
          placeholder="Ej. Eucerin UreaRepair, CeraVe, Bioderma",
          key=f"marcas_competencia_{rid}",
      )
    with col_c2:
      rango_precios_comp = st.text_input(
          "Precio promedio / formato competencia",
          value=str(datos_previos.get("rango_precios_comp", "")),
          placeholder="Ej. S/ 85 - S/ 120 (250 ml / 400 ml)",
          key=f"rango_precios_comp_{rid}",
      )

  # ------------------------------------------
  # BLOQUE 7: CIERRE DEL DÍA
  # ------------------------------------------
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">7. Cierre del Día</div>',
        unsafe_allow_html=True,
    )

    for key_cierre in ["btn_cierre_cobertura", "btn_cierre_sampling"]:
      if key_cierre not in st.session_state:
        st.session_state[key_cierre] = False

    st.caption("Marque los indicadores cumplidos en el cierre:")
    col_cd1, col_cd2 = st.columns(2)
    with col_cd1:
      label_cob = (
          "✅ Cobertura"
          if st.session_state["btn_cierre_cobertura"]
          else "Cobertura"
      )
      if st.button(
          label_cob, key=f"toggle_cierre_cob_{rid}", use_container_width=True
      ):
        st.session_state["btn_cierre_cobertura"] = not st.session_state[
            "btn_cierre_cobertura"
        ]
        st.rerun()

    with col_cd2:
      label_samp_cierre = (
          "✅ Sampling"
          if st.session_state["btn_cierre_sampling"]
          else "Sampling"
      )
      if st.button(
          label_samp_cierre,
          key=f"toggle_cierre_samp_{rid}",
          use_container_width=True,
      ):
        st.session_state["btn_cierre_sampling"] = not st.session_state[
            "btn_cierre_sampling"
        ]
        st.rerun()

    cobertura_valor = 1 if st.session_state["btn_cierre_cobertura"] else 0
    sampling_cierre_valor = 1 if st.session_state["btn_cierre_sampling"] else 0

    observaciones = st.text_area(
        "Observación / Compromiso del médico",
        height=95,
        placeholder=(
            "Ej. Evaluará muestras de ALMA Urea 10% en pacientes con xerosis"
            " durante 7 días..."
        ),
        key=f"observaciones_{rid}",
    )

  # ------------------------------------------
  # BOTÓN GUARDAR
  # ------------------------------------------
  if st.button(
      "💾 GUARDAR FICHA DE REGISTRO",
      type="primary",
      use_container_width=True,
  ):
    if objecion_sel == "Otro":
      objecion_final = (
          f"Otro: {otra_objecion_texto.strip()}"
          if otra_objecion_texto.strip()
          else "Otro"
      )
    else:
      objecion_final = objecion_sel

    try:
      fecha_reg_actual = datetime.now().strftime("%Y-%m-%d %H:%M")
      visitadora_limpia = visitadora.strip() or nombre_usuario_activo
      doctor_limpio = str(doctor_nombre).strip()

      nueva_fila = {
          "fecha_registro": fecha_reg_actual,
          "visitadora": visitadora_limpia,
          "correo_usuario": correo_usuario_activo,
          "tipo_registro": modulo_medico,
          "doctor": doctor_limpio,
          "distrito": distrito,
          "tipo_establecimiento": tipo_establecimiento,
          "nombre_establecimiento": nombre_establecimiento.strip(),
          "horario_visita": horario_visita.strip(),
          "zona": zona,
          "especialidad": especialidad,
          "autoriza_grabar": autoriza_grabar,
          "desea_capacitacion": desea_capacitacion,
          "fecha_capacitacion": fecha_capacitacion_str,
          "hora_capacitacion": hora_capacitacion.strip(),
          "break_capacitacion": break_capacitacion.strip(),
          "capacidad_auditorio": capacidad_auditorio.strip(),
          "lugar_capacitacion": lugar_capacitacion.strip(),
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
          "cobertura": cobertura_valor,
          "sampling_cierre": sampling_cierre_valor,
          "feedback_cierre": "",
          "observaciones": observaciones.strip(),
      }
      movimientos_descuento = descontar_automatico_inventarios(
          fecha_reg=fecha_reg_actual,
          visitadora_nom=visitadora_limpia,
          correo_usr=correo_usuario_activo,
          doctor_nom=doctor_limpio,
          sampling_realizado_txt=sampling_realizado,
          producto_sampling_txt=producto_sampling_sel,
          cantidad_sampling_txt=str(cantidad_sampling_num),
          merch_entregado_bool=st.session_state["btn_sel_folleto"],
          tipo_merch_txt=tipo_merch_sel,
          cantidad_merch_txt=str(cantidad_merch_num),
      )
      resumen_txt = construir_resumen_correo(nueva_fila)
      guardar_visita_nube(
          nueva_fila,
          correo_usuario_activo,
          resumen_txt,
          movimientos_descuento=movimientos_descuento,
      )

      # Reiniciar todos los botones y campos del formulario para el siguiente registro
      st.session_state["btn_sel_pitch"] = False
      st.session_state["btn_sel_sampling"] = False
      st.session_state["btn_sel_folleto"] = False
      st.session_state["btn_cierre_cobertura"] = False
      st.session_state["btn_cierre_sampling"] = False
      st.session_state["form_reset_id"] += 1
      st.session_state["registro_guardado_msg"] = (
          "✅ Registro guardado, formulario limpiado y resumen enviado a"
          f" **{correo_usuario_activo}**."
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
      df_lista = df_lista[
          df_lista["zona"].astype(str).str.strip() == filtro_zona
      ]

    if buscar_txt.strip():
      q = buscar_txt.strip().lower()
      df_lista = df_lista[
          df_lista["doctor"].astype(str).str.lower().str.contains(q, na=False)
          | df_lista["distrito"]
          .astype(str)
          .str.lower()
          .str.contains(q, na=False)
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
            f'<div class="section-heading">{med["doctor"]} •'
            f' {med.get("especialidad", "")}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            f"🏥 {med.get('tipo_establecimiento', '')}:"
            f" {med.get('nombre_establecimiento', '-')} • 📍"
            f" {med.get('distrito', '')} ({med.get('zona', '')})"
        )
        st.write(
            f"**Interés:** {med.get('nivel_interes', '')} | **Objeción:**"
            f" {med.get('objecion', '')} | 📅 **Próx. visita:**"
            f" `{str(med.get('proxima_visita', ''))[:10]}`"
        )
        if str(med.get("whatsapp", "")).strip():
          st.write(
              f"📱 **WhatsApp:** {med['whatsapp']} | 🕒 **Atención:**"
              f" {med.get('dias_atencion', '')}"
              f" ({med.get('horario_atencion', '')})"
          )
        if str(med.get("farmacia_aliada", "")).strip():
          st.write(
              f"💊 **Farmacia:** {med['farmacia_aliada']} (Stock ALMA:"
              f" {med.get('stock_alma', '-')}, Sell-In:"
              f" {med.get('quiere_sell_in', '-')})"
          )
        if str(med.get("observaciones", "")).strip():
          st.info(f"📝 {med['observaciones']}")

# ==========================================
# PESTAÑA 3: REGISTRO DE INVENTARIO
# ==========================================
with tab_inventario:
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">registro de inventario</div>',
        unsafe_allow_html=True,
    )

    fecha_inv = st.date_input(
        "Fecha",
        value=date.today(),
        key=f"fecha_inv_{irid}",
    )

    st.text_input(
        "Usuario logueado",
        value=nombre_usuario_activo,
        disabled=True,
        key=f"usuario_inv_fijo_{irid}",
    )

    tipo_producto_inv = st.selectbox(
        "Tipo de producto",
        options=TIPOS_PRODUCTO_INVENTARIO,
        key=f"tipo_producto_inv_{irid}",
    )

    nombre_producto_inv = ""
    cantidad_inv = 0.0

    if tipo_producto_inv == "muestra":
      nombre_producto_inv = st.text_input(
          "Nombre del producto",
          placeholder="Ej. ALMA Urea 10%",
          key=f"nombre_muestra_inv_{irid}",
      )
      cantidad_inv = st.number_input(
          "Cantidad de muestras",
          min_value=0.0,
          step=1.0,
          value=0.0,
          key=f"cant_muestra_inv_{irid}",
      )
    elif tipo_producto_inv == "otro merch":
      nombre_producto_inv = st.text_input(
          "¿Qué merch se está registrando?",
          placeholder="Especifique el artículo de merch...",
          key=f"nombre_otro_merch_inv_{irid}",
      )
      cantidad_inv = st.number_input(
          "Cantidad",
          min_value=0.0,
          step=1.0,
          value=0.0,
          key=f"cant_otro_merch_inv_{irid}",
      )
    else:
      cantidad_inv = st.number_input(
          "Cantidad",
          min_value=0.0,
          step=1.0,
          value=0.0,
          key=f"cant_general_inv_{irid}",
      )

    observacion_inv = st.text_area(
        "Observación del registro",
        height=90,
        placeholder="Escriba alguna observación del registro...",
        key=f"obs_inv_{irid}",
    )

    if st.button(
        "💾 Guardar inventario",
        type="primary",
        use_container_width=True,
        key=f"btn_guardar_inv_{irid}",
    ):
      try:
        movimiento_nuevo = {
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "fecha_movimiento": str(fecha_inv),
            "visitadora": nombre_usuario_activo,
            "correo_usuario": correo_usuario_activo,
            "tipo_producto": tipo_producto_inv,
            "nombre_producto": nombre_producto_inv.strip(),
            "cantidad": float(cantidad_inv),
            "tipo_movimiento": "ENTRADA",
            "observaciones": observacion_inv.strip(),
        }
        guardar_movimiento_inventario_nube(movimiento_nuevo)
        st.session_state["inv_reset_id"] += 1
        st.session_state["registro_guardado_msg"] = (
            "✅ Inventario registrado correctamente para"
            f" **{nombre_usuario_activo}**."
        )
        st.rerun()
      except Exception as err_inv:
        st.error(f"Error al guardar inventario: {err_inv}")

# ==========================================
# PESTAÑA 4: REPORTE DE STOCK
# ==========================================
with tab_reporte_stock:
  with st.container(border=True):
    st.markdown(
        '<div class="section-heading">reporte de stock</div>',
        unsafe_allow_html=True,
    )
    st.write(f"**Fecha:** `{date.today().strftime('%Y-%m-%d')}`")
    st.write(f"**Usuario:** **{nombre_usuario_activo}**")

    if df_inventario.empty:
      df_inv_usr = pd.DataFrame(columns=COLUMNAS_INVENTARIO)
    else:
      mask_correo = (
          df_inventario["correo_usuario"].astype(str).str.strip().str.lower()
          == correo_usuario_activo.strip().lower()
      )
      mask_nombre = (
          df_inventario["visitadora"].astype(str).str.strip().str.lower()
          == nombre_usuario_activo.strip().lower()
      )
      df_inv_usr = df_inventario[mask_correo | mask_nombre].copy()

    df_cuadro = construir_cuadro_reporte_stock(df_inv_usr)

    if df_cuadro.empty:
      st.info("No hay registros de inventario para este usuario.")
    else:
      st.dataframe(
          df_cuadro,
          use_container_width=True,
          hide_index=True,
      )
