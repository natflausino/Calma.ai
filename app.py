import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio


# ======================================================
#  CALMA.AI — PAINEL DE SAÚDE MENTAL (FIAP GLOBAL SOLUTION)
# ======================================================

st.set_page_config(
    page_title="Calma.ai – Painel de Saúde Mental",
    page_icon="🧠",
    layout="wide"
)


pio.templates["calma_theme"] = dict(
    layout=dict(
        font=dict(family="Inter, system-ui, sans-serif", size=14, color="#0f172a"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.7)",
        colorway=["#1E6F78", "#4FD1C5", "#0EA5E9", "#22C55E", "#FACC15", "#EF4444"],
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter, sans-serif"),
        xaxis=dict(showgrid=True, gridcolor="rgba(148, 163, 184,0.2)", zeroline=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(148, 163, 184,0.2)", zeroline=False),
        margin=dict(l=40, r=40, t=40, b=40),
    )
)
pio.templates.default = "calma_theme"


st.markdown(
    """
<style>
/* Fundo geral */
.stApp {
    background: radial-gradient(circle at 0% 0%, #E0FBFC 0, #F5FAFA 40%, #FFFFFF 100%);
}

/* Container principal */
.block-container {
    padding-top: 1.25rem !important;
    padding-bottom: 2rem !important;
    max-width: 1300px;
}

/* Hero */
.calma-hero {
    padding: 1.7rem 2.2rem;
    border-radius: 22px;
    background: linear-gradient(130deg, #1E6F78, #234E52, #285E61);
    color: white;
    box-shadow: 0 22px 48px rgba(15, 23, 42, 0.45);
    margin-bottom: 1.7rem;
}
.calma-hero h1 {
    font-size: 2.4rem;
    font-weight: 700;
    margin-bottom: 0.3rem;
}
.calma-hero p {
    font-size: 0.98rem;
    opacity: 0.95;
}

/* Pílula de destaque */
.calma-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    background-color: rgba(226, 252, 239, 0.16);
    border: 1px solid rgba(226, 252, 239, 0.45);
    font-size: 0.76rem;
    margin-bottom: 0.55rem;
}

/* Cards de métricas */
.metric-card {
    padding: 0.95rem 1.1rem;
    border-radius: 16px;
    background: rgba(255,255,255,0.92);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(15,23,42,0.04);
    box-shadow: 0 14px 32px rgba(15,23,42,0.12);
    margin-bottom: 0.9rem;
}
.metric-label {
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748B;
    margin-bottom: 0.1rem;
}
.metric-value {
    font-size: 1.7rem;
    font-weight: 700;
    color: #1E6F78;
    margin-bottom: 0.1rem;
}
.metric-sub {
    font-size: 0.78rem;
    color: #94A3B8;
}

/* Títulos de seção */
.section-title {
    font-size: 1.35rem;
    font-weight: 600;
    color: #0f172a;
    margin-bottom: 0.05rem;
}
.section-subtitle {
    font-size: 0.85rem;
    color: #64748B;
    margin-bottom: 0.7rem;
}

/* Badge suave */
.calma-badge-soft {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.26rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    background-color: #E6FFFA;
    color: #1E6F78;
    border: 1px solid rgba(34,197,94,0.18);
}

/* Tabs mais limpos */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.3rem;
}
.stTabs [data-baseweb="tab"] {
    padding: 0.35rem 0.8rem;
    border-radius: 999px;
    background-color: rgba(148, 163, 184, 0.06);
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: #E6FFFA;
    color: #1E6F78;
}

</style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    df_local = pd.read_csv("calma_ai_base.csv")
    return df_local

df = load_data()


def classify_burnout_risk(row):
    s = row["estresse_semanal"]
    e = row["exaustao_emocional"]
    d = row["distanciamento"]
    ef = row["eficacia_reduzida"]
    score = 0.3 * s + 0.3 * e + 0.2 * d + 0.2 * ef
    if score >= 7.5:
        return "Alto"
    elif score >= 5:
        return "Moderado"
    else:
        return "Baixo"

df["risco_burnout"] = df.apply(classify_burnout_risk, axis=1)
df["alto_estresse"] = df["estresse_semanal"] >= 7
df["sono_ruim"] = df["qualidade_sono"] <= 4


def metric_card(label, value, subtitle="", suffix="", emoji=""):
    html = f"""
    <div class="metric-card">
        <div class="metric-label">{emoji} {label}</div>
        <div class="metric-value">{value}{suffix}</div>
        <div class="metric-sub">{subtitle}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def section_header(title, subtitle=""):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def gerar_insights_gerais(df_in):
    insights = []

    burn_area = (
        pd.crosstab(df_in["area"], df_in["risco_burnout"], normalize="index") * 100
    )
    if "Alto" in burn_area.columns:
        top_area = burn_area["Alto"].idxmax()
        val = burn_area["Alto"].max()
        insights.append(f"• A área **{top_area}** concentra a maior proporção de risco **ALTO** de burnout ({val:.1f}%).")

    mod = df_in.groupby("modelo_trabalho")["estresse_semanal"].mean()
    mod_crit = mod.idxmax()
    insights.append(
        f"• Colaboradores em modelo de trabalho **{mod_crit}** apresentam o maior nível médio de estresse ({mod[mod_crit]:.1f} / 10)."
    )


    pct_sono_ruim = df_in["sono_ruim"].mean() * 100
    insights.append(
        f"• Cerca de **{pct_sono_ruim:.1f}%** dos colaboradores relatam **qualidade de sono ruim** (≤ 4/10), o que se conecta diretamente com níveis elevados de estresse."
    )

    return insights



col_logo, col_hero = st.columns([1, 3])

with col_logo:
    st.image("logo/Logo.png", use_container_width=True)

with col_hero:
    st.markdown(
        """
        <div class="calma-hero">
            <div class="calma-pill">
                <span>🧠 Calma.ai</span>
                <span>Monitor de Saúde Mental Corporativa</span>
            </div>
            <h1>Painel Analítico de Saúde Mental – RH & Liderança</h1>
            <p>
                Este painel simula como o Calma.ai pode apoiar empresas a acompanhar níveis de estresse, risco de burnout,
                engajamento com bem-estar e impactos em produtividade, usando uma base fictícia de colaboradores.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------ #

tabs = st.tabs(
    [
        "Visão Geral",
        "Estresse & Burnout",
        "Produtividade & Absenteísmo",
        "Bem-estar & Calma.ai",
        "Times & Cargos",
        "Exploração Livre",
    ]
)

with tabs[0]:
    total = len(df)
    pct_estresse = df["alto_estresse"].mean() * 100
    pct_burnout = (df["risco_burnout"] == "Alto").mean() * 100
    pct_sono = df["sono_ruim"].mean() * 100
    nps = df["nps_empresa"].mean()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Colaboradores na base", total, "Amostra analisada", emoji="👥")
    with c2:
        metric_card(
            "% com alto estresse",
            f"{pct_estresse:.1f}",
            "≥ 7/10 na escala semanal",
            suffix="%",
            emoji="🔥",
        )
    with c3:
        metric_card(
            "% risco ALTO de burnout",
            f"{pct_burnout:.1f}",
            "Combinação de estresse, exaustão e distanciamento",
            suffix="%",
            emoji="🚨",
        )
    with c4:
        metric_card(
            "NPS médio da empresa",
            f"{nps:.1f}",
            "Percepção geral do colaborador",
            emoji="⭐",
        )


    section_header(
        "Mapa geral de risco",
        "Distribuição de burnout e estresse por área da organização.",
    )

    burnout_counts = (
        df["risco_burnout"]
        .value_counts()
        .reindex(["Baixo", "Moderado", "Alto"])
        .fillna(0)
        .reset_index()
    )
    burnout_counts.columns = ["Risco", "Qtd"]

    fig_pie = px.pie(
        burnout_counts,
        names="Risco",
        values="Qtd",
        hole=0.55,
        color="Risco",
        color_discrete_map={
            "Baixo": "#22C55E",
            "Moderado": "#FACC15",
            "Alto": "#EF4444",
        },
    )
    fig_pie.update_traces(textinfo="percent+label")

    estresse_area = df.groupby("area", as_index=False)["estresse_semanal"].mean()
    fig_area = px.bar(
        estresse_area.sort_values("estresse_semanal", ascending=False),
        x="area",
        y="estresse_semanal",
        color="estresse_semanal",
        color_continuous_scale=["#E6FFFA", "#1E6F78"],
    )
    fig_area.update_traces(marker=dict(line=dict(color="rgba(15,23,42,0.12)")))
    fig_area.update_layout(xaxis_title="Área", yaxis_title="Estresse médio (0–10)")

    g1, g2 = st.columns((1.1, 1))
    with g1:
        st.plotly_chart(fig_pie, use_container_width=True)
    with g2:
        st.plotly_chart(fig_area, use_container_width=True)

    section_header(
        "Insights automáticos para RH",
        "Resumo em linguagem de negócio a partir dos dados da base.",
    )
    insights = gerar_insights_gerais(df)
    st.markdown(
        "\n".join(insights) if insights else "Nenhum insight relevante encontrado."
    )


with tabs[1]:
    section_header(
        "Estresse & Burnout",
        "Entenda a carga emocional dos times e identifique grupos com maior risco.",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card(
            "Estresse médio",
            f"{df['estresse_semanal'].mean():.1f}",
            "Escala de 0 a 10",
            emoji="🔥",
        )
    with c2:
        metric_card(
            "% com sono ruim",
            f"{df['sono_ruim'].mean()*100:.1f}",
            "Qualidade do sono ≤ 4/10",
            suffix="%",
            emoji="😴",
        )
    with c3:
        metric_card(
            "Horas extras (média)",
            f"{df['horas_extras_semana'].mean():.1f}",
            "Horas extras por semana",
            emoji="⏱️",
        )

    c4, c5 = st.columns(2)

    with c4:
        section_header("Distribuição de estresse semanal")
        fig_hist = px.histogram(
            df,
            x="estresse_semanal",
            nbins=10,
            color_discrete_sequence=["#1E6F78"],
        )
        fig_hist.update_traces(
            marker=dict(line=dict(color="rgba(15,23,42,0.15)"), opacity=0.9)
        )
        fig_hist.update_layout(
            xaxis_title="Estresse semanal (0–10)",
            yaxis_title="Qtd de colaboradores",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with c5:
        section_header("Estresse médio por modelo de trabalho")
        estresse_modelo = df.groupby("modelo_trabalho", as_index=False)[
            "estresse_semanal"
        ].mean()
        fig_modelo = px.bar(
            estresse_modelo.sort_values("estresse_semanal", ascending=False),
            x="modelo_trabalho",
            y="estresse_semanal",
            color="modelo_trabalho",
        )
        fig_modelo.update_layout(
            xaxis_title="Modelo de trabalho", yaxis_title="Estresse médio"
        )
        st.plotly_chart(fig_modelo, use_container_width=True)

    section_header(
        "Risco de burnout por área",
        "Proporção de colaboradores em cada faixa de risco dentro de cada área.",
    )
    burnout_area = pd.crosstab(df["area"], df["risco_burnout"], normalize="index") * 100
    burnout_area = (
        burnout_area[["Baixo", "Moderado", "Alto"]]
        .reset_index()
        .melt(id_vars="area", var_name="Risco", value_name="Percentual")
    )

    fig_burn = px.bar(
        burnout_area,
        x="area",
        y="Percentual",
        color="Risco",
        barmode="stack",
        color_discrete_map={
            "Baixo": "#22C55E",
            "Moderado": "#FACC15",
            "Alto": "#EF4444",
        },
    )
    fig_burn.update_layout(
        xaxis_title="Área", yaxis_title="% de colaboradores", legend_title="Risco"
    )
    st.plotly_chart(fig_burn, use_container_width=True)

with tabs[2]:
    section_header(
        "Produtividade & Absenteísmo",
        "Relacione aspectos emocionais com entregas, presenças e afastamentos.",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card(
            "Entregas no prazo (média)",
            f"{df['entregas_no_prazo'].mean():.1f}",
            "Percentual médio de entregas no prazo",
            suffix="%",
            emoji="📈",
        )
    with c2:
        metric_card(
            "Absenteísmo (médio)",
            f"{df['absenteismo_dias_mes'].mean():.2f}",
            "Dias de ausência por mês",
            emoji="🏥",
        )
    with c3:
        metric_card(
            "% com afastamento 12m",
            f"{(df['afastamento_12m']=='sim').mean()*100:.1f}",
            "Colaboradores com afastamento recente",
            suffix="%",
            emoji="🚑",
        )

    c4, c5 = st.columns(2)

    with c4:
        section_header("Absenteísmo médio por área")
        abs_area = df.groupby("area", as_index=False)["absenteismo_dias_mes"].mean()
        fig_abs = px.bar(
            abs_area.sort_values("absenteismo_dias_mes", ascending=False),
            x="area",
            y="absenteismo_dias_mes",
            color="absenteismo_dias_mes",
            color_continuous_scale=["#FEF3C7", "#F97316"],
        )
        fig_abs.update_layout(
            xaxis_title="Área", yaxis_title="Absenteísmo (dias/mês)"
        )
        st.plotly_chart(fig_abs, use_container_width=True)

    with c5:
        section_header("Quedas de performance por risco de burnout")
        perf_burnout = df.groupby("risco_burnout", as_index=False)[
            "quedas_performance"
        ].mean()
        perf_burnout = perf_burnout.set_index("risco_burnout").reindex(
            ["Baixo", "Moderado", "Alto"]
        ).reset_index()
        fig_perf = px.bar(
            perf_burnout,
            x="risco_burnout",
            y="quedas_performance",
            color="risco_burnout",
            color_discrete_map={
                "Baixo": "#22C55E",
                "Moderado": "#FACC15",
                "Alto": "#EF4444",
            },
        )
        fig_perf.update_layout(
            xaxis_title="Risco de burnout",
            yaxis_title="Quedas de performance (média)",
            showlegend=False,
        )
        st.plotly_chart(fig_perf, use_container_width=True)

with tabs[3]:
    section_header(
        "Bem-estar & Calma.ai",
        "Nível de engajamento com iniciativas de saúde mental e uso do Calma.ai.",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card(
            "Uso de apps de apoio",
            f"{df['uso_app_psicologico'].mean():.1f}",
            "Intensidade de uso (0–10)",
            emoji="📱",
        )
    with c2:
        metric_card(
            "Consumo de conteúdos",
            f"{df['acesso_conteudos'].mean():.1f}",
            "Acesso a conteúdos de bem-estar",
            emoji="📚",
        )
    with c3:
        metric_card(
            "% que usam o Calma.ai",
            f"{(df['uso_calma_ai']=='sim').mean()*100:.1f}",
            "Adesão à solução",
            suffix="%",
            emoji="💚",
        )

    section_header("Uso do Calma.ai por risco de burnout")
    usa_calma = pd.crosstab(df["risco_burnout"], df["uso_calma_ai"], normalize="index") * 100
    usa_calma = usa_calma.reset_index().melt(
        id_vars="risco_burnout", var_name="Uso", value_name="Percentual"
    )

    fig_usa = px.bar(
        usa_calma,
        x="risco_burnout",
        y="Percentual",
        color="Uso",
        barmode="group",
        color_discrete_map={"sim": "#22C55E", "nao": "#CBD5F5"},
    )
    fig_usa.update_layout(
        xaxis_title="Risco de burnout", yaxis_title="% de colaboradores"
    )
    st.plotly_chart(fig_usa, use_container_width=True)


with tabs[4]:
    section_header(
        "Times & Cargos",
        "Aprofunde por recortes organizacionais específicos.",
    )

    c1, c2 = st.columns(2)
    with c1:
        area_sel = st.selectbox(
            "Filtrar por área", ["(Todas)"] + sorted(df["area"].unique())
        )
    with c2:
        cargo_sel = st.selectbox(
            "Filtrar por cargo", ["(Todos)"] + sorted(df["cargo"].unique())
        )

    filtro = df.copy()
    if area_sel != "(Todas)":
        filtro = filtro[filtro["area"] == area_sel]
    if cargo_sel != "(Todos)":
        filtro = filtro[filtro["cargo"] == cargo_sel]

    st.markdown(
        f'<div class="calma-badge-soft">🎯 {len(filtro)} colaboradores no filtro atual</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    c3, c4, c5, c6 = st.columns(4)
    with c3:
        metric_card(
            "Estresse médio",
            f"{filtro['estresse_semanal'].mean():.1f}",
            emoji="🔥",
        )
    with c4:
        metric_card(
            "% burnout alto",
            f"{(filtro['risco_burnout']=='Alto').mean()*100:.1f}",
            suffix="%",
            emoji="🚨",
        )
    with c5:
        metric_card(
            "Absenteísmo",
            f"{filtro['absenteismo_dias_mes'].mean():.2f}",
            "dias/mês",
            emoji="🏥",
        )
    with c6:
        metric_card(
            "NPS médio",
            f"{filtro['nps_empresa'].mean():.1f}",
            emoji="⭐",
        )

    st.dataframe(
        filtro[
            [
                "id_colaborador",
                "area",
                "cargo",
                "modelo_trabalho",
                "estresse_semanal",
                "exaustao_emocional",
                "risco_burnout",
                "entregas_no_prazo",
                "absenteismo_dias_mes",
                "uso_calma_ai",
                "nps_empresa",
            ]
        ],
        use_container_width=True,
    )


with tabs[5]:
    section_header(
        "Exploração livre da base",
        "Filtre, explore e exporte os dados para análises adicionais.",
    )

    with st.expander("Filtros"):
        areas_sel = st.multiselect(
            "Área", sorted(df["area"].unique()), help="Deixe vazio para considerar todas."
        )
        modelos_sel = st.multiselect(
            "Modelo de trabalho",
            sorted(df["modelo_trabalho"].unique()),
        )
        riscos_sel = st.multiselect(
            "Risco de burnout", ["Baixo", "Moderado", "Alto"]
        )

    filtro = df.copy()
    if areas_sel:
        filtro = filtro[filtro["area"].isin(areas_sel)]
    if modelos_sel:
        filtro = filtro[filtro["modelo_trabalho"].isin(modelos_sel)]
    if riscos_sel:
        filtro = filtro[filtro["risco_burnout"].isin(riscos_sel)]

    st.markdown(
        f'<div class="calma-badge-soft">📋 {len(filtro)} registros após filtros</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(filtro, use_container_width=True)

    st.download_button(
        "⬇️ Baixar CSV filtrado",
        filtro.to_csv(index=False).encode("utf-8"),
        file_name="calma_ai_filtrado.csv",
        mime="text/csv",
    )

# ------------------------------------------------------ #

st.markdown("---")
st.caption(
    "Calma.ai – Protótipo de Saúde Mental Corporativa • Global Solution FIAP • Desenvolvido por GitPush&Reza"
)
