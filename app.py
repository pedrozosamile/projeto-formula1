
# Autora: [Samile Ferreira Pedrozo Mendes Reis]


import streamlit as st
import pandas as pd
import plotly.express as px
import os


# -----------------------------------------------------------------------------
# 1. CONFIGURAÇÃO DA PÁGINA
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Dashboard Analítico de Fórmula 1",
    page_icon="🏎️",
    layout="wide"
)


# -----------------------------------------------------------------------------
# 2. CARREGAMENTO E TRATAMENTO DOS DADOS
# -----------------------------------------------------------------------------

@st.cache_data
def carregar_e_tratar_dados():

    # Encontrar o nome correto dos ficheiros CSV
    def obter_caminho(nome_base):

        if os.path.exists(nome_base):
            return nome_base

        nome_alt = nome_base.replace(".csv", " (1).csv")

        if os.path.exists(nome_alt):
            return nome_alt

        return None

    # Ficheiros necessários para as análises
    f_races = obter_caminho("races.csv")
    f_results = obter_caminho("results.csv")
    f_drivers = obter_caminho("drivers.csv")
    f_constructors = obter_caminho("constructors.csv")
    f_circuits = obter_caminho("circuits.csv")
    f_qualifying = obter_caminho("qualifying.csv")
    f_lap_times = obter_caminho("lap_times.csv")

    ficheiros = [
        f_races,
        f_results,
        f_drivers,
        f_constructors,
        f_circuits,
        f_qualifying,
        f_lap_times
    ]

    # Verificar se todos os ficheiros foram encontrados
    if None in ficheiros:
        return None, "Alguns ficheiros CSV não foram encontrados na pasta do projeto."

    # Leitura dos ficheiros
    races = pd.read_csv(f_races)
    results = pd.read_csv(f_results)
    drivers = pd.read_csv(f_drivers)
    constructors = pd.read_csv(f_constructors)
    circuits = pd.read_csv(f_circuits)
    qualifying = pd.read_csv(f_qualifying)
    lap_times = pd.read_csv(f_lap_times)

    return {
        'races': races,
        'results': results,
        'drivers': drivers,
        'constructors': constructors,
        'circuits': circuits,
        'qualifying': qualifying,
        'lap_times': lap_times
    }, None


# Carregar os dados
dados, erro = carregar_e_tratar_dados()

if erro:
    st.error(f"⚠️ {erro}")
    st.stop()


# Separar os datasets
races = dados['races']
results = dados['results']
drivers = dados['drivers']
constructors = dados['constructors']
circuits = dados['circuits']
qualifying = dados['qualifying']
lap_times = dados['lap_times']


# -----------------------------------------------------------------------------
# 3. BARRA LATERAL
# -----------------------------------------------------------------------------

st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/3/33/F1.svg",
    use_container_width=True
)

st.sidebar.title("🏎️ Painel de F1")

st.sidebar.markdown("---")

st.sidebar.write(
    "Explore as 8 análises históricas do campeonato de Fórmula 1 "
    "através dos separadores principais."
)


# -----------------------------------------------------------------------------
# 4. CABEÇALHO PRINCIPAL
# -----------------------------------------------------------------------------

st.title("📊 Dashboard de Análise Histórica da Fórmula 1")

st.markdown(
    "Análise exploratória interativa desenvolvida em Python e Streamlit."
)


# Métricas globais
col_m1, col_m2, col_m3, col_m4 = st.columns(4)

col_m1.metric("Total de Corridas", len(races))
col_m2.metric("Total de Pilotos", len(drivers))
col_m3.metric("Total de Construtores", len(constructors))
col_m4.metric("Total de Circuitos", len(circuits))

st.markdown("---")


# -----------------------------------------------------------------------------
# 5. ESTRUTURA DE NAVEGAÇÃO POR SEPARADORES
# -----------------------------------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "🌍 1. Calendário & Circuitos",
    "🏆 2. Pilotos & Vitórias",
    "🔧 3. Construtores & Qualificação",
    "⏱️ 4. Ritmo & Fiabilidade"
])


