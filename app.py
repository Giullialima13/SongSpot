from pathlib import Path
import sys
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
from src.recommender import MusicRecommender, load_data

st.set_page_config(
    page_title="SongSpot — Descubra música pelo som",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Claro"

qp = st.query_params
if "theme" in qp and qp["theme"] in ("light", "dark"):
    st.session_state.theme_mode = "Escuro" if qp["theme"] == "dark" else "Claro"

is_dark = st.session_state.theme_mode == "Escuro"

if is_dark:
    bg_app = "#121510"
    bg_card = "#1A1F17"
    bg_soft = "#22291E"
    bg_banner = "#263120"
    bg_row_alt = "#161B13"
    ink_main = "#F2F0E8"
    ink_muted = "#A8B0A2"
    border_col = "#2E3828"
    accent = "#7E9A6A"
    accent_hover = "#93B27E"
    btn_ink = "#11150E"
else:
    bg_app = "#F6F4EE"
    bg_card = "#FAF9F5"
    bg_soft = "#EFECE4"
    bg_banner = "#E9EDE2"
    bg_row_alt = "#F1EFE8"
    ink_main = "#1C1D1A"
    ink_muted = "#666860"
    border_col = "#E3DFD5"
    accent = "#2D3A24"
    accent_hover = "#1E2818"
    btn_ink = "#FAF9F5"

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html {{
        scroll-behavior: smooth;
    }}

    :root {{
        --bg-app: {bg_app};
        --bg-card: {bg_card};
        --bg-soft: {bg_soft};
        --bg-banner: {bg_banner};
        --bg-row-alt: {bg_row_alt};
        --ink-main: {ink_main};
        --ink-muted: {ink_muted};
        --border-col: {border_col};
        --accent: {accent};
        --accent-hover: {accent_hover};
        --btn-ink: {btn_ink};
    }}

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background-color: var(--bg-app) !important;
        color: var(--ink-main) !important;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    #MainMenu, footer, [data-testid="stHeader"], section[data-testid="stSidebar"] {{
        display: none !important;
    }}

    .block-container {{
        max-width: 1120px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
    }}

    .ss-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        padding-bottom: 1.15rem;
        margin-bottom: 1.8rem;
        border-bottom: 1px solid var(--border-col);
        flex-wrap: wrap;
    }}
    .ss-brand {{
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 1.9rem;
        line-height: 1;
        color: var(--ink-main) !important;
        text-decoration: none !important;
    }}
    .ss-nav-group {{
        display: flex;
        align-items: center;
        gap: 1.5rem;
        flex-wrap: wrap;
    }}
    .ss-nav-link {{
        font-size: 0.9rem;
        font-weight: 500;
        color: var(--ink-muted) !important;
        text-decoration: none !important;
        padding: 0.25rem 0;
        border-bottom: 2px solid transparent;
        transition: color 0.18s ease, border-color 0.18s ease;
    }}
    .ss-nav-link:hover {{
        color: var(--ink-main) !important;
        border-bottom-color: var(--accent);
    }}
    .ss-theme-pill {{
        font-size: 0.82rem;
        font-weight: 600;
        color: var(--ink-main) !important;
        background-color: var(--bg-card);
        border: 1px solid var(--border-col);
        border-radius: 999px;
        padding: 0.35rem 0.9rem;
        text-decoration: none !important;
        transition: transform 0.18s ease, border-color 0.18s ease;
    }}
    .ss-theme-pill:hover {{
        transform: scale(1.03);
        border-color: var(--accent);
    }}

    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] span,
    .stRadio label,
    .stCheckbox label,
    .stMarkdown p {{
        color: var(--ink-main) !important;
    }}

    .stTextInput input {{
        background-color: var(--bg-card) !important;
        color: var(--ink-main) !important;
        border: 1px solid var(--border-col) !important;
        border-radius: 8px !important;
    }}
    .stTextInput input::placeholder {{
        color: var(--ink-muted) !important;
        opacity: 1 !important;
    }}

    [data-baseweb="select"] > div {{
        background-color: var(--bg-card) !important;
        color: var(--ink-main) !important;
        border: 1px solid var(--border-col) !important;
        border-radius: 8px !important;
    }}
    [data-baseweb="select"] span,
    [data-baseweb="select"] div {{
        color: var(--ink-main) !important;
    }}
    [data-baseweb="select"] svg {{
        fill: var(--ink-main) !important;
    }}

    div.stButton > button,
    div.stDownloadButton > button {{
        background-color: var(--accent) !important;
        color: var(--btn-ink) !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.55rem 1rem !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        width: 100% !important;
        white-space: nowrap !important;
        transition: transform 0.2s ease, background-color 0.2s ease !important;
    }}
    div.stButton > button:hover,
    div.stDownloadButton > button:hover {{
        background-color: var(--accent-hover) !important;
        transform: scale(1.02) !important;
    }}
    div.stButton > button *,
    div.stDownloadButton > button * {{
        color: var(--btn-ink) !important;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-col) !important;
        border-radius: 14px !important;
        padding: 1.25rem !important;
        transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease, box-shadow 0.24s ease !important;
    }}
    [data-testid="stVerticalBlockBorderWrapper"]:hover {{
        transform: scale(1.015) !important;
        border-color: var(--accent) !important;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.08) !important;
    }}

    .hero-kicker {{
        font-size: 0.72rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--ink-muted) !important;
        font-weight: 700;
        margin-bottom: 0.35rem;
    }}
    .hero-title {{
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 3.3rem;
        line-height: 1.05;
        font-weight: 400;
        color: var(--ink-main) !important;
        margin: 0 0 0.65rem 0;
    }}
    .hero-subtitle {{
        font-size: 1rem;
        color: var(--ink-muted) !important;
        max-width: 680px;
        margin-bottom: 1.6rem;
        line-height: 1.5;
    }}
    .ss-heading {{
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 1.55rem;
        font-weight: 400;
        margin: 0 0 0.85rem 0;
        color: var(--ink-main) !important;
    }}
    .ss-muted {{
        font-size: 0.85rem;
        color: var(--ink-muted) !important;
        margin-bottom: 1rem;
    }}

    .ref-banner {{
        background-color: var(--bg-banner);
        border-radius: 10px;
        padding: 0.95rem 1.05rem;
        margin-bottom: 1rem;
        transition: transform 0.2s ease;
    }}
    .ref-banner:hover {{
        transform: scale(1.015);
    }}
    .ref-tag {{
        font-size: 0.66rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--accent) !important;
        font-weight: 700;
        margin-bottom: 0.15rem;
    }}
    .ref-name {{
        font-weight: 700;
        font-size: 1.02rem;
        color: var(--ink-main) !important;
    }}
    .ref-artist {{
        font-size: 0.85rem;
        color: var(--ink-muted) !important;
    }}

    .metrics-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.75rem;
    }}
    .metric-box {{
        background-color: var(--bg-app);
        border: 1px solid var(--border-col);
        border-radius: 10px;
        padding: 0.85rem 0.95rem;
        transition: transform 0.22s ease, border-color 0.22s ease;
    }}
    .metric-box:hover {{
        transform: scale(1.04);
        border-color: var(--accent);
    }}
    .metric-label {{
        font-size: 0.78rem;
        color: var(--ink-muted) !important;
        margin-bottom: 0.25rem;
    }}
    .metric-val {{
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--ink-main) !important;
        margin-bottom: 0.45rem;
    }}
    .bar-track {{
        width: 100%;
        height: 4px;
        background-color: var(--border-col);
        border-radius: 99px;
        overflow: hidden;
    }}
    .bar-fill {{
        height: 100%;
        background-color: var(--accent);
        border-radius: 99px;
    }}

    .helper-box {{
        background-color: var(--bg-soft);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin-top: 1rem;
        font-size: 0.82rem;
        color: var(--ink-muted) !important;
        line-height: 1.45;
    }}
    .helper-box strong {{
        color: var(--ink-main) !important;
    }}

    .neighbor-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.65rem 0.8rem;
        border-radius: 8px;
        margin-bottom: 0.35rem;
        transition: transform 0.18s ease, background-color 0.18s ease;
    }}
    .neighbor-row:nth-child(odd) {{
        background-color: var(--bg-row-alt);
    }}
    .neighbor-row:hover {{
        transform: scale(1.02);
        background-color: var(--bg-banner);
    }}
    .neighbor-left {{
        display: flex;
        align-items: baseline;
        gap: 0.7rem;
        min-width: 0;
    }}
    .neighbor-idx {{
        font-size: 0.76rem;
        color: var(--ink-muted) !important;
        font-variant-numeric: tabular-nums;
    }}
    .neighbor-title {{
        font-size: 0.9rem;
        font-weight: 700;
        color: var(--ink-main) !important;
        word-break: break-word;
    }}
    .neighbor-sub {{
        font-size: 0.78rem;
        color: var(--ink-muted) !important;
        word-break: break-word;
    }}
    .neighbor-dist {{
        font-size: 0.8rem;
        color: var(--ink-muted) !important;
        font-variant-numeric: tabular-nums;
        margin-left: 0.75rem;
        flex-shrink: 0;
    }}

    .steps-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem;
        margin-bottom: 1.5rem;
    }}
    .step-card {{
        background-color: var(--bg-card);
        border: 1px solid var(--border-col);
        border-radius: 12px;
        padding: 1.25rem;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    }}
    .step-card:hover {{
        transform: scale(1.03);
        border-color: var(--accent);
        box-shadow: 0 10px 22px rgba(0, 0, 0, 0.08);
    }}
    .step-num {{
        font-size: 0.72rem;
        color: var(--ink-muted) !important;
        margin-bottom: 0.4rem;
    }}
    .step-title {{
        font-weight: 700;
        font-size: 0.98rem;
        margin-bottom: 0.4rem;
        color: var(--ink-main) !important;
    }}
    .step-desc {{
        font-size: 0.83rem;
        color: var(--ink-muted) !important;
        line-height: 1.48;
    }}

    .manifesto-box {{
        background-color: #1E2818 !important;
        color: #F6F4EE !important;
        border: 1px solid var(--border-col);
        border-radius: 16px;
        padding: 2.2rem;
        margin-top: 1.2rem;
        margin-bottom: 1.8rem;
        transition: transform 0.24s ease, box-shadow 0.24s ease;
    }}
    .manifesto-box:hover {{
        transform: scale(1.012);
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.14);
    }}
    .manifesto-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.8rem;
        align-items: center;
    }}
    .manifesto-kicker {{
        font-size: 0.68rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #B7C2AE !important;
        margin-bottom: 0.5rem;
    }}
    .manifesto-quote {{
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 2.3rem;
        line-height: 1.12;
        font-weight: 400;
        color: #FFFFFF !important;
    }}
    .manifesto-item-title {{
        font-weight: 700;
        font-size: 0.92rem;
        color: #FFFFFF !important;
        margin-bottom: 0.25rem;
    }}
    .manifesto-item-text {{
        font-size: 0.83rem;
        color: #CBD3C4 !important;
        line-height: 1.45;
        margin-bottom: 1rem;
    }}

    @media (max-width: 900px) {{
        .metrics-grid, .steps-grid, .manifesto-grid {{
            grid-template-columns: 1fr !important;
        }}
        .hero-title {{
            font-size: 2.45rem !important;
        }}
    }}
    @media (max-width: 640px) {{
        .block-container {{
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
            padding-top: 1rem !important;
        }}
        .hero-title {{
            font-size: 2.05rem !important;
        }}
        .manifesto-box {{
            padding: 1.1rem !important;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover,
        .step-card:hover, .metric-box:hover, .neighbor-row:hover, .manifesto-box:hover {{
            transform: none !important;
        }}
        .manifesto-quote {{
            font-size: 1.75rem !important;
        }}
    }}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def get_data():
    return load_data()


@st.cache_resource
def get_model(_df, _version="v7"):
    return MusicRecommender(_df)


data_path = Path("data/spotify_dataset_full.csv")
if not data_path.exists():
    st.error("Dataset não encontrado em data/spotify_dataset_full.csv")
    st.stop()

df = get_data()
model = get_model(df, _version="v7")

if not hasattr(model, "generate_playlist"):
    st.cache_resource.clear()
    model = get_model(df, _version="v7")

theme_slug = "dark" if is_dark else "light"
next_theme_param = "light" if is_dark else "dark"
next_theme_label = "Modo Claro" if is_dark else "Modo Escuro"

st.markdown(f"""
<header class="ss-header" id="topo">
    <a class="ss-brand" href="#descobrir">SongSpot</a>
    <div class="ss-nav-group">
        <a class="ss-nav-link" href="#descobrir">Descobrir</a>
        <a class="ss-nav-link" href="#como-funciona">Como funciona</a>
        <a class="ss-nav-link" href="#sobre-projeto">Sobre</a>
        <a class="ss-theme-pill" href="?theme={next_theme_param}" target="_self">{next_theme_label}</a>
    </div>
</header>
""", unsafe_allow_html=True)

st.markdown("""
<div id="descobrir"></div>
""", unsafe_allow_html=True)

col_left, col_right = st.columns([1, 1.15], gap="large")

with col_left:
    with st.container(border=True):
        st.markdown('<div class="ss-heading">Escolha a referência</div>', unsafe_allow_html=True)

        rec_mode = st.radio(
            "Tipo de referência",
            ["Música", "Artista"],
            horizontal=True,
            label_visibility="collapsed",
        )

        if rec_mode == "Música":
            query = st.text_input("Pesquisar por música", placeholder="Ex.: beatles, chopin, daft punk...")
            matches = model.search_tracks(query, 30)
            if matches.empty:
                st.warning("Nenhum registo encontrado.")
                st.stop()

            options = {f"{r['name']} — {r['artists']}": int(i) for i, r in matches.iterrows()}
            selected_label = st.selectbox("Música de referência", list(options.keys()))
            selected_index = options[selected_label]
            ref_row = df.loc[selected_index]
            ref_title = ref_row["name"]
            ref_subtitle = ref_row["artists"]
            ref_tag = "FAIXA DE REFERÊNCIA"
            same_cluster = st.checkbox(
                "Apenas músicas do mesmo perfil sónico (Cluster)",
                value=False,
                help="Quando ativo, restringe as recomendações às faixas agrupadas no mesmo cluster K-Means.",
            )
        else:
            query = st.text_input("Pesquisar por artista", placeholder="Digite o nome do artista...")
            matches = model.search_artists(query, 30)
            if matches.empty:
                st.warning("Nenhum artista encontrado.")
                st.stop()

            options = {r["artists"]: int(i) for i, r in matches.iterrows()}
            selected_label = st.selectbox("Artista de referência", list(options.keys()))
            selected_index = options[selected_label]
            ref_row = model.artist_df.loc[selected_index]
            ref_title = ref_row["artists"]
            ref_subtitle = model.get_artist_genre_label(ref_row)
            ref_tag = "ARTISTA DE REFERÊNCIA"
            same_cluster = False

        n_items = st.slider("Número de recomendações / faixas na playlist", 4, 16, 8)
        gerar_clicked = st.button("Gerar recomendações →", key="btn_gerar")

with col_right:
    energy_pct = int(max(0, min(100, round(float(ref_row["energy"]) * 100))))
    dance_pct = int(max(0, min(100, round(float(ref_row["danceability"]) * 100))))
    valence_pct = int(max(0, min(100, round(float(ref_row["valence"]) * 100))))

    with st.container(border=True):
        st.markdown(f"""
        <div class="ss-heading">Perfil sónico</div>
        <div class="ref-banner">
            <div class="ref-tag">{ref_tag}</div>
            <div class="ref-name">{ref_title}</div>
            <div class="ref-artist">{ref_subtitle}</div>
        </div>
        <div class="metrics-grid">
            <div class="metric-box">
                <div class="metric-label">Energia</div>
                <div class="metric-val">{energy_pct}%</div>
                <div class="bar-track"><div class="bar-fill" style="width:{energy_pct}%;"></div></div>
            </div>
            <div class="metric-box">
                <div class="metric-label">Dançabilidade</div>
                <div class="metric-val">{dance_pct}%</div>
                <div class="bar-track"><div class="bar-fill" style="width:{dance_pct}%;"></div></div>
            </div>
            <div class="metric-box">
                <div class="metric-label">Positividade</div>
                <div class="metric-val">{valence_pct}%</div>
                <div class="bar-track"><div class="bar-fill" style="width:{valence_pct}%;"></div></div>
            </div>
        </div>
        <div class="helper-box">
            <strong>Como ler o perfil:</strong> Estas medidas descrevem características acústicas do áudio (intensidade, ritmo e caráter emocional), não a qualidade artística da obra.
        </div>
        """, unsafe_allow_html=True)

if gerar_clicked or "last_recs" not in st.session_state:
    if rec_mode == "Música":
        recs_df = model.recommend_tracks(selected_index, n=n_items, same_cluster=same_cluster)
    else:
        recs_df = model.recommend_artists(selected_index, n=n_items)

    playlist_bundle = model.generate_playlist(
        mode=rec_mode,
        ref_index=selected_index,
        n_tracks=n_items,
        same_cluster=same_cluster,
    )
    st.session_state.last_recs = recs_df
    st.session_state.last_mode = rec_mode
    st.session_state.last_playlist = playlist_bundle

recs_df = st.session_state.last_recs
playlist_bundle = st.session_state.last_playlist

with st.container(border=True):
    st.markdown("""
    <div class="ss-heading" style="margin-bottom:0.2rem;">Vizinhos sonoros</div>
    <div class="ss-muted">Ordenados pela proximidade ao perfil de referência. Quanto menor a distância, mais parecido o som.</div>
    """, unsafe_allow_html=True)

    rows_list = list(recs_df.reset_index(drop=True).iterrows())
    mid = (len(rows_list) + 1) // 2
    col_n1, col_n2 = st.columns(2, gap="large")

    def render_neighbor_rows(sub_rows, start_num):
        html_out = ""
        for offset, (_, r) in enumerate(sub_rows):
            num = f"{start_num + offset:02d}"
            if st.session_state.last_mode == "Música":
                title_txt = r["name"]
                sub_txt = r["artists"]
            else:
                title_txt = r["artists"]
                sub_txt = model.get_artist_genre_label(r)
            dist_val = f"{float(r['cosine_distance']):.2f}"
            html_out += f"""
            <div class="neighbor-row">
                <div class="neighbor-left">
                    <span class="neighbor-idx">{num}</span>
                    <div>
                        <div class="neighbor-title">{title_txt}</div>
                        <div class="neighbor-sub">{sub_txt}</div>
                    </div>
                </div>
                <span class="neighbor-dist">{dist_val}</span>
            </div>
            """
        return html_out

    with col_n1:
        st.markdown(render_neighbor_rows(rows_list[:mid], 1), unsafe_allow_html=True)
    with col_n2:
        st.markdown(render_neighbor_rows(rows_list[mid:], mid + 1), unsafe_allow_html=True)

    st.markdown("<hr style='border:none; border-top:1px solid var(--border-col); margin: 1.2rem 0 1rem 0;'>", unsafe_allow_html=True)
    st.markdown(f"**Exportar playlist gerada:** `{playlist_bundle['title']}`")

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            label="Descarregar JSON",
            data=playlist_bundle["json"],
            file_name="songspot_playlist.json",
            mime="application/json",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            label="Descarregar CSV",
            data=playlist_bundle["csv"],
            file_name="songspot_playlist.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            label="Descarregar TXT",
            data=playlist_bundle["txt"],
            file_name="songspot_playlist.txt",
            mime="text/plain",
            use_container_width=True,
        )

st.markdown("""
<div id="como-funciona"></div>
<div class="ss-heading" style="margin-top:1.2rem; margin-bottom:0.2rem;">Como funciona</div>
<div class="steps-grid">
    <div class="step-card">
        <div class="step-title">Medir o áudio</div>
        <div class="step-desc">Cada faixa é descrita por atributos acústicos estandardizados e ponderados (como energia, dançabilidade e positividade) que formam o seu perfil sónico.</div>
    </div>
    <div class="step-card">
        <div class="step-title">Agrupar perfis</div>
        <div class="step-desc">O K-Means organiza o catálogo em 12 grupos sonoros. Quando ativado, o filtro restringe a seleção ao mesmo perfil sónico da referência.</div>
    </div>
    <div class="step-card">
        <div class="step-title">Ordenar por proximidade</div>
        <div class="step-desc">O NearestNeighbors calcula a distância de cosseno (com penalização de BPM) para ordenar os vizinhos mais próximos e montar a playlist exportável.</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div id="sobre-projeto" class="manifesto-box">
    <div class="manifesto-grid">
        <div>
            <div class="manifesto-kicker">SOBRE O PROJETO</div>
            <div class="manifesto-quote">Mais transparência,<br/>menos viés.</div>
        </div>
        <div>
            <div class="manifesto-item-title">O critério fica à vista</div>
            <div class="manifesto-item-text">
                O SongSpot mostra o perfil acústico usado na comparação e a distância de cada resultado. A ordem vem da semelhança sonora, não de contagens de reprodução.
            </div>
            <div class="manifesto-item-title">Menos viés não significa viés zero</div>
            <div class="manifesto-item-text" style="margin-bottom:0;">
                O catálogo disponível (1921–2020) e os descritores escolhidos continuam a influenciar os resultados. Assumir esses limites faz parte da proposta.
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.5rem; font-size:0.76rem; color:var(--ink-muted); border-top:1px solid var(--border-col); padding-top:1rem;">
    <div><strong>SongSpot</strong> · Descoberta musical por características de áudio</div>
    <div style="letter-spacing:0.1em; text-transform:uppercase;">DESCOBERTA POR SEMELHANÇA SONORA</div>
</div>
""", unsafe_allow_html=True)