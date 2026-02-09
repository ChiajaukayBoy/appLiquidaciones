import streamlit as st
import pandas as pd
from datetime import datetime
import io

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Sistema de Liquidaciones - Flujo de Aprobaciones", page_icon="📑", layout="wide")

# --- INICIALIZACIÓN DE ESTADOS (STATE) ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_name' not in st.session_state:
    st.session_state.user_name = ""
if 'user_role' not in st.session_state:
    st.session_state.user_role = ""

# Estado para mensajes de éxito persistentes
if 'registro_exitoso' not in st.session_state:
    st.session_state.registro_exitoso = False

# Inicialización de campos del formulario
for key, value in {
    "f_ticket": "",
    "f_proyecto": "",
    "f_proveedor": "",
    "f_po": "",
    "f_asunto": "",
    "f_moneda": "PEN",
    "f_monto_po": 0.0,
    "f_monto_acta": 0.0,
    "f_comentario": ""
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

if 'uploader_key' not in st.session_state:
    st.session_state.uploader_key = 0

# Definición de las etapas del flujo
ESTADOS_FLUJO = [
    "Pendiente Analista",
    "Pendiente Jefe Liq.",
    "Pendiente Analista Controller",
    "Pendiente Jefe Controller",
    "Liquidado"
]

if 'tickets' not in st.session_state:
    st.session_state.tickets = [
        {
            "id": "LIQ-2026-001",
            "ticket": "TIC-88291",
            "proyecto": "Expansión Planta Norte",
            "proveedor": "TechConstruct S.A.",
            "po": "PO-2024-001",
            "moneda": "PEN",
            "monto_po": 15500.0,
            "monto_acta": 12000.0,
            "asunto_correo": "Liquidación Parcial Enero - TechConstruct",
            "comentario": "Se adjunta acta de conformidad de la primera etapa.",
            "status": "Pendiente Analista",
            "fecha": "2026-02-01",
            "adjunto": "evidencia_muestra.pdf",
            "historial": [
                {"evento": "Enviado a Liquidación", "fecha": "2026-02-01 09:00", "usuario": "Pedro Pérez"}
            ]
        }
    ]

if 'view' not in st.session_state:
    st.session_state.view = 'Dashboard'
if 'selected_ticket' not in st.session_state:
    st.session_state.selected_ticket = None


# --- FUNCIONES DE AUTENTICACIÓN ---
def login():
    st.markdown("""
        <style>
        .main { background-color: #f8fafc; }
        .stButton>button { border-radius: 10px; }
        </style>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.title("📑 Sistema de Liquidaciones")
        st.subheader("Acceso Multi-Perfil")

        with st.form("login_form"):
            user = st.selectbox("Seleccione su Rol", [
                "Generador de PO",
                "Analista de Liquidaciones",
                "Jefe de Liquidaciones",
                "Analista Controller de Campo",
                "Jefe Controller de Campo"
            ])
            password = st.text_input("Contraseña", type="password")
            submit = st.form_submit_button("Ingresar Sistema", use_container_width=True)

            if submit:
                # Simulación de credenciales universales por simplicidad de la demo
                if password == "1234":
                    st.session_state.logged_in = True
                    st.session_state.user_name = f"Usuario {user}"
                    st.session_state.user_role = user
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta.")


def logout():
    for key in st.session_state.keys():
        if key not in ['tickets', 'uploader_key']:
            del st.session_state[key]
    st.session_state.logged_in = False
    st.rerun()


# --- LÓGICA PRINCIPAL ---
if not st.session_state.logged_in:
    login()
else:
    with st.sidebar:
        st.title("📂 Menú Principal")
        st.write(f"👤 **{st.session_state.user_name}**")
        st.caption(f"Rol: {st.session_state.user_role}")
        st.markdown("---")

        if st.button("📊 Dashboard Global", use_container_width=True):
            st.session_state.view = 'Dashboard'
            st.session_state.selected_ticket = None

        label_btn = "📝 Generar Ticket" if st.session_state.user_role == "Generador de PO" else "🎫 Bandeja de Aprobación"
        if st.button(label_btn, use_container_width=True):
            st.session_state.view = 'Gestion'
            st.session_state.selected_ticket = None

        st.markdown("---")
        if st.button("🚪 Cerrar Sesión", use_container_width=True, type="secondary"):
            logout()

    # --- VISTA: DASHBOARD ---
    if st.session_state.view == 'Dashboard':
        st.title("Estado Global de Liquidaciones")

        # --- INDICADORES POR ETAPA (TARJETAS) ---
        st.subheader("📊 Indicadores de Gestión por Etapa")

        # Cálculo de conteos por cada etapa definida en ESTADOS_FLUJO
        counts = {estado: 0 for estado in ESTADOS_FLUJO}
        for t in st.session_state.tickets:
            if t['status'] in counts:
                counts[t['status']] += 1

        # Mostrar métricas en columnas (tarjetas)
        cols_metrics = st.columns(len(ESTADOS_FLUJO))
        for i, estado in enumerate(ESTADOS_FLUJO):
            with cols_metrics[i]:
                # Usamos un contenedor para simular una tarjeta
                with st.container(border=True):
                    st.metric(label=estado, value=counts[estado])

        st.markdown("---")

        # Métricas generales adicionales
        total = len(st.session_state.tickets)
        liquidados = counts["Liquidado"]
        pendientes = total - liquidados

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Solicitudes", total)
        c2.metric("En Flujo de Aprobación", pendientes)
        c3.metric("Completados con Éxito", liquidados, delta=f"{liquidados} de {total}")

        st.markdown("---")
        st.subheader("📌 Seguimiento Individual de Tickets")

        for t in st.session_state.tickets:
            with st.container(border=True):
                col_a, col_b = st.columns([4, 1])
                col_a.write(f"**{t['proyecto']}** | {t['id']}")
                col_a.caption(f"Etapa Actual: **{t['status']}**")

                # --- LÍNEA DE TRACKING ACTUAL ---
                # Calculamos el progreso según la posición en ESTADOS_FLUJO
                idx = ESTADOS_FLUJO.index(t['status'])
                progreso_porcentaje = (idx + 1) / len(ESTADOS_FLUJO)
                col_a.progress(progreso_porcentaje, text=f"Progreso del flujo: {int(progreso_porcentaje * 100)}%")

                if col_b.button("Ver Tracking", key=f"dash_{t['id']}"):
                    st.session_state.selected_ticket = t
                    st.session_state.view = 'Details'
                    st.rerun()

    # --- VISTA: GESTIÓN ---
    elif st.session_state.view == 'Gestion':
        if st.session_state.user_role == "Generador de PO":
            st.title("Generar Nuevo Ticket")
            if st.session_state.registro_exitoso:
                st.success("🎉 Ticket enviado al flujo de aprobación.")
                st.session_state.registro_exitoso = False

            with st.form("form_generador", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    f_ticket = st.text_input("Número de Ticket Sistema", key="f_ticket")
                    f_proyecto = st.text_input("Nombre del Proyecto", key="f_proyecto")
                    f_proveedor = st.text_input("Proveedor", key="f_proveedor")
                    f_moneda = st.selectbox("Moneda", ["PEN", "USD"], key="f_moneda")
                with c2:
                    f_po = st.text_input("Número de PO", key="f_po")
                    f_monto_po = st.number_input("Monto total de la PO", min_value=0.0, key="f_monto_po")
                    f_monto_acta = st.number_input("Monto solicitado", min_value=0.0, key="f_monto_acta")
                    f_asunto = st.text_input("Asunto de Sustento", key="f_asunto")

                f_adjunto = st.file_uploader("Evidencias", type=["pdf", "png", "jpg"],
                                             key=f"uploader_{st.session_state.uploader_key}")
                f_comentario = st.text_area("Comentario", key="f_comentario")

                if st.form_submit_button("Iniciar Flujo de Aprobación"):
                    if not f_ticket or not f_proyecto or not f_adjunto:
                        st.error("❌ Complete los campos obligatorios y adjunte evidencia.")
                    elif f_monto_acta > f_monto_po:
                        st.error("❌ El monto solicitado no puede exceder el monto de la PO.")
                    else:
                        new_t = {
                            "id": f"LIQ-2026-00{len(st.session_state.tickets) + 1}",
                            "ticket": f_ticket,
                            "proyecto": f_proyecto,
                            "proveedor": f_proveedor,
                            "po": f_po,
                            "moneda": f_moneda,
                            "monto_po": f_monto_po,
                            "monto_acta": f_monto_acta,
                            "asunto_correo": f_asunto,
                            "comentario": f_comentario,
                            "status": "Pendiente Analista",
                            "fecha": datetime.now().strftime("%Y-%m-%d"),
                            "adjunto": f_adjunto.name,
                            "historial": [
                                {"evento": "Enviado a Liquidación", "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                 "usuario": st.session_state.user_name}]
                        }
                        st.session_state.tickets.insert(0, new_t)
                        st.session_state.registro_exitoso = True
                        st.session_state.uploader_key += 1
                        st.balloons()
                        st.rerun()

        else:
            st.title(f"Bandeja de Entrada: {st.session_state.user_role}")
            # Filtrar tickets que necesitan la aprobación del rol actual
            ROLE_STAGE_MAP = {
                "Analista de Liquidaciones": "Pendiente Analista",
                "Jefe de Liquidaciones": "Pendiente Jefe Liq.",
                "Analista Controller de Campo": "Pendiente Analista Controller",
                "Jefe Controller de Campo": "Pendiente Jefe Controller"
            }
            target_stage = ROLE_STAGE_MAP.get(st.session_state.user_role)

            df_data = []
            for t in st.session_state.tickets:
                if t['status'] == target_stage:
                    df_data.append({
                        "ID": t['id'],
                        "Proyecto": t['proyecto'],
                        "Monto": f"{t['moneda']} {t['monto_acta']:,.2f}",
                        "Estado Actual": t['status']
                    })

            if df_data:
                st.table(pd.DataFrame(df_data))
                sel_id = st.selectbox("Seleccione ID para procesar", [d["ID"] for d in df_data])
                if st.button("Revisar y Validar"):
                    st.session_state.selected_ticket = next(t for t in st.session_state.tickets if t['id'] == sel_id)
                    st.session_state.view = 'Details'
                    st.rerun()
            else:
                st.info("No tiene solicitudes pendientes de su aprobación en este momento.")

    # --- VISTA: DETALLES Y TRACKING ---
    elif st.session_state.view == 'Details':
        t = st.session_state.selected_ticket
        if st.button("⬅ Volver"):
            st.session_state.view = 'Gestion'
            st.rerun()

        st.title(f"Tracking de Proceso: {t['proyecto']}")

        # --- COMPONENTE DE TRACKING VISUAL ---
        st.markdown("### Línea de Tiempo de Aprobaciones")
        cols = st.columns(len(ESTADOS_FLUJO))
        for i, estado in enumerate(ESTADOS_FLUJO):
            is_done = ESTADOS_FLUJO.index(t['status']) > i
            is_current = t['status'] == estado

            with cols[i]:
                icon = "✅" if is_done else "🔵" if is_current else "⚪"
                st.markdown(f"**{icon} {estado}**")
                if is_current:
                    st.caption("📍 Etapa Actual")

        st.markdown("---")

        # Lógica de Aprobación Dinámica
        ROLE_TO_NEXT_STAGE = {
            "Analista de Liquidaciones": ("Pendiente Analista", "Pendiente Jefe Liq.", "Validación Analista OK"),
            "Jefe de Liquidaciones": ("Pendiente Jefe Liq.", "Pendiente Analista Controller",
                                      "Aprobación Jefe Liq. OK"),
            "Analista Controller de Campo": ("Pendiente Analista Controller", "Pendiente Jefe Controller",
                                             "Validación Controller OK"),
            "Jefe Controller de Campo": ("Pendiente Jefe Controller", "Liquidado",
                                         "Aprobación Final Jefe Controller OK")
        }

        if st.session_state.user_role in ROLE_TO_NEXT_STAGE:
            current_req, next_stage, log_msg = ROLE_TO_NEXT_STAGE[st.session_state.user_role]
            if t['status'] == current_req:
                st.success(f"Usted es el responsable de la etapa: **{current_req}**")
                if st.button("👍 Validar y Enviar a Siguiente Nivel"):
                    t['status'] = next_stage
                    t['historial'].append({
                        "evento": log_msg,
                        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "usuario": st.session_state.user_name
                    })
                    st.success("Aprobación registrada.")
                    st.rerun()

        # Detalle de la solicitud
        c_doc, c_sum = st.columns([2, 1])
        with c_doc:
            with st.container(border=True):
                st.subheader("Expediente Digital")
                st.write(f"**Ticket:** {t['ticket']} | **PO:** {t['po']}")
                st.write(f"**Proveedor:** {t['proveedor']}")
                st.info(f"**Comentario de Sustento:**\n\n{t['comentario']}")
                st.markdown(f"**📎 Documento Adjunto:** `{t['adjunto']}`")

        with c_sum:
            with st.container(border=True):
                st.subheader("Resumen Económico")
                st.metric("Monto PO", f"{t['moneda']} {t['monto_po']:,.2f}")
                st.metric("A Liquidar", f"{t['moneda']} {t['monto_acta']:,.2f}")

            st.subheader("Historial de Firmas")
            for log in t['historial']:
                st.markdown(f"**{log['evento']}**")
                st.caption(f"{log['fecha']} | {log['usuario']}")
                st.divider()