# =============================================================================
# SEPARADOR 1: CALENDÁRIO E CIRCUITOS
# ANÁLISES 1 E 2
# =============================================================================

with tab1:

    st.header("🌍 Calendário Histórico e Geografia dos Circuitos")

    col1, col2 = st.columns(2)

    # -------------------------------------------------------------------------
    # ANÁLISE 1: EVOLUÇÃO DO NÚMERO DE CORRIDAS POR TEMPORADA
    # -------------------------------------------------------------------------

    with col1:

        st.subheader("1. Evolução do N.º de Corridas por Ano")

        corridas_por_ano = races.groupby(
            'year'
        ).size().reset_index(name='total_corridas')

        fig1 = px.line(
            corridas_por_ano,
            x='year',
            y='total_corridas',
            markers=True,
            title="Quantidade de Corridas por Temporada",
            labels={
                'year': 'Ano',
                'total_corridas': 'N.º de Corridas'
            }
        )

        st.plotly_chart(fig1, use_container_width=True)

        with st.expander("Ver Tabela de Corridas por Ano"):

            st.dataframe(
                corridas_por_ano,
                use_container_width=True
            )

    # -------------------------------------------------------------------------
    # ANÁLISE 2: DISTRIBUIÇÃO GEOGRÁFICA DOS CIRCUITOS
    # -------------------------------------------------------------------------

    with col2:

        st.subheader("2. Localização dos Circuitos Mundiais")

        # Filtrar circuitos com coordenadas válidas
        circuits_valid = circuits.dropna(
            subset=['lat', 'lng']
        )

        st.map(
            circuits_valid,
            latitude='lat',
            longitude='lng',
            zoom=1
        )

        # Contar circuitos por país
        paises_circuitos = circuits['country'].value_counts().reset_index()

        paises_circuitos.columns = [
            'País',
            'Total de Circuitos'
        ]

        with st.expander("Ver Tabela de Circuitos por País"):

            st.dataframe(
                paises_circuitos,
                use_container_width=True
            )


# =============================================================================
# SEPARADOR 2: PILOTOS E VITÓRIAS
# ANÁLISES 3 E 4
# =============================================================================

with tab2:

    st.header("🏆 Análise do Desempenho de Pilotos")

    # Juntar resultados com os dados dos pilotos
    df_vitorias = results[
        results['positionOrder'] == 1
    ].merge(
        drivers,
        on='driverId'
    )

    # -------------------------------------------------------------------------
    # ANÁLISE 3: TOP 10 PILOTOS COM MAIS VITÓRIAS
    # -------------------------------------------------------------------------

    st.subheader("3. Top 10 Pilotos com Mais Vitórias na História")

    top_pilotos = df_vitorias.groupby(
        ['forename', 'surname', 'nationality']
    ).size().reset_index(name='vitorias')

    top_pilotos['Piloto'] = (
        top_pilotos['forename'] + " " + top_pilotos['surname']
    )

    top_pilotos = top_pilotos.sort_values(
        by='vitorias',
        ascending=False
    ).head(10)

    col_p1, col_p2 = st.columns([2, 1])

    with col_p1:

        fig3 = px.bar(
            top_pilotos,
            x='Piloto',
            y='vitorias',
            color='vitorias',
            text='vitorias',
            title="Pilotos com Maior Número de Vitórias na F1",
            color_continuous_scale='Reds'
        )

        st.plotly_chart(fig3, use_container_width=True)

    with col_p2:

        st.write("📄 **Dados do Top 10**")

        st.dataframe(
            top_pilotos[['Piloto', 'nationality', 'vitorias']],
            use_container_width=True
        )

    st.markdown("---")

    # -------------------------------------------------------------------------
    # ANÁLISE 4: DISTRIBUIÇÃO DE PÓDIOS POR NACIONALIDADE
    # -------------------------------------------------------------------------

    st.subheader("4. Nacionalidades com Mais Pódios (Top 3)")

    df_podios = results[
        results['positionOrder'] <= 3
    ].merge(
        drivers,
        on='driverId'
    )

    podios_pais = df_podios.groupby(
        'nationality'
    ).size().reset_index(name='total_podios')

    podios_pais = podios_pais.sort_values(
        by='total_podios',
        ascending=False
    ).head(12)

    fig4 = px.pie(
        podios_pais,
        names='nationality',
        values='total_podios',
        title="Distribuição de Pódios por Nacionalidade do Piloto",
        hole=0.4
    )

    st.plotly_chart(fig4, use_container_width=True)

    with st.expander("Ver Tabela de Pódios por País"):

        st.dataframe(
            podios_pais,
            use_container_width=True
        )


