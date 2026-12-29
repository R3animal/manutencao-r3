import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime, date, time
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

st.set_page_config(
    page_title="R3 Animal - Manutenção de Equipamentos",
    page_icon="LogoR3.png" if os.path.exists("LogoR3.png") else "🛠️",
    layout="wide"
)

# ==========================================
# ENVIO AUTOMÁTICO DE E-MAIL
# ==========================================
def enviar_aviso_email(
    novo_id, equipamento, patrimonio, setor, status_equip,
    defeito, data_deteccao, acoes, prioridade, solicitante_obs
):
    try:
        remetente = st.secrets["EMAIL_REMETENTE"]
        senha = st.secrets["EMAIL_SENHA"]
        destinatarios = st.secrets["EMAILS_DESTINO"]

        msg = MIMEMultipart()
        msg["From"] = remetente
        msg["To"] = ", ".join(destinatarios)
        msg["Subject"] = f"[Manutenção #{novo_id}] {equipamento} - {setor} (Prioridade {prioridade}/5)"

        corpo = f"""
        Uma nova solicitação de manutenção de equipamento foi registrada no sistema R3 Animal!

        • ID da Solicitação: {novo_id}
        • Equipamento: {equipamento}
        • Nº Patrimônio / Série: {patrimonio}
        • Localização / Setor: {setor}
        • Status Atual do Equipamento: {status_equip}
        • Descrição do Defeito: {defeito}
        • Data/Hora em que foi detectado: {data_deteccao}
        • Ação Necessária Sugerida: {acoes}
        • Prioridade de Execução: {prioridade} / 5
        • Solicitante / Observação: {solicitante_obs}

        Acesse o painel para atualizar o status da manutenção e a data de conclusão.
        """
        msg.attach(MIMEText(corpo, "plain", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(remetente, senha)
            servidor.sendmail(remetente, destinatarios, msg.as_string())
        return True
    except Exception as e:
        st.warning(f"Solicitação salva na planilha, mas não foi possível enviar o e-mail de aviso: {e}")
        return False

# ==========================================
# CSS PERSONALIZADO (Paleta R3 Animal + Alto Contraste + Fix Mobile)
# ==========================================
st.markdown("""
<style>
    .stApp {
        background-color: #EEF4F2;
        color: #082921;
    }
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }

    h1, h2, h3, h4, p, span, label, div, li {
        color: #082921;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {
        color: #082921 !important;
        font-weight: 600 !important;
    }

    .info-box-r3 {
        background-color: #FFFFFF;
        border-left: 5px solid #0A362C;
        border-top: 1px solid #C8DDD7;
        border-right: 1px solid #C8DDD7;
        border-bottom: 1px solid #C8DDD7;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 10px;
        margin-bottom: 18px;
        color: #082921;
        font-size: 0.96rem;
        line-height: 1.5;
        box-shadow: 0 1px 3px rgba(10, 54, 44, 0.06);
    }
    .info-box-r3 a {
        color: #0A362C;
        font-weight: 700;
        text-decoration: underline;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #C8DDD7;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 5px rgba(10, 54, 44, 0.05);
    }
    [data-testid="stMetricLabel"] p {
        font-size: 0.95rem !important;
        color: #0A362C !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 2.1rem !important;
        color: #041A15 !important;
        font-weight: 800 !important;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background-color: #0A362C !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button:hover {
        background-color: #135344 !important;
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"] p,
    .stFormSubmitButton > button p {
        color: #FFFFFF !important;
    }

    .stButton > button:not([kind="primary"]) {
        background-color: #FFFFFF !important;
        color: #0A362C !important;
        border: 1px solid #0A362C !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 2px solid #C8DDD7;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #082921 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    .stTabs [aria-selected="true"] {
        border-bottom: 3px solid #0A362C !important;
    }

    input, textarea, select {
        color: #041A15 !important;
        background-color: #FFFFFF !important;
    }

    /* Fix dropdown escuro no celular */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #082921 !important;
        border-color: #C8DDD7 !important;
    }
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[data-baseweb="menu"],
    div[role="listbox"] {
        background-color: #FFFFFF !important;
        color: #082921 !important;
    }
    li[role="option"],
    ul[data-baseweb="menu"] li {
        background-color: #FFFFFF !important;
        color: #082921 !important;
    }
    li[role="option"]:hover,
    li[role="option"][aria-selected="true"],
    ul[data-baseweb="menu"] li:hover {
        background-color: #D1FAE5 !important;
        color: #041A15 !important;
    }
    div[data-baseweb="select"] svg {
        fill: #0A362C !important;
    }
    
    /* Etiquetas selecionadas do st.multiselect (alta prioridade) */
    .stApp div[data-baseweb="select"] span[data-baseweb="tag"],
    .stApp div[data-baseweb="select"] div[data-baseweb="tag"] {
        background-color: #D1FAE5 !important;
        border: 1px solid #0A362C !important;
    }
    .stApp div[data-baseweb="select"] span[data-baseweb="tag"] span,
    .stApp div[data-baseweb="select"] span[data-baseweb="tag"] div,
    .stApp div[data-baseweb="select"] div[data-baseweb="tag"] span {
        color: #064E3B !important;
        font-weight: 600 !important;
    }
    .stApp div[data-baseweb="select"] span[data-baseweb="tag"] svg,
    .stApp div[data-baseweb="select"] div[data-baseweb="tag"] svg {
        fill: #064E3B !important;
        color: #064E3B !important;
    }
   
</style>
""", unsafe_allow_html=True)

# ==========================================
# COLUNAS OFICIAIS DA PLANILHA (MANUTENÇÃO)
# ==========================================
COL_DATA_REG = "Data solicitação"
COL_EQUIPAMENTO = "Nome do Equipamento"
COL_PATRIMONIO = "Número de Patrimônio / Série"
COL_SETOR = "Localização / Setor"
COL_STATUS_EQUIP = "Status Atual do Equipamento"
COL_DEFEITO = "Descrição Detalhada do Defeito"
COL_DATA_DETECCAO = "Data em que o problema foi detectado"
COL_ACAO = "Ação Necessária Sugerida"
COL_PRIORIDADE = "Prioridade de Execução"
COL_SOLICITANTE_OBS = "Solicitante / Observação"
COL_STATUS_OS = "Status"
COL_DATA_CONCLUSAO = "Data de conclusão"
COL_OBS_GESTOR = "Observação da Manutenção"

TODAS_COLUNAS = [
    COL_DATA_REG, COL_EQUIPAMENTO, COL_PATRIMONIO, COL_SETOR,
    COL_STATUS_EQUIP, COL_DEFEITO, COL_DATA_DETECCAO, COL_ACAO,
    COL_PRIORIDADE, COL_SOLICITANTE_OBS, COL_STATUS_OS,
    COL_DATA_CONCLUSAO, COL_OBS_GESTOR
]

SETORES_OPCOES = [
    "Setor Administrativo",
    "Base R3 Animal",
    "Laboratórios",
    "Unidade de Campo",
    "Manejo",
    "Recintos",
    "Campo",
    "Outro"
]

STATUS_EQUIP_OPCOES = [
    "🔴 Inoperante (Parada Total)",
    "🟡 Operação Parcial (Funciona com restrições)",
    "🟢 Necessita Preventiva (Risco de falha futuro)"
]

ACOES_OPCOES = [
    "Manutenção Corretiva (Reparo local)",
    "Troca de Componentes/Peças",
    "Envio para Assistência Técnica Externa",
    "Atualização de Software/Firmware",
    "Substituição Definitiva (Descarte/Baixa)",
    "Outro"
]

STATUS_OS_OPCOES = [
    "Aberta",
    "Em diagnóstico",
    "Aguardando peça",
    "Assistência externa",
    "Em execução",
    "Concluída",
    "Descartado / Baixa",
    "Cancelada"
]

# Conexão com o Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)


def carregar_dados():
    df = conn.read(ttl=0)
    if df is None or df.empty:
        return pd.DataFrame(columns=TODAS_COLUNAS)
    df = df.dropna(how="all")

    for col in TODAS_COLUNAS:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].fillna("").astype(str)

    df[COL_STATUS_OS] = df[COL_STATUS_OS].replace("", "Aberta")
    return df


def salvar_dados(df_atualizado):
    conn.update(data=df_atualizado)
    st.cache_data.clear()


# ==========================================
# CORES E REALCE DA TABELA
# ==========================================
CORES_STATUS_OS = {
    "aberta":              "background-color: #E2E8F0; color: #334155; font-weight: 700;",
    "em diagnóstico":      "background-color: #FEF08A; color: #854D0E; font-weight: 700;",
    "aguardando peça":     "background-color: #FED7AA; color: #9A3412; font-weight: 700;",
    "assistência externa": "background-color: #E9D5FF; color: #6B21A8; font-weight: 700;",
    "em execução":         "background-color: #DBEAFE; color: #1D4ED8; font-weight: 700;",
    "concluída":           "background-color: #DCFCE7; color: #064E3B; font-weight: 700;",
    "descartado / baixa":  "background-color: #FEE2E2; color: #991B1B; font-weight: 700;",
    "cancelada":           "background-color: #FEE2E2; color: #991B1B; font-weight: 700;",
}

CORES_PRIORIDADE = {
    "5": "background-color: #DC2626; color: #FFFFFF; font-weight: 700;",
    "4": "background-color: #F97316; color: #FFFFFF; font-weight: 700;",
    "3": "background-color: #FEF08A; color: #854D0E; font-weight: 700;",
    "2": "background-color: #DBEAFE; color: #1E3A8A; font-weight: 600;",
    "1": "background-color: #E5E7EB; color: #374151; font-weight: 600;",
}


def estilizar_tabela(row):
    status_val = str(row.get(COL_STATUS_OS, "")).strip().lower()
    prio_raw = str(row.get(COL_PRIORIDADE, "")).strip()
    prio_num = prio_raw[0] if prio_raw and prio_raw[0] in "12345" else ""

    if status_val == "concluída":
        estilos = ["background-color: #D1FAE5; color: #064E3B; font-weight: 500;" for _ in row.index]
    else:
        estilos = ["background-color: #FFFFFF; color: #082921;" for _ in row.index]

    for i, col in enumerate(row.index):
        if col == COL_STATUS_OS and status_val in CORES_STATUS_OS:
            estilos[i] = CORES_STATUS_OS[status_val]
        elif col == COL_PRIORIDADE and prio_num in CORES_PRIORIDADE:
            if status_val == "concluída" and prio_num not in ("4", "5"):
                estilos[i] = "background-color: #D1FAE5; color: #064E3B; font-weight: 600;"
            else:
                estilos[i] = CORES_PRIORIDADE[prio_num]

    return estilos


# ==========================================
# CABEÇALHO COM LOGO + DESCRIÇÃO
# ==========================================
col_logo, col_titulo = st.columns([1, 4])
with col_logo:
    if os.path.exists("LogoR3.png"):
        st.image("LogoR3.png", width=210)
with col_titulo:
    st.markdown("<h1 style='margin-bottom: 0; color: #0A362C;'>Manutenção de Equipamentos</h1>", unsafe_allow_html=True)

st.markdown("""
<div class="info-box-r3">
    <strong>Levantamento Técnico de Equipamentos com Defeito.</strong> Formulário destinado ao setor de manutenção para diagnóstico e plano de ação de ativos.
    Após registrar a solicitação, acompanhe o <strong>ID</strong> gerado e o status atualizado na aba <strong>Acompanhar Solicitações</strong>.
    Em caso de dúvidas ou urgência, mande mensagem para
    <a href="https://wa.me/5548991555692" target="_blank">(48) 99155-5692</a> ou envie um e-mail para
    <a href="mailto:emanuel@r3animal.org">emanuel@r3animal.org</a>.
</div>
""", unsafe_allow_html=True)

df = carregar_dados()

aba_novo, aba_acompanhar, aba_gerenciar = st.tabs([
    "🛠️ Nova Solicitação",
    "📊 Acompanhar Solicitações",
    "🔒 Área do Gestor (Manutenção)"
])

# ==========================================
# ABA 1: NOVA SOLICITAÇÃO
# ==========================================
with aba_novo:
    with st.form("form_nova_manutencao", clear_on_submit=True):
        st.markdown("### 1. Identificação do Ativo")
        c1, c2 = st.columns(2)
        with c1:
            equipamento = st.text_input("Nome do Equipamento *")
            patrimonio = st.text_input("Número de Patrimônio / Série")
        with c2:
            setor_sel = st.selectbox("Localização / Setor", SETORES_OPCOES)
            setor_outro = st.text_input("Se selecionou 'Outro', especifique o setor:")

        st.markdown("### 2. Diagnóstico de Falha")
        status_equip = st.radio("Status Atual do Equipamento *", STATUS_EQUIP_OPCOES)
        defeito = st.text_area("Descrição Detalhada do Defeito *", height=90)
        d1, d2 = st.columns(2)
        with d1:
            data_deteccao = st.date_input("Data em que o problema foi detectado", value=date.today())
        with d2:
            hora_deteccao = st.time_input("Horário", value=datetime.now().time().replace(second=0, microsecond=0))

        st.markdown("### 3. Plano de Recuperação")
        st.markdown("**Ação Necessária Sugerida**")
        acoes_sel = [opcao for opcao in ACOES_OPCOES if st.checkbox(opcao, key=f"acao_{opcao}")]
        
        acao_outro = st.text_input("Se selecionou 'Outro' na ação, especifique:")
        prioridade = st.radio(
            "Prioridade de Execução (1 = Baixa Prioridade | 5 = Crítica/Urgente)",
            options=["1", "2", "3", "4", "5"],
            horizontal=True,
            index=2
        )
        solicitante_obs = st.text_input("Solicitante / Observação: *")

        enviado = st.form_submit_button("Registrar Solicitação de Manutenção")

        if enviado:
            setor_final = setor_outro.strip() if (setor_sel == "Outro" and setor_outro.strip()) else setor_sel
            acoes_lista = [a for a in acoes_sel if a != "Outro"]
            if "Outro" in acoes_sel:
                acoes_lista.append(acao_outro.strip() if acao_outro.strip() else "Outro")
            acoes_final = ", ".join(acoes_lista)

            if (
                not equipamento.strip()
                or not patrimonio.strip()
                or not defeito.strip()
                or not acoes_sel
                or not solicitante_obs.strip()
            ):
                st.error("Preencha todos os campos obrigatórios marcados com *.")
            else:
                novo_id = len(df)
                data_hora_deteccao = f"{data_deteccao.strftime('%d/%m/%Y')} {hora_deteccao.strftime('%H:%M')}"

                novo_registro = pd.DataFrame([{
                    COL_DATA_REG: datetime.now().strftime("%d/%m/%Y %H:%M"),
                    COL_EQUIPAMENTO: equipamento.strip(),
                    COL_PATRIMONIO: patrimonio.strip(),
                    COL_SETOR: setor_final,
                    COL_STATUS_EQUIP: status_equip,
                    COL_DEFEITO: defeito.strip(),
                    COL_DATA_DETECCAO: data_hora_deteccao,
                    COL_ACAO: acoes_final,
                    COL_PRIORIDADE: str(prioridade),
                    COL_SOLICITANTE_OBS: solicitante_obs.strip(),
                    COL_STATUS_OS: "Aberta",
                    COL_DATA_CONCLUSAO: "",
                    COL_OBS_GESTOR: ""
                }])
                df_atualizado = pd.concat([df, novo_registro], ignore_index=True)
                salvar_dados(df_atualizado)
                enviar_aviso_email(
                    novo_id,
                    equipamento.strip(),
                    patrimonio.strip(),
                    setor_final,
                    status_equip,
                    defeito.strip(),
                    data_hora_deteccao,
                    acoes_final,
                    str(prioridade),
                    solicitante_obs.strip()
                )
                st.success(f"Solicitação **ID {novo_id}** ({equipamento}) registrada com sucesso!")
                st.rerun()

# ==========================================
# ABA 2: ACOMPANHAR SOLICITAÇÕES
# ==========================================
with aba_acompanhar:
    topo_esq, topo_dir = st.columns([4, 1])
    with topo_esq:
        st.subheader("Acompanhamento em tempo real")
    with topo_dir:
        if st.button("🔄 Atualizar lista", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    total = len(df)
    concluidas = int((df[COL_STATUS_OS].astype(str).str.strip().str.lower() == "concluída").sum())
    abertas = total - concluidas
    criticas = int(df[COL_PRIORIDADE].astype(str).str.strip().isin(["4", "5"]).sum())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total de Solicitações", total)
    m2.metric("Concluídas", concluidas)
    m3.metric("Em Aberto", abertas)
    m4.metric("Prioridade Alta/Crítica (4-5)", criticas)

    st.divider()

    f1, f2, f3 = st.columns(3)
    with f1:
        filtro_setor = st.multiselect(
            "Filtrar por Setor",
            options=sorted([x for x in df[COL_SETOR].dropna().astype(str).unique() if x])
        )
    with f2:
        filtro_status = st.multiselect(
            "Filtrar por Status",
            options=sorted([x for x in df[COL_STATUS_OS].dropna().astype(str).unique() if x])
        )
    with f3:
        busca_texto = st.text_input("Buscar equipamento, patrimônio ou solicitante", placeholder="Digite para buscar...")

    df_filtrado = df.copy()
    df_filtrado.insert(0, "ID", df_filtrado.index)
    df_filtrado = df_filtrado.sort_values(by="ID", ascending=False)

    if filtro_setor:
        df_filtrado = df_filtrado[df_filtrado[COL_SETOR].astype(str).isin(filtro_setor)]
    if filtro_status:
        df_filtrado = df_filtrado[df_filtrado[COL_STATUS_OS].astype(str).isin(filtro_status)]
    if busca_texto:
        mask = (
            df_filtrado[COL_EQUIPAMENTO].astype(str).str.contains(busca_texto, case=False, na=False) |
            df_filtrado[COL_PATRIMONIO].astype(str).str.contains(busca_texto, case=False, na=False) |
            df_filtrado[COL_SOLICITANTE_OBS].astype(str).str.contains(busca_texto, case=False, na=False)
        )
        df_filtrado = df_filtrado[mask]

    colunas_exibicao = [
        "ID", COL_DATA_REG, COL_EQUIPAMENTO, COL_PATRIMONIO, COL_SETOR,
        COL_STATUS_EQUIP, COL_PRIORIDADE, COL_STATUS_OS, COL_DATA_CONCLUSAO
    ]
    colunas_presentes = [c for c in colunas_exibicao if c in df_filtrado.columns]
    df_visual = df_filtrado[colunas_presentes].copy()

    df_estilizado = df_visual.style.apply(estilizar_tabela, axis=1)

    st.dataframe(
        df_estilizado,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            COL_EQUIPAMENTO: st.column_config.TextColumn("Equipamento", width="medium"),
            COL_PATRIMONIO: st.column_config.TextColumn("Patrimônio/Série", width="small"),
            COL_STATUS_EQUIP: st.column_config.TextColumn("Condição do Ativo", width="medium"),
            COL_PRIORIDADE: st.column_config.TextColumn("Prioridade (1-5)", width="small"),
            COL_STATUS_OS: st.column_config.TextColumn("Status", width="medium"),
            COL_DATA_CONCLUSAO: st.column_config.TextColumn("Conclusão", width="small"),
        }
    )

# ==========================================
# ABA 3: ÁREA DO GESTOR (MANUTENÇÃO)
# ==========================================
with aba_gerenciar:
    st.subheader("Atualizar Status e Conclusão da Manutenção")
    senha_digitada = st.text_input("Digite a senha do gestor para editar:", type="password")
    senha_correta = st.secrets.get("GESTOR_PASSWORD", "admin123")

    if senha_digitada == "":
        st.info("Área restrita ao gestor. Colaboradores podem acompanhar o status na aba 'Acompanhar Solicitações'.")
    elif senha_digitada != senha_correta:
        st.error("Senha incorreta.")
    else:
        st.success("Acesso liberado!")
        if df.empty:
            st.info("Nenhuma solicitação cadastrada ainda.")
        else:
            opcoes = [
                f"ID {idx} | {row[COL_EQUIPAMENTO]} ({row[COL_SETOR]} - {row[COL_STATUS_OS]})"
                for idx, row in df.iloc[::-1].iterrows()
            ]
            escolha = st.selectbox("Selecione a solicitação para atualizar", options=opcoes)
            idx_selecionado = int(escolha.split(" | ")[0].replace("ID ", ""))

            os_atual = df.loc[idx_selecionado]
            with st.expander("Ver detalhes completos do defeito", expanded=False):
                st.write(f"**Patrimônio / Série:** {os_atual.get(COL_PATRIMONIO, '')}")
                st.write(f"**Status do Equipamento:** {os_atual.get(COL_STATUS_EQUIP, '')}")
                st.write(f"**Descrição do Defeito:** {os_atual.get(COL_DEFEITO, '')}")
                st.write(f"**Data detectada:** {os_atual.get(COL_DATA_DETECCAO, '')}")
                st.write(f"**Ação sugerida:** {os_atual.get(COL_ACAO, '')}")
                st.write(f"**Solicitante / Obs.:** {os_atual.get(COL_SOLICITANTE_OBS, '')}")

            status_atual = str(os_atual[COL_STATUS_OS])
            indice_status = STATUS_OS_OPCOES.index(status_atual) if status_atual in STATUS_OS_OPCOES else 0

            col_g1, col_g2 = st.columns(2)
            with col_g1:
                novo_status = st.selectbox("Novo Status", STATUS_OS_OPCOES, index=indice_status)
            with col_g2:
                data_conc_atual = str(os_atual.get(COL_DATA_CONCLUSAO, "")).strip()
                data_padrao = date.today()
                if data_conc_atual:
                    try:
                        data_padrao = datetime.strptime(data_conc_atual, "%d/%m/%Y").date()
                    except ValueError:
                        data_padrao = date.today()

                incluir_data = st.checkbox(
                    "Registrar / atualizar Data de conclusão",
                    value=(novo_status == "Concluída" or bool(data_conc_atual))
                )
                data_conc_escolhida = st.date_input(
                    "Data de conclusão",
                    value=data_padrao,
                    disabled=not incluir_data
                )

            valor_obs_gestor = "" if pd.isna(os_atual.get(COL_OBS_GESTOR, "")) else str(os_atual.get(COL_OBS_GESTOR, ""))
            nova_obs_gestor = st.text_area("Observação da Manutenção / Peças trocadas", value=valor_obs_gestor, height=80)

            if st.button("Salvar Atualização", type="primary"):
                for col in [COL_STATUS_OS, COL_DATA_CONCLUSAO, COL_OBS_GESTOR]:
                    if col in df.columns:
                        df[col] = df[col].fillna("").astype(str)

                df.at[idx_selecionado, COL_STATUS_OS] = str(novo_status)
                df.at[idx_selecionado, COL_OBS_GESTOR] = str(nova_obs_gestor)
                df.at[idx_selecionado, COL_DATA_CONCLUSAO] = (
                    data_conc_escolhida.strftime("%d/%m/%Y") if incluir_data else ""
                )
                salvar_dados(df)
                st.success(f"Solicitação ID {idx_selecionado} atualizada com sucesso!")
                st.rerun()
