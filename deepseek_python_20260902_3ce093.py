import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import os

DB_PATH = "bonificacao_vendas.db"
PONTOS_POR_REAL = 1
REGRA_RESGATE = 1000

# Configuração da página com tema personalizado
st.set_page_config(
    page_title="Sistema de Bonificação - Casa da Construção",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CSS CUSTOMIZADO - TEMA CLARO AMARELO/LARANJA
# ============================================
st.markdown('''
<style>
    /* Reset e configurações gerais */
    .stApp {
        background-color: #FFFDE7 !important;
    }
    
    .main {
        background-color: #FFFDE7 !important;
    }
    
    .block-container {
        background-color: #FFFDE7 !important;
        padding-top: 2rem;
    }
    
    /* Cabeçalho */
    .main-header { 
        font-size: 2.5rem; 
        font-weight: 700; 
        color: #E65100 !important; 
        text-align: center; 
        margin-bottom: 0.5rem; 
        text-shadow: 2px 2px 4px rgba(230, 81, 0, 0.1);
    }
    
    .sub-header { 
        font-size: 1.1rem; 
        color: #6D4C41 !important; 
        text-align: center; 
        margin-bottom: 2rem; 
    }
    
    /* Cards */
    .card { 
        background: linear-gradient(135deg, #FFB300 0%, #FF8F00 100%); 
        border-radius: 15px; 
        padding: 25px; 
        color: white !important; 
        text-align: center; 
        box-shadow: 0 10px 30px rgba(255, 179, 0, 0.3); 
        border: 1px solid rgba(255, 179, 0, 0.2);
        margin: 10px 0;
    }
    
    .card-green { 
        background: linear-gradient(135deg, #66BB6A 0%, #43A047 100%); 
    }
    
    .card-orange { 
        background: linear-gradient(135deg, #FFA726 0%, #E65100 100%); 
    }
    
    .card-blue { 
        background: linear-gradient(135deg, #42A5F5 0%, #1565C0 100%); 
    }
    
    .card h2 { 
        margin: 0; 
        font-size: 2.2rem; 
        font-weight: 800; 
        color: #ffffff !important; 
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .card p { 
        margin: 5px 0 0 0; 
        font-size: 1rem; 
        opacity: 0.95; 
        color: #ffffff !important; 
        font-weight: 500;
    }
    
    /* Caixas de informação */
    .info-box { 
        background-color: #FFF8E1 !important; 
        border-left: 5px solid #FF8F00; 
        padding: 15px 20px; 
        border-radius: 8px; 
        margin: 15px 0; 
        box-shadow: 0 2px 8px rgba(255, 143, 0, 0.1);
        color: #4E342E !important;
    }
    
    .info-box b { 
        color: #E65100 !important; 
    }
    
    .success-box { 
        background-color: #FFF8E1 !important; 
        border-left: 5px solid #FFB300; 
        padding: 15px 20px; 
        border-radius: 8px; 
        margin: 15px 0; 
        box-shadow: 0 2px 8px rgba(255, 179, 0, 0.1);
        color: #4E342E !important;
    }
    
    .success-box b { 
        color: #E65100 !important; 
    }
    
    .warning-box { 
        background-color: #FFF3E0 !important; 
        border-left: 5px solid #FF6F00; 
        padding: 15px 20px; 
        border-radius: 8px; 
        margin: 15px 0; 
        box-shadow: 0 2px 8px rgba(255, 111, 0, 0.1);
        color: #4E342E !important;
    }
    
    .warning-box b { 
        color: #E65100 !important; 
    }
    
    /* Sidebar */
    .css-1d391kg, .css-12oz5g7 {
        background-color: #FFF8E1 !important;
    }
    
    .sidebar .sidebar-content {
        background-color: #FFF8E1 !important;
    }
    
    /* Logo na sidebar */
    .logo-container {
        text-align: center;
        padding: 20px 10px;
        background: linear-gradient(135deg, #FFF8E1 0%, #FFE0B2 100%);
        border-radius: 15px;
        margin-bottom: 20px;
        border: 1px solid #FFE0B2;
        box-shadow: 0 4px 15px rgba(255, 179, 0, 0.1);
    }
    
    .logo-container .logo-title {
        font-size: 2rem;
        font-weight: 800;
        color: #E65100;
        line-height: 1.2;
    }
    
    .logo-container .logo-sub {
        font-size: 1.5rem;
        font-weight: 700;
        color: #FF8F00;
    }
    
    .logo-container .logo-desc {
        font-size: 0.85rem;
        color: #6D4C41;
        margin-top: 8px;
        font-weight: 500;
    }
    
    .logo-container .logo-small {
        font-size: 0.7rem;
        color: #8D6E63;
        margin-top: 4px;
    }
    
    /* Botões */
    .stButton > button {
        background: linear-gradient(135deg, #FFB300 0%, #FF8F00 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(255, 179, 0, 0.3) !important;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #FF8F00 0%, #E65100 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(255, 143, 0, 0.4) !important;
        color: white !important;
    }
    
    /* Títulos */
    h1, h2, h3, h4, h5, h6 {
        color: #E65100 !important;
    }
    
    .stSubheader {
        color: #E65100 !important;
    }
    
    /* Labels */
    .stSelectbox label, .stNumberInput label, .stTextInput label {
        color: #4E342E !important;
        font-weight: 500 !important;
    }
    
    /* Inputs */
    .stSelectbox > div, .stNumberInput > div, .stTextInput > div {
        background-color: white !important;
        border-radius: 8px !important;
        border: 1px solid #FFE0B2 !important;
    }
    
    .stSelectbox > div:hover, .stNumberInput > div:hover, .stTextInput > div:hover {
        border-color: #FFB300 !important;
    }
    
    /* DataFrames */
    .stDataFrame {
        border-radius: 10px !important;
        border: 1px solid #FFE0B2 !important;
        overflow: hidden !important;
        background: white !important;
    }
    
    .stDataFrame thead th {
        background: linear-gradient(135deg, #FFB300 0%, #FF8F00 100%) !important;
        color: white !important;
        font-weight: 600 !important;
    }
    
    .stDataFrame tbody td {
        color: #4E342E !important;
    }
    
    .stDataFrame tbody tr:hover {
        background-color: #FFF8E1 !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #FFF8E1 !important;
        border-radius: 10px;
        padding: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        padding: 8px 16px !important;
        background-color: transparent !important;
        color: #6D4C41 !important;
        font-weight: 500 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #FFB300 0%, #FF8F00 100%) !important;
        color: white !important;
    }
    
    /* Métricas */
    .stMetric {
        background: white !important;
        padding: 15px !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05) !important;
        border: 1px solid #FFE0B2 !important;
    }
    
    .stMetric label {
        color: #6D4C41 !important;
    }
    
    .stMetric .metric-value {
        color: #E65100 !important;
    }
    
    /* Alertas */
    .stAlert {
        border-radius: 10px !important;
        border: 1px solid #FFE0B2 !important;
        background-color: #FFF8E1 !important;
        color: #4E342E !important;
    }
    
    .stAlert-info {
        background-color: #FFF8E1 !important;
        border-left: 5px solid #FFB300 !important;
    }
    
    .stAlert-success {
        background-color: #E8F5E9 !important;
        border-left: 5px solid #43A047 !important;
    }
    
    .stAlert-warning {
        background-color: #FFF3E0 !important;
        border-left: 5px solid #FF6F00 !important;
    }
    
    .stAlert-error {
        background-color: #FFEBEE !important;
        border-left: 5px solid #C62828 !important;
    }
    
    /* Separador */
    .custom-divider {
        border-top: 2px solid #FFB300;
        margin: 20px 0;
        opacity: 0.3;
    }
    
    /* Texto geral */
    .stMarkdown, .stText {
        color: #4E342E !important;
    }
    
    /* Regras na sidebar */
    .rules-box {
        background: white !important;
        padding: 15px !important;
        border-radius: 8px !important;
        border: 1px solid #FFE0B2 !important;
        color: #4E342E !important;
    }
    
    .rules-box b {
        color: #E65100 !important;
    }
    
    /* Menu da sidebar */
    .stRadio label {
        color: #4E342E !important;
    }
    
    .stRadio [role="radiogroup"] label {
        color: #4E342E !important;
    }
</style>
''', unsafe_allow_html=True)

# ============================================
# FUNÇÃO PARA EXIBIR LOGO
# ============================================
def render_logo():
    """Renderiza o logo da Casa da Construção"""
    st.markdown('''
    <div class="logo-container">
        <div class="logo-title">
            🏗️ Casa da<br>
            <span class="logo-sub">Construção</span>
        </div>
        <div class="logo-desc">
            ✨ Sistema de Bonificação
        </div>
        <div class="logo-small">
            Transforme vendas em recompensas
        </div>
    </div>
    ''', unsafe_allow_html=True)

# ============================================
# BANCO DE DADOS
# ============================================
def init_db():
    """Inicializa o banco de dados com todas as tabelas necessárias"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data_upload TEXT,
        mes_referencia TEXT,
        codigo_venda TEXT,
        cliente TEXT,
        vendedor TEXT,
        forma_pagamento TEXT,
        valor_bruto REAL,
        desconto REAL,
        valor_liquido REAL,
        pontos_gerados INTEGER,
        data_expiracao TEXT,
        status TEXT DEFAULT 'ativo'
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS saldo_clientes (
        cliente TEXT PRIMARY KEY,
        total_pontos INTEGER DEFAULT 0,
        pontos_expirados INTEGER DEFAULT 0,
        pontos_utilizados INTEGER DEFAULT 0,
        ultima_atualizacao TEXT
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS resgates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data_resgate TEXT,
        cliente TEXT,
        pontos_resgatados INTEGER,
        valor_resgate REAL,
        observacao TEXT
    )''')
    
    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect(DB_PATH)

# ============================================
# FUNÇÕES DE NEGÓCIO
# ============================================
def parse_valor_br(valor_str):
    if pd.isna(valor_str) or valor_str == '':
        return 0.0
    try:
        s = str(valor_str).strip()
        s = s.replace('R$', '').replace(' ', '')
        s = s.replace('.', '').replace(',', '.')
        return float(s)
    except:
        return 0.0

def calcular_pontos(valor_venda):
    return int(valor_venda * PONTOS_POR_REAL)

def calcular_valor_resgate(pontos):
    return (pontos / REGRA_RESGATE) * 10.0

def atualizar_saldos():
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        hoje = datetime.now().strftime('%Y-%m-%d')
        
        cursor.execute(
            "UPDATE vendas SET status = 'expirado' WHERE data_expiracao < ? AND status = 'ativo'", 
            (hoje,)
        )
        
        cursor.execute('DELETE FROM saldo_clientes')
        
        cursor.execute("""
            SELECT 
                cliente, 
                SUM(CASE WHEN status = 'ativo' THEN pontos_gerados ELSE 0 END) as pontos_ativos,
                SUM(CASE WHEN status = 'expirado' THEN pontos_gerados ELSE 0 END) as pontos_expirados 
            FROM vendas 
            WHERE cliente != 'CONSUMIDOR FINAL' 
            GROUP BY cliente
        """)
        
        for row in cursor.fetchall():
            cliente, ativos, expirados = row
            ativos = ativos or 0
            expirados = expirados or 0
            
            cursor.execute(
                'SELECT COALESCE(SUM(pontos_resgatados), 0) FROM resgates WHERE cliente = ?', 
                (cliente,)
            )
            utilizados = cursor.fetchone()[0] or 0
            
            saldo_final = max(0, ativos - utilizados)
            
            cursor.execute('''
                INSERT OR REPLACE INTO saldo_clientes 
                (cliente, total_pontos, pontos_expirados, pontos_utilizados, ultima_atualizacao) 
                VALUES (?, ?, ?, ?, ?)
            ''', (cliente, saldo_final, expirados, utilizados, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def detectar_formato_csv(uploaded_file):
    try:
        content = uploaded_file.getvalue().decode('utf-8', errors='replace')
        primeira_linha = content.split('\n')[0] if content else ''
        
        if ';' in primeira_linha:
            return ';'
        elif '\t' in primeira_linha:
            return '\t'
        else:
            return ','
    except:
        return ','

def processar_csv(df, mes_referencia):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        data_upload = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data_expiracao = (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        registros_inseridos = 0
        registros_ignorados = 0
        
        for _, row in df.iterrows():
            codigo = str(row.iloc[0]).strip() if len(row) > 0 else ''
            cliente = str(row.iloc[1]).strip() if len(row) > 1 else 'CONSUMIDOR FINAL'
            valor_bruto = parse_valor_br(row.iloc[2]) if len(row) > 2 else 0
            desconto = parse_valor_br(row.iloc[3]) if len(row) > 3 else 0
            valor_liquido = parse_valor_br(row.iloc[4]) if len(row) > 4 else 0
            vendedor = str(row.iloc[5]).strip() if len(row) > 5 else ''
            forma_pagamento = str(row.iloc[6]).strip() if len(row) > 6 else ''
            
            if cliente.upper() == 'CONSUMIDOR FINAL':
                registros_ignorados += 1
                continue
            
            if valor_liquido <= 0:
                registros_ignorados += 1
                continue
            
            pontos = calcular_pontos(valor_liquido)
            
            cursor.execute('''
                INSERT INTO vendas 
                (data_upload, mes_referencia, codigo_venda, cliente, vendedor, 
                 forma_pagamento, valor_bruto, desconto, valor_liquido, 
                 pontos_gerados, data_expiracao, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ativo')
            ''', (data_upload, mes_referencia, codigo, cliente, vendedor, 
                  forma_pagamento, valor_bruto, desconto, valor_liquido, 
                  pontos, data_expiracao))
            
            registros_inseridos += 1
        
        conn.commit()
        atualizar_saldos()
        
        return registros_inseridos, registros_ignorados
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def resgatar_pontos(cliente, pontos, observacao=''):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT total_pontos FROM saldo_clientes WHERE cliente = ?', (cliente,))
        result = cursor.fetchone()
        
        if not result:
            return False, 'Cliente não encontrado!'
        
        if result[0] < pontos:
            return False, f'Saldo insuficiente! Você tem {result[0]} pontos disponíveis.'
        
        if pontos < 100:
            return False, 'Resgate mínimo de 100 pontos!'
        
        valor = calcular_valor_resgate(pontos)
        data_resgate = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO resgates (data_resgate, cliente, pontos_resgatados, valor_resgate, observacao) 
            VALUES (?, ?, ?, ?, ?)
        ''', (data_resgate, cliente, pontos, valor, observacao))
        
        conn.commit()
        atualizar_saldos()
        
        return True, f'Resgate de R$ {valor:.2f} realizado com sucesso!'
        
    except Exception as e:
        conn.rollback()
        return False, f'Erro ao realizar resgate: {str(e)}'
    finally:
        conn.close()

# ============================================
# INTERFACE
# ============================================
def render_header():
    st.markdown('''
    <div style="text-align: center; padding: 20px 0 10px 0;">
        <div style="font-size: 3rem; font-weight: 800; color: #E65100; text-shadow: 2px 2px 4px rgba(230, 81, 0, 0.1);">
            🏗️ Casa da <span style="color: #FF8F00;">Construção</span>
        </div>
        <div style="font-size: 1.2rem; color: #6D4C41; margin-top: -5px; font-weight: 500;">
            ✨ Sistema de Bonificação de Vendas
        </div>
        <div style="font-size: 0.9rem; color: #8D6E63; margin-top: 2px;">
            Transforme vendas em pontos e pontos em recompensas
        </div>
        <div class="custom-divider"></div>
    </div>
    ''', unsafe_allow_html=True)

def render_dashboard():
    conn = get_connection()
    
    try:
        col1, col2, col3, col4 = st.columns(4)
        
        total_clientes = pd.read_sql("SELECT COUNT(*) FROM saldo_clientes WHERE total_pontos > 0", conn).iloc[0, 0]
        total_pontos = pd.read_sql("SELECT COALESCE(SUM(total_pontos), 0) FROM saldo_clientes", conn).iloc[0, 0]
        total_vendas = pd.read_sql("SELECT COALESCE(SUM(valor_liquido), 0) FROM vendas", conn).iloc[0, 0]
        total_resgatado = pd.read_sql("SELECT COALESCE(SUM(valor_resgate), 0) FROM resgates", conn).iloc[0, 0]
        
        with col1:
            st.markdown(f'<div class="card card-green"><h2>{total_clientes}</h2><p>👥 Clientes Ativos</p></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="card"><h2>{total_pontos:,.0f}</h2><p>⭐ Pontos em Circulação</p></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="card card-orange"><h2>R$ {total_vendas:,.2f}</h2><p>💰 Total em Vendas</p></div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="card card-blue"><h2>R$ {total_resgatado:,.2f}</h2><p>🎁 Total Resgatado</p></div>', unsafe_allow_html=True)
        
        st.markdown('<br>', unsafe_allow_html=True)
        
        df_saldos = pd.read_sql("""
            SELECT 
                cliente as 'Cliente', 
                total_pontos as 'Pontos Disponíveis', 
                pontos_expirados as 'Pontos Expirados', 
                pontos_utilizados as 'Pontos Utilizados', 
                ROUND(total_pontos / 1000.0 * 10, 2) as 'Valor Disponível (R$)', 
                ultima_atualizacao as 'Última Atualização' 
            FROM saldo_clientes 
            WHERE total_pontos > 0 OR pontos_expirados > 0 OR pontos_utilizados > 0 
            ORDER BY total_pontos DESC
        """, conn)
        
        st.subheader('📋 Relação de Clientes e Pontos')
        if not df_saldos.empty:
            st.dataframe(df_saldos, use_container_width=True, hide_index=True)
        else:
            st.info('Nenhum cliente cadastrado ainda. Faça o upload do CSV de vendas.')
            
    finally:
        conn.close()

def render_upload():
    st.subheader('📤 Upload de Vendas (CSV)')
    st.markdown('''
    <div class="info-box">
    <b>📌 Formato esperado do CSV (Relatório de Vendas):</b><br>
    O arquivo deve ser exportado do seu sistema de vendas no formato <b>sem cabeçalho</b>.<br>
    <b>Colunas esperadas:</b> Código | Cliente | Valor Bruto | Desconto | <b>Valor Líquido</b> | Vendedor | Forma Pagamento<br>
    <b>Regra:</b> R$ 1,00 (líquido) = 1 ponto | 1.000 pontos = R$ 10,00 | Validade: 1 ano<br>
    <b>Obs:</b> Vendas com cliente 'CONSUMIDOR FINAL' serão ignoradas (não acumulam pontos).
    </div>
    ''', unsafe_allow_html=True)

    mes = st.selectbox('Mês de referência:', 
        ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 
         'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'], 
        index=datetime.now().month - 1
    )
    ano = st.number_input('Ano:', min_value=2020, max_value=2030, value=datetime.now().year)
    mes_ref = f'{mes} {ano}'

    uploaded_file = st.file_uploader('Escolha o arquivo CSV de vendas', type=['csv'])

    if uploaded_file is not None:
        try:
            sep = detectar_formato_csv(uploaded_file)
            uploaded_file.seek(0)
            
            try:
                df = pd.read_csv(uploaded_file, sep=sep, header=None, 
                               encoding='utf-8', on_bad_lines='skip')
            except:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, sep=sep, header=None, 
                               encoding='latin-1', on_bad_lines='skip')
            
            if df.empty:
                st.error('O arquivo CSV está vazio!')
                return

            st.success(f'Arquivo carregado! {len(df)} registros encontrados.')
            
            st.write('Pré-visualização das primeiras linhas:')
            st.dataframe(df.head(10), use_container_width=True)

            st.markdown(f'''
            <div class="success-box">
            <b>✅ Resumo do processamento:</b><br>
            • Mês de referência: <b>{mes_ref}</b><br>
            • Total de registros no arquivo: <b>{len(df)}</b><br>
            • Vendas 'CONSUMIDOR FINAL' serão ignoradas (não acumulam pontos)<br>
            • Validade dos pontos: 1 ano a partir de hoje
            </div>
            ''', unsafe_allow_html=True)

            if st.button('🚀 Processar Vendas', type='primary', use_container_width=True):
                with st.spinner('Processando vendas...'):
                    try:
                        registros, ignorados = processar_csv(df, mes_ref)
                        st.success(f'✅ {registros} vendas processadas com sucesso! ({ignorados} ignoradas)')
                        st.balloons()
                        st.session_state['refresh'] = True
                    except Exception as e:
                        st.error(f'Erro ao processar vendas: {str(e)}')
                        
        except Exception as e:
            st.error(f'Erro ao processar o arquivo: {e}')

def render_resgate():
    st.subheader('💰 Resgate de Pontos')
    conn = get_connection()
    
    try:
        df_clientes = pd.read_sql("""
            SELECT cliente, total_pontos, ROUND(total_pontos / 1000.0 * 10, 2) as valor_disponivel 
            FROM saldo_clientes 
            WHERE total_pontos > 0 
            ORDER BY total_pontos DESC
        """, conn)
        
        if df_clientes.empty:
            st.info('Nenhum cliente com saldo disponível para resgate.')
            return
            
        cliente_selecionado = st.selectbox(
            'Selecione o cliente:', 
            df_clientes['cliente'].tolist(),
            format_func=lambda x: f"{x} -- {df_clientes[df_clientes['cliente']==x]['total_pontos'].values[0]:,} pts (R$ {df_clientes[df_clientes['cliente']==x]['valor_disponivel'].values[0]:.2f})"
        )
        
        if cliente_selecionado:
            saldo = df_clientes[df_clientes['cliente']==cliente_selecionado]['total_pontos'].values[0]
            valor_disp = df_clientes[df_clientes['cliente']==cliente_selecionado]['valor_disponivel'].values[0]
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric('Saldo em Pontos', f'{saldo:,}')
            with col2:
                st.metric('Valor Disponível', f'R$ {valor_disp:,.2f}')
            
            st.markdown(f'''
            <div class="info-box">
            <b>💡 Regra de resgate:</b> A cada <b>1.000 pontos</b> você resgata <b>R$ 10,00</b>.<br>
            Seu saldo permite resgatar até <b>R$ {valor_disp:,.2f}</b>.<br>
            <b>Resgate mínimo:</b> 100 pontos
            </div>
            ''', unsafe_allow_html=True)
            
            max_pontos = int(saldo) - (int(saldo) % 100)
            
            pontos_input = st.number_input(
                'Quantidade de pontos para resgatar:', 
                min_value=100, 
                max_value=max(100, max_pontos), 
                step=100, 
                value=min(1000, max(100, max_pontos))
            )
            
            pontos_input = int(pontos_input) - (int(pontos_input) % 100)
            if pontos_input < 100:
                pontos_input = 100
                st.warning('Resgate mínimo: 100 pontos')
            
            valor_resgate = calcular_valor_resgate(pontos_input)
            st.info(f'💵 Valor do resgate: **R$ {valor_resgate:,.2f}**')
            
            observacao = st.text_input('Observação (opcional):', placeholder='Ex: Troca por produto X')
            
            if st.button('✅ Confirmar Resgate', type='primary', use_container_width=True):
                sucesso, msg = resgatar_pontos(cliente_selecionado, pontos_input, observacao)
                if sucesso:
                    st.success(msg)
                    st.balloons()
                    st.session_state['refresh'] = True
                    st.rerun()
                else:
                    st.error(msg)
                    
    finally:
        conn.close()

def render_historico():
    st.subheader('📜 Histórico Completo')
    tab1, tab2, tab3 = st.tabs(['📊 Vendas', '💰 Resgates', '⏰ Pontos a Expirar'])
    conn = get_connection()
    
    try:
        with tab1:
            df_vendas = pd.read_sql("""
                SELECT 
                    mes_referencia as 'Mês', 
                    codigo_venda as 'Código', 
                    cliente as 'Cliente', 
                    vendedor as 'Vendedor', 
                    forma_pagamento as 'Pagamento', 
                    valor_liquido as 'Valor Líquido (R$)', 
                    pontos_gerados as 'Pontos Gerados', 
                    data_expiracao as 'Data de Expiração', 
                    status as 'Status' 
                FROM vendas 
                ORDER BY data_upload DESC
            """, conn)
            
            if not df_vendas.empty:
                st.dataframe(df_vendas, use_container_width=True, hide_index=True)
                csv = df_vendas.to_csv(index=False).encode('utf-8')
                st.download_button('📥 Baixar CSV de Vendas', csv, 'historico_vendas.csv', 'text/csv')
            else:
                st.info('Nenhuma venda registrada.')
                
        with tab2:
            df_resgates = pd.read_sql("""
                SELECT 
                    data_resgate as 'Data', 
                    cliente as 'Cliente', 
                    pontos_resgatados as 'Pontos', 
                    valor_resgate as 'Valor (R$)', 
                    observacao as 'Observação' 
                FROM resgates 
                ORDER BY data_resgate DESC
            """, conn)
            
            if not df_resgates.empty:
                st.dataframe(df_resgates, use_container_width=True, hide_index=True)
                csv = df_resgates.to_csv(index=False).encode('utf-8')
                st.download_button('📥 Baixar CSV de Resgates', csv, 'historico_resgates.csv', 'text/csv')
            else:
                st.info('Nenhum resgate realizado.')
                
        with tab3:
            hoje = datetime.now().strftime('%Y-%m-%d')
            daqui_30_dias = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            
            df_expirando = pd.read_sql("""
                SELECT 
                    cliente as 'Cliente', 
                    mes_referencia as 'Mês da Venda', 
                    codigo_venda as 'Código', 
                    pontos_gerados as 'Pontos', 
                    data_expiracao as 'Data de Expiração', 
                    ROUND(pontos_gerados / 1000.0 * 10, 2) as 'Valor (R$)' 
                FROM vendas 
                WHERE status = 'ativo' 
                AND data_expiracao BETWEEN ? AND ? 
                ORDER BY data_expiracao
            """, conn, params=(hoje, daqui_30_dias))
            
            if not df_expirando.empty:
                st.warning(f'⚠️ {len(df_expirando)} registros de pontos irão expirar nos próximos 30 dias!')
                st.dataframe(df_expirando, use_container_width=True, hide_index=True)
            else:
                st.success('✅ Nenhum ponto irá expirar nos próximos 30 dias.')
                
    finally:
        conn.close()

def render_relatorios():
    st.subheader('📈 Relatórios e Análises')
    conn = get_connection()
    
    try:
        df_mes = pd.read_sql("""
           