# =============================================================================
# SEPARADOR 3: CONSTRUTORES E QUALIFICAÇÃO
# ANÁLISES 5 E 6
# =============================================================================

with tab3:

    st.header("🔧 Desempenho das Equipas e Grelha de Partida")

    col_c1, col_c2 = st.columns(2)

    # -------------------------------------------------------------------------
    # ANÁLISE 5: CONSTRUTORES COM MAIS VITÓRIAS
    # -------------------------------------------------------------------------

    with col_c1:

        st.subheader("5. Construtores com Mais Vitórias")

        df_const_vitorias = results[
            results['positionOrder'] == 1
        ].merge(
            constructors,
            on='constructorId'
        )

        top_const = df_const_vitorias.groupby(
            'name'
        ).size().reset_index(name='vitorias')

        top_const = top_const.sort_values(
            by='vitorias',
            ascending=False
        ).head(10)

        fig5 = px.bar(
            top_const,
            y='name',
            x='vitorias',
            orientation='h',
            title="Top 10 Construtores Mais Vitoriosos",
            labels={
                'name': 'Equipa',
                'vitorias': 'Vitórias'
            },
            color='vitorias',
            color_continuous_scale='Blues'
        )

        fig5.update_layout(
            yaxis={'categoryorder': 'total ascending'}
        )

        st.plotly_chart(fig5, use_container_width=True)

        with st.expander("Ver Tabela de Construtores"):

            st.dataframe(
                top_const,
                use_container_width=True
            )

    # -------------------------------------------------------------------------
    # ANÁLISE 6: POSIÇÃO DE PARTIDA VS. POSIÇÃO FINAL
    # -------------------------------------------------------------------------

    with col_c2:

        st.subheader("6. Posição de Partida vs. Posição Final")

        # Filtrar dados válidos
        df_grid_finish = results[
            (results['grid'] > 0) &
            (results['positionOrder'] > 0)
        ]

        fig6 = px.box(
            df_grid_finish[df_grid_finish['grid'] <= 10],
            x='grid',
            y='positionOrder',
            title="Impacto do Top 10 da Grelha na Posição Final da Corrida",
            labels={
                'grid': 'Posição de Partida',
                'positionOrder': 'Posição Final'
            }
        )

        # Inverter o eixo para mostrar o primeiro lugar no topo
        fig6.update_layout(
            yaxis={'autorange': 'reversed'}
        )

        st.plotly_chart(fig6, use_container_width=True)

        with st.expander("Ver Tabela de Posições"):

            st.dataframe(
                df_grid_finish[['grid', 'positionOrder']].head(100),
                use_container_width=True
            )


# =============================================================================
# SEPARADOR 4: RITMO E FIABILIDADE
# ANÁLISES 7 E 8
# =============================================================================

with tab4:

    st.header("⏱️ Análise de Qualificação e Ritmo das Corridas")

    # -------------------------------------------------------------------------
    # ANÁLISE 7: PILOTOS COM MAIS POLE POSITIONS
    # -------------------------------------------------------------------------

    st.subheader("7. Pilotos com Mais Pole Positions")

    # Selecionar os pilotos que ficaram em primeiro lugar na qualificação
    df_pole = qualifying[
        qualifying['position'] == 1
    ].merge(
        drivers,
        on='driverId'
    )

    # Contar o número de pole positions por piloto
    pole_pilotos = df_pole.groupby(
        ['forename', 'surname']
    ).size().reset_index(name='pole_positions')

    # Criar coluna com o nome completo do piloto
    pole_pilotos['Piloto'] = (
        pole_pilotos['forename'] + " " + pole_pilotos['surname']
    )

    # Ordenar e selecionar os 10 pilotos com mais pole positions
    pole_pilotos = pole_pilotos.sort_values(
        by='pole_positions',
        ascending=False
    ).head(10)

    col_q1, col_q2 = st.columns(2)

    with col_q1:

        fig7 = px.bar(
            pole_pilotos,
            x='Piloto',
            y='pole_positions',
            title="Top 10 Pilotos com Mais Pole Positions",
            labels={
                'Piloto': 'Piloto',
                'pole_positions': 'N.º de Pole Positions'
            },
            text='pole_positions'
        )

        st.plotly_chart(fig7, use_container_width=True)

    with col_q2:

        st.write("📄 **Dados das Pole Positions**")

        st.dataframe(
            pole_pilotos[['Piloto', 'pole_positions']],
            use_container_width=True
        )

    st.markdown("---")

    # -------------------------------------------------------------------------
    # ANÁLISE 8: EVOLUÇÃO DO TEMPO MÉDIO POR VOLTA
    # -------------------------------------------------------------------------

    st.subheader("8. Evolução do Tempo Médio por Volta")

    st.write(
        "Selecione uma corrida para analisar a evolução "
        "do tempo médio realizado pelos pilotos em cada volta."
    )

    # Criar lista de corridas com nome e ano
    lista_corridas = races[
        ['raceId', 'name', 'year']
    ].drop_duplicates()

    lista_corridas = lista_corridas.sort_values(
        by='year',
        ascending=False
    )

    # Criar opções para selecionar uma corrida
    opcoes_corridas = {
        f"{linha['name']} ({linha['year']})": linha['raceId']
        for _, linha in lista_corridas.iterrows()
    }

    corrida_escolhida = st.selectbox(
        "Escolha uma corrida:",
        options=list(opcoes_corridas.keys())
    )

    # Obter o ID da corrida selecionada
    corrida_id = opcoes_corridas[corrida_escolhida]

    # Filtrar os tempos por volta da corrida selecionada
    df_tempos = lap_times[
        lap_times['raceId'] == corrida_id
    ].copy()

    # Garantir que os tempos estão em formato numérico
    df_tempos['milliseconds'] = pd.to_numeric(
        df_tempos['milliseconds'],
        errors='coerce'
    )

    df_tempos = df_tempos.dropna(
        subset=['milliseconds', 'lap']
    )

    # Calcular o tempo médio por volta
    tempo_por_volta = df_tempos.groupby(
        'lap'
    )['milliseconds'].mean().reset_index()

    # Converter milissegundos para segundos
    tempo_por_volta['tempo_segundos'] = (
        tempo_por_volta['milliseconds'] / 1000
    )

    # Criar gráfico da evolução dos tempos
    fig8 = px.line(
        tempo_por_volta,
        x='lap',
        y='tempo_segundos',
        markers=True,
        title=f"Evolução do Tempo Médio por Volta - {corrida_escolhida}",
        labels={
            'lap': 'Número da Volta',
            'tempo_segundos': 'Tempo Médio (segundos)'
        }
    )

    st.plotly_chart(fig8, use_container_width=True)

    # Apresentar tabela com os tempos médios
    with st.expander("Ver Tabela dos Tempos por Volta"):

        tabela_tempos = tempo_por_volta[
            ['lap', 'tempo_segundos']
        ].copy()

        tabela_tempos['tempo_segundos'] = (
            tabela_tempos['tempo_segundos'].round(3)
        )

        st.dataframe(
            tabela_tempos,
            use_container_width=True
        )
