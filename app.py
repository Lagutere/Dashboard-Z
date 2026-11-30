import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os

# --- FICHIER DE SAUVEGARDE PERSISTANTE ---
CONFIG_FILE = "config_ziggy.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}

def save_config():
    config = {
        'obj_colis_val': st.session_state.get('obj_colis_val', "1500"),
        'defi_val': st.session_state.get('defi_val', "Zéro erreur de picking sur les références sensibles + Fluidité sur l'emballage."),
        'amelioration_val': st.session_state.get('amelioration_val', "Positif : Bonne cadence globale entre 8h et 11h. Amélioration : Réduire le temps de pause."),
        'qualite_val': st.session_state.get('qualite_val', "RAS ce matin. Vigilance sur les sacs percés."),
        'obj_delai_lundi': st.session_state.get('obj_delai_lundi', 1.40),
        'obj_delai_autre': st.session_state.get('obj_delai_autre', 0.80),
        'obj_temps_lundi': st.session_state.get('obj_temps_lundi', 80.0),
        'obj_temps_autre': st.session_state.get('obj_temps_autre', 90.0),
        'obj_prod': st.session_state.get('obj_prod', 18.0),
        # NOUVEAU : objectifs uniques de l'encadré "Cadence colis par heure"
        'obj_cadence_equipe': st.session_state.get('obj_cadence_equipe', 150.0),
        'obj_cadence_pers': st.session_state.get('obj_cadence_pers', 28.0)
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)

saved_data = load_config()

# --- CONFIGURATION DE LA PAGE & DESIGN ZIGGY ---
st.set_page_config(page_title="Dashboard Logistique - Ziggy", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f7f9f6; }

    /* Grand bandeau titre principal */
    .main-title-banner {
        background-color: #1a4d2e;
        color: white;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        font-size: 2.2em;
        font-weight: bold;
        margin-bottom: 25px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        font-family: 'Helvetica Neue', sans-serif;
    }

    /* Arrière-plans globaux très légèrement teintés */
    .bg-section-veille {
        background-color: rgba(26, 77, 46, 0.03);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 30px;
    }

    .bg-section-jour {
        background-color: rgba(64, 224, 208, 0.08);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 30px;
    }

    /* Titres avec fond surligné */
    .title-highlight-veille {
        background-color: rgba(26, 77, 46, 0.15);
        color: #1a4d2e;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 1.5em;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 15px;
        font-family: 'Helvetica Neue', sans-serif;
    }

    .title-highlight-jour {
        background-color: #7fffd4;
        color: #1a4d2e;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 1.5em;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 15px;
        font-family: 'Helvetica Neue', sans-serif;
    }

    h2, h3 { color: #1a4d2e !important; font-family: 'Helvetica Neue', sans-serif; }
    .stButton>button { background-color: #1a4d2e; color: white; border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

# Titre dans un bandeau de couleur
st.markdown('<div class="main-title-banner">🐾 Dashboard Logistique & Préparation - Ziggy</div>', unsafe_allow_html=True)

# --- 1. INITIALISATION DE LA MÉMOIRE (SESSION STATE AVEC CHARGEMENT FICHIER) ---
if 'obj_colis_val' not in st.session_state:
    st.session_state.obj_colis_val = saved_data.get('obj_colis_val', "1500")
if 'defi_val' not in st.session_state:
    st.session_state.defi_val = saved_data.get('defi_val', "Zéro erreur de picking sur les références sensibles + Fluidité sur l'emballage.")
if 'amelioration_val' not in st.session_state:
    st.session_state.amelioration_val = saved_data.get('amelioration_val', "Positif : Bonne cadence globale entre 8h et 11h. Amélioration : Réduire le temps de pause.")
if 'qualite_val' not in st.session_state:
    st.session_state.qualite_val = saved_data.get('qualite_val', "RAS ce matin. Vigilance sur les sacs percés.")

if 'obj_delai_lundi' not in st.session_state:
    st.session_state.obj_delai_lundi = saved_data.get('obj_delai_lundi', 1.40)
if 'obj_delai_autre' not in st.session_state:
    st.session_state.obj_delai_autre = saved_data.get('obj_delai_autre', 0.80)
if 'obj_temps_lundi' not in st.session_state:
    st.session_state.obj_temps_lundi = saved_data.get('obj_temps_lundi', 80.0)
if 'obj_temps_autre' not in st.session_state:
    st.session_state.obj_temps_autre = saved_data.get('obj_temps_autre', 90.0)
if 'obj_prod' not in st.session_state:
    st.session_state.obj_prod = saved_data.get('obj_prod', 18.0)

# NOUVEAU : objectifs de l'encadré "Cadence colis par heure" (un seul objectif par cadran)
if 'obj_cadence_equipe' not in st.session_state:
    st.session_state.obj_cadence_equipe = float(saved_data.get('obj_cadence_equipe', 150.0))
if 'obj_cadence_pers' not in st.session_state:
    st.session_state.obj_cadence_pers = float(saved_data.get('obj_cadence_pers', 28.0))

# --- CALLBACK DE SAUVEGARDE AUTOMATIQUE ---
def update_config():
    save_config()

# --- OUTIL : conversion numérique robuste (gère "12,5", espaces, #DIV/0!...) ---
def to_num(values):
    s = pd.Series(values) if not isinstance(values, pd.Series) else values
    s = s.astype(str).str.replace(' ', '', regex=False).str.replace('\xa0', '', regex=False)
    s = s.str.replace(' ', '', regex=False).str.replace(',', '.', regex=False)
    return pd.to_numeric(s, errors='coerce')

# --- OUTIL : encadré qui s'étire à la hauteur de son voisin (cartes alignées, sans trous) ---
def card():
    try:
        return st.container(border=True, height="stretch")
    except Exception:
        # Anciennes versions de Streamlit : encadré classique
        return st.container(border=True)

# --- 2. IMPORTATION DU CSV ---
st.sidebar.header("📁 Données WMS / CSV")
uploaded_file = st.sidebar.file_uploader("Importer le CSV quotidien", type=["csv"])

# --- BOUTON DE CAPTURE : télécharge TOUT le dashboard en une seule image PNG ---
# (la capture pleine page du navigateur ne voit que la partie visible, car Streamlit
#  fait défiler un conteneur interne ; ici on photographie directement ce conteneur)
CAPTURE_HTML = """
<script src="https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js"></script>
<button id="btn-capture" style="width:100%; padding:10px; background:#1a4d2e; color:white; border:none;
        border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer; font-family:sans-serif;">
  📸 Capturer le dashboard
</button>
<div id="capture-msg" style="font-size:12px; color:#666; margin-top:6px; font-family:sans-serif;"></div>
<script>
const btn = document.getElementById('btn-capture');
const msg = document.getElementById('capture-msg');
btn.onclick = async () => {
  const doc = window.parent.document;
  const target = doc.querySelector('[data-testid="stMainBlockContainer"]')
              || doc.querySelector('.block-container')
              || doc.querySelector('[data-testid="stMain"]');
  if (!target) { msg.textContent = "Zone du dashboard introuvable."; return; }
  if (typeof htmlToImage === 'undefined') { msg.textContent = "Bibliothèque de capture non chargée (connexion internet ?)."; return; }
  btn.disabled = true; msg.textContent = "Capture en cours…";
  try {
    const opts = {
      backgroundColor: '#ffffff',
      pixelRatio: 2,
      width: target.scrollWidth,
      height: target.scrollHeight,
      // on ignore les barres d'outils Plotly
      filter: (node) => !(node.classList && (node.classList.contains('modebar-container')))
    };
    // Safari rend parfois une image vide au premier essai : on fait un premier passage "à blanc"
    const isSafari = /^((?!chrome|android|crios|fxios|edg).)*safari/i.test(navigator.userAgent);
    if (isSafari) { await htmlToImage.toPng(target, opts); }
    const dataUrl = await htmlToImage.toPng(target, opts);
    const a = doc.createElement('a');
    const d = new Date();
    const pad = (n) => String(n).padStart(2, '0');
    a.download = `dashboard_ziggy_${d.getFullYear()}${pad(d.getMonth()+1)}${pad(d.getDate())}_${pad(d.getHours())}${pad(d.getMinutes())}.png`;
    a.href = dataUrl;
    doc.body.appendChild(a); a.click(); a.remove();
    msg.textContent = "✅ Image téléchargée.";
  } catch (e) {
    console.error(e);
    msg.textContent = "❌ Échec de la capture : " + e;
  }
  btn.disabled = false;
};
</script>
"""

if uploaded_file is not None:
    with st.sidebar:
        st.markdown("---")
        components.html(CAPTURE_HTML, height=80)

    try:
        df = pd.read_csv(uploaded_file, encoding='utf-16', sep=None, engine='python')
    except:
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file, encoding='utf-8', sep=None, engine='python')

    df.columns = df.columns.str.strip()

    # --- SÉLECTION DES DATES ---
    df['Date_parsed'] = pd.to_datetime(df['Date'], errors='coerce', dayfirst=True)
    valid_dates = df['Date_parsed'].dropna().dt.date.unique()

    if len(valid_dates) > 0:
        default_date = valid_dates[-1]
    else:
        default_date = pd.Timestamp.today().date()

    selected_date = st.sidebar.date_input("📅 Sélectionner la date du point", value=default_date)

    df_selected = df[df['Date_parsed'].dt.date == selected_date]

    if df_selected.empty:
        idx_selected = len(df) - 1
        row_veille = df.iloc[-1]
    else:
        idx_selected = df_selected.index[0]
        row_veille = df_selected.iloc[0]

    # Détermination du jour de la semaine (0 = Lundi, 1 = Mardi, etc.)
    day_of_week = pd.to_datetime(selected_date).dayofweek
    is_lundi = (day_of_week == 0)

    # Objectifs actifs du jour
    obj_delai_actif = st.session_state.obj_delai_lundi if is_lundi else st.session_state.obj_delai_autre
    obj_temps_actif = st.session_state.obj_temps_lundi if is_lundi else st.session_state.obj_temps_autre

    # ==========================================
    # BLOC 1 : BILAN & INDICATEURS DE LA VEILLE
    # ==========================================
    st.markdown('<div class="bg-section-veille">', unsafe_allow_html=True)
    mois_noms = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
    jours_fr = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
    date_fr = f"{jours_fr[selected_date.weekday()]} {selected_date.day} {mois_noms[selected_date.month - 1]} {selected_date.year}"
    st.markdown(
        f'<div style="display:flex; align-items:center; gap:20px; margin-bottom:15px;">'
        f'<div class="title-highlight-veille" style="margin-bottom:0;">🐱 Bilan & Indicateurs de la Veille</div>'
        f'<div style="color:#1a4d2e; font-size:1.5em; font-weight:bold; font-family:\'Helvetica Neue\', sans-serif;">{date_fr}</div>'
        f'</div>', unsafe_allow_html=True)

    top_c1, top_c23 = st.columns([1, 2])
    top_c2, top_c3 = top_c23.columns(2)

    # COLONNE 1 : Colis Expédiés + Reste à Fabriquer
    with top_c1:
        col_colis_exp = 'COLIS préparés (Shipment)' if 'COLIS préparés (Shipment)' in df.columns else df.columns[11]
        val_colis = pd.to_numeric(row_veille.get(col_colis_exp, 0), errors='coerce')
        if pd.isna(val_colis): val_colis = 0

        # Record global
        max_colis = pd.to_numeric(df[col_colis_exp], errors='coerce').max()
        if pd.isna(max_colis) or max_colis == 0: max_colis = 1646

        # Calcul du record spécifique au jour de la semaine (ex: tous les mardis)
        df['temp_dow'] = df['Date_parsed'].dt.dayofweek
        df_same_dow = df[df['temp_dow'] == day_of_week]
        max_colis_dow = pd.to_numeric(df_same_dow[col_colis_exp], errors='coerce').max()
        if pd.isna(max_colis_dow) or max_colis_dow == 0: max_colis_dow = max_colis

        jours_noms = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
        nom_jour_actuel = jours_noms[day_of_week]

        is_record_colis = (val_colis >= max_colis) and (val_colis > 0)

        bg_header = "#b8860b" if is_record_colis else "#1a4d2e"
        title_text = "🏆 RECORD COLIS EXPÉDIÉS" if is_record_colis else "📦 Colis Expédiés"

        with st.container(border=True):
            st.markdown(f"<div style='background-color: {bg_header}; color: white; padding: 8px; font-weight: bold; border-radius: 5px; text-align: center; margin-bottom: 5px;'>{title_text}</div>", unsafe_allow_html=True)
            st.markdown(f"<h1 style='color: {bg_header}; text-align: center; font-size: 2.0em; margin: 0;'>{val_colis:,.0f}</h1>", unsafe_allow_html=True)

            # Affichage des records en bas de l'encadré
            st.markdown(f"<p style='text-align: right; color: #666; margin: 0 0 0 0; font-size: 0.8em;'>Record : {max_colis:,.0f}</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: right; color: #888; margin: 0 0 2px 0; font-size: 0.75em;'>Record {nom_jour_actuel} : {max_colis_dow:,.0f}</p>", unsafe_allow_html=True)

            fig_record = go.Figure()
            fig_record.add_trace(go.Bar(
                y=['Colis'], x=[max_colis], orientation='h', marker_color='#d3d3d3', hoverinfo='skip'
            ))
            fig_record.add_trace(go.Bar(
                y=['Colis'], x=[val_colis], orientation='h', marker_color='#1a4d2e', hoverinfo='skip'
            ))
            fig_record.update_layout(
                barmode='overlay',
                xaxis=dict(range=[0, max(max_colis, val_colis) * 1.05], showgrid=False, visible=False),
                yaxis=dict(showgrid=False, visible=False),
                height=45,
                margin=dict(t=0, b=0, l=0, r=0),
                plot_bgcolor='white', paper_bgcolor='white', showlegend=False
            )
            st.plotly_chart(fig_record, use_container_width=True)

        col_n = 'Colis Expédiés physiquement' if 'Colis Expédiés physiquement' in df.columns else df.columns[13]
        col_p = 'RAF (Cdes)' if 'RAF (Cdes)' in df.columns else df.columns[14]

        val_fabrique = pd.to_numeric(row_veille.get(col_n, 0), errors='coerce')
        if pd.isna(val_fabrique): val_fabrique = 0
        val_raf = pd.to_numeric(row_veille.get(col_p, 0), errors='coerce')
        if pd.isna(val_raf): val_raf = 0

        with st.container(border=True):
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 8px; font-weight: bold; border-radius: 5px; margin-bottom: 5px;'>📦 Reste à Fabriquer (Commandes)</div>", unsafe_allow_html=True)

            fig_donut = go.Figure(data=[go.Pie(
                labels=['Fabriqué (Cde)', 'Restant à fabriquer / RAF (Cde)'],
                values=[val_fabrique, val_raf],
                hole=.6,
                sort=False,
                direction='counterclockwise',
                rotation=180,
                marker_colors=['#1a4d2e', '#ff9999'],
                textinfo='label+value',
                hoverinfo='label+value'
            )])
            fig_donut.update_layout(
                height=235, margin=dict(t=0, b=0, l=0, r=0), showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_donut, use_container_width=True)

    # COLONNE 2 : Préparées à Temps
    col_taux_temps = 'KPI : % CDES préparées à temps' if 'KPI : % CDES préparées à temps' in df.columns else df.columns[15]
    val_taux_raw = pd.to_numeric(row_veille.get(col_taux_temps, 0), errors='coerce')
    if pd.isna(val_taux_raw): val_taux_raw = 0
    val_taux_pct = val_taux_raw * 100 if val_taux_raw <= 2.0 else val_taux_raw
    val_gauge_display = min(100.0, val_taux_pct)

    col_af_name = df.columns[31] if len(df.columns) > 31 else col_taux_temps
    df['temp_day_of_week'] = df['Date_parsed'].dt.dayofweek
    df_working_30 = df[df['temp_day_of_week'] < 5].tail(30)

    s_af_days = pd.to_numeric(df_working_30[col_af_name], errors='coerce')
    s_af_days_pct = s_af_days.apply(lambda x: x * 100 if x <= 2.0 else x)
    mean_af_days = s_af_days_pct[s_af_days_pct > 0].mean()
    if pd.isna(mean_af_days): mean_af_days = val_taux_pct

    with top_c2:
        with card():
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>⏱️ Préparées à Temps</div>", unsafe_allow_html=True)

            oc1, oc2 = st.columns(2)
            with oc1:
                st.number_input("Obj. Lundi (%)", step=1.0, key='obj_temps_lundi', on_change=update_config)
            with oc2:
                st.number_input("Obj. Autre (%)", step=1.0, key='obj_temps_autre', on_change=update_config)

            is_temps_ok = val_taux_pct >= obj_temps_actif
            gauge_bar_color = "#2e7d32" if is_temps_ok else "#8b0000"

            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = val_gauge_display,
                number = {'suffix': "%", 'valueformat': ".1f" if val_taux_pct > 100 else ".0f", 'font': {'color': gauge_bar_color, 'size': 24}},
                title = {'text': f"<span style='font-size:11px; color:gray;'>Réel : {val_taux_pct:.1f}% | Moy. Jours : {mean_af_days:.1f}%</span>"},
                gauge = {
                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "gray"},
                    'bar': {'color': gauge_bar_color},
                    'bgcolor': "white",
                    'steps': [
                        {'range': [0, obj_temps_actif], 'color': '#ffebee'},
                        {'range': [obj_temps_actif, 100], 'color': '#e8f5e9'}
                    ],
                    'threshold': {
                        'line': {'color': "#8b008b", 'width': 4},
                        'thickness': 0.8,
                        'value': obj_temps_actif
                    }
                }
            ))
            fig_gauge.update_layout(height=145, margin=dict(t=5, b=0, l=10, r=10))
            st.plotly_chart(fig_gauge, use_container_width=True)

            target_j_labels = ['J-3', 'J-2', 'J-1', 'J+0', 'J+1']
            found_cols = []
            for tj in target_j_labels:
                match = [c for c in df.columns if tj.lower() in str(c).lower().replace(' ', '')]
                if match:
                    found_cols.append(match[0])
                else:
                    found_cols.append(None)

            if all(c is None for c in found_cols) and len(df.columns) > 24:
                found_cols = [df.columns[20], df.columns[21], df.columns[22], df.columns[23], df.columns[24]]

            j_vals = []
            for col in found_cols:
                if col is not None and col in row_veille:
                    raw_v = pd.to_numeric(row_veille[col], errors='coerce')
                    if pd.isna(raw_v): raw_v = 0.0
                    pct_val = raw_v * 100 if raw_v <= 2.0 else raw_v
                    j_vals.append(pct_val)
                else:
                    j_vals.append(0.0)

            # --- CRÉATION DE L'HISTOGRAMME AVEC TEXTE BICOLORE ---
            annotations = []
            for i, (label, v) in enumerate(zip(target_j_labels, j_vals)):
                txt_pct = f"<b>{v:.0f}%</b>"
                if v >= 25:
                    annotations.append(dict(
                        x=label, y=v / 2, text=txt_pct,
                        showarrow=False, font=dict(color="white", size=16, family="Arial Black"),
                        xanchor="center", yanchor="middle"
                    ))
                else:
                    annotations.append(dict(
                        x=label, y=v + 8, text=txt_pct,
                        showarrow=False, font=dict(color="#1a4d2e", size=16, family="Arial Black"),
                        xanchor="center", yanchor="bottom"
                    ))

            fig_j = go.Figure()
            fig_j.add_trace(go.Bar(
                x=target_j_labels, y=[100]*5, marker_color='#e0e0e0', hoverinfo='skip', showlegend=False
            ))
            fig_j.add_trace(go.Bar(
                x=target_j_labels, y=j_vals, marker_color='#1a4d2e', showlegend=False, hoverinfo='skip'
            ))
            fig_j.update_layout(
                barmode='overlay', height=125, margin=dict(t=20, b=5, l=5, r=5),
                annotations=annotations,
                xaxis=dict(showgrid=False, tickfont=dict(size=12, family='Arial Black')),
                yaxis=dict(range=[0, 115], showgrid=False, visible=False),
                plot_bgcolor='white', paper_bgcolor='white'
            )
            st.plotly_chart(fig_j, use_container_width=True)

    # COLONNE 3 : Délais d'Expédition
    col_delai = [c for c in df.columns if 'Délai moyen d\'expé' in str(c) or 'Délai moyen d’expédition' in str(c)]
    raw_delai = row_veille.get(col_delai[0] if col_delai else '', 0)
    val_delai_num = pd.to_numeric(raw_delai, errors='coerce')
    if pd.isna(val_delai_num): val_delai_num = 0.0

    min_af_val = None
    if col_af_name is not None and col_af_name in df.columns:
        s_af = pd.to_numeric(df[col_af_name], errors='coerce')
        if not s_af.dropna().empty:
            min_af_val = s_af[s_af > 0].min()

    if min_af_val is None and col_delai:
        s_delai_all = pd.to_numeric(df[col_delai[0]], errors='coerce')
        min_af_val = s_delai_all[s_delai_all > 0].min()

    if pd.isna(min_af_val):
        min_af_val = val_delai_num

    with top_c3:
        header_delai_title = "🏆 DÉLAI D'EXPÉDITION"
        header_delai_bg = "#1a4d2e"
        with card():
            st.markdown(f"<div style='background-color: {header_delai_bg}; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px; text-align: center;'>{header_delai_title}</div>", unsafe_allow_html=True)

            sub_c_inputs, sub_c_chart = st.columns([1.1, 1])

            with sub_c_inputs:
                st.number_input("Obj. Lundi (<)", step=0.05, key='obj_delai_lundi', on_change=update_config)
                st.number_input("Obj. Autre (<)", step=0.05, key='obj_delai_autre', on_change=update_config)

                is_delai_ok = val_delai_num <= obj_delai_actif
                status_delai_txt = "✅ OK" if is_delai_ok else "❌ Dépassé"
                st.markdown(f"**Délai Réel :**<br>{val_delai_num:.1f}j ({status_delai_txt})", unsafe_allow_html=True)
                st.markdown(f"**Record MIN :** {min_af_val:.1f}j", unsafe_allow_html=True)

            with sub_c_chart:
                bar_color = "#2e7d32" if is_delai_ok else "#8b0000"

                fig_bar_vert = go.Figure()
                fig_bar_vert.add_trace(go.Bar(
                    x=['Délai'], y=[2.0], marker_color='#d3d3d3', hoverinfo='skip'
                ))
                fig_bar_vert.add_trace(go.Bar(
                    x=['Délai'], y=[val_delai_num], marker_color=bar_color,
                    text=f"{val_delai_num:.1f}j", textposition='inside', insidetextanchor='middle',
                    textfont=dict(color='white', size=14, family='Arial Black')
                ))

                fig_bar_vert.add_shape(
                    type="line", x0=-0.5, x1=0.5, y0=obj_delai_actif, y1=obj_delai_actif,
                    line=dict(color="#8b008b", width=3, dash="solid")
                )

                fig_bar_vert.update_layout(
                    barmode='overlay',
                    yaxis=dict(range=[0, 2.0], showgrid=False, zeroline=False, tickvals=[0, 0.5, 1, 1.5, 2]),
                    xaxis=dict(showgrid=False, visible=False),
                    height=330,
                    margin=dict(t=5, b=5, l=10, r=5),
                    plot_bgcolor='white', paper_bgcolor='white', showlegend=False
                )
                st.plotly_chart(fig_bar_vert, use_container_width=True)


    # HISTOGRAMME : ÂGE DES COMMANDES (retard J-5 à J) sous les colonnes 2 et 3
    with top_c23:
        cols_j5 = [c for c in df.columns if str(c).strip() == 'J-5']
        if cols_j5:
            i0 = list(df.columns).index(cols_j5[0])
            age_cols = list(df.columns[i0:i0 + 6])
            age_labels = ['J-5', 'J-4', 'J-3', 'J-2', 'J-1', 'J']
            age_colors = ['#ff6a00', '#ffa968', '#ffc229', '#ffee33', '#94de50', '#4caf00']
            age_vals = []
            for c in age_cols:
                v = pd.to_numeric(row_veille.get(c, 0), errors='coerce')
                age_vals.append(0 if pd.isna(v) else int(round(v)))
            total_age = sum(age_vals)
            min_w = max(total_age, 1) * 0.08  # largeur minimale pour garder le nombre lisible
            cells_lbl, cells_val = "", ""
            for lbl, v, colr in zip(age_labels, age_vals, age_colors):
                if v == 0:
                    continue
                w = max(v, min_w)
                cells_lbl += f"<div style='flex:{w} 1 0; text-align:center; font-size:0.8em; color:#000;'>{lbl}</div>"
                cells_val += f"<div style='flex:{w} 1 0; background:{colr}; text-align:center; font-weight:bold; font-size:1.3em; color:#000; padding:6px 0;'>{v}</div>"
            with st.container(border=True):
                st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 8px; font-weight: bold; border-radius: 5px; margin-bottom: 8px;'>⏳ Âge des commandes en retard</div>", unsafe_allow_html=True)
                st.markdown(
                    f"<div style='display:flex; margin-bottom:2px;'>{cells_lbl}</div>"
                    f"<div style='display:flex; border-radius:8px; overflow:hidden;'>{cells_val}</div>",
                    unsafe_allow_html=True)
        else:
            st.warning("Colonnes 'J-5' à 'J' (CDES Retard) introuvables dans le CSV.")

    # GRAPHIQUES MID
    # MODIFIÉ : 3 colonnes au lieu de 2 -> Productivité P2 et Cadence Heure par Heure sont
    # un peu plus étroites, et le nouvel encadré "Cadence colis par heure" se place à droite.
    mid_c1, mid_c2, mid_c3 = st.columns([1.05, 1.35, 0.8])

    col_prod_p2 = 'Productivité P2' if 'Productivité P2' in df.columns else [c for c in df.columns if 'Productivité P2' in str(c)][0]
    val_prod = pd.to_numeric(row_veille.get(col_prod_p2, 0), errors='coerce')
    if pd.isna(val_prod): val_prod = 0.0

    with mid_c1:
        with card():
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>📊 Productivité P2 - 15 Derniers Jours</div>", unsafe_allow_html=True)
            st.number_input("🎯 Objectif Productivité P2 (saisie manuelle)", step=0.5, key='obj_prod', on_change=update_config)
            obj_prod = st.session_state.obj_prod

            df_hist_p2 = df.tail(15).copy()
            if not df_hist_p2.empty:
                dates_p2 = df_hist_p2['Date_parsed'].dt.strftime('%d/%m').fillna(df_hist_p2['Date'].astype(str))
                vals_p2 = pd.to_numeric(df_hist_p2[col_prod_p2], errors='coerce').fillna(0)

                colors_p2 = []
                for idx, row in df_hist_p2.iterrows():
                    d_parsed = row['Date_parsed']
                    is_selected_day = (not pd.isna(d_parsed) and d_parsed.date() == selected_date) or (str(row['Date']) == str(row_veille.get('Date', '')))
                    v_val = pd.to_numeric(row.get(col_prod_p2, 0), errors='coerce')
                    if pd.isna(v_val): v_val = 0.0

                    if is_selected_day:
                        colors_p2.append('#2e7d32' if v_val >= obj_prod else '#8b0000')
                    else:
                        colors_p2.append('#1a4d2e')

                fig_p2 = go.Figure()
                fig_p2.add_trace(go.Bar(
                    x=dates_p2, y=vals_p2, text=vals_p2.round(1), textposition='outside', marker_color=colors_p2
                ))
                fig_p2.add_shape(
                    type="line", x0=-0.5, x1=len(dates_p2) - 0.5, y0=obj_prod, y1=obj_prod,
                    line=dict(color="#8b008b", width=2, dash="solid"), layer="below"
                )
                fig_p2.update_layout(
                    plot_bgcolor='white', paper_bgcolor='white', height=440,
                    margin=dict(t=20, b=20, l=20, r=20), showlegend=False
                )
                st.plotly_chart(fig_p2, use_container_width=True)

    with mid_c2:
        with card():
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>📈 Cadence Heure par Heure (vs Moyennes 30j & Jour)</div>", unsafe_allow_html=True)

            hour_cols = [c for c in df.columns if any(h in str(c) for h in ['07:00', '08:00', '09:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00'])]
            if not hour_cols and len(df.columns) > 106:
                hour_cols = df.columns[103:113]

            if len(hour_cols) > 0:
                row_hours = row_veille[hour_cols].apply(pd.to_numeric, errors='coerce').fillna(0)
                hours_labels = [f"{7 + i}h00" for i in range(len(hour_cols))]

                df['day_of_week'] = df['Date_parsed'].dt.dayofweek
                df_working = df[df['day_of_week'] < 5].tail(30)
                col_target = 'Colis/h préparés' if 'Colis/h préparés' in df.columns else df.columns[33]
                s_vals = pd.to_numeric(df_working[col_target], errors='coerce')
                mean_filtered_30 = s_vals[s_vals > 0].mean()
                if pd.isna(mean_filtered_30): mean_filtered_30 = 146.0

                mean_today = round(row_hours.mean())

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=hours_labels, y=[mean_filtered_30] * len(hours_labels), mode='lines',
                    name=f'Moyenne 30j ouvrés ({mean_filtered_30:.0f})',
                    line=dict(color='rgba(46, 125, 50, 0.4)', width=2, dash='dash')
                ))
                fig.add_trace(go.Scatter(
                    x=hours_labels, y=[mean_today] * len(hours_labels), mode='lines',
                    name=f'Moyenne du jour ({mean_today:.0f})',
                    line=dict(color='rgba(0, 0, 139, 0.4)', width=3, dash='solid')
                ))
                fig.add_annotation(
                    x=hours_labels[-1], y=mean_filtered_30, text=f"Moy. 30j: {mean_filtered_30:.0f}",
                    showarrow=False, xanchor="left", yanchor="bottom", yshift=5, xshift=5,
                    font=dict(color="rgba(46, 125, 50, 0.8)", size=11, family="Arial Black")
                )
                fig.add_annotation(
                    x=hours_labels[-1], y=mean_today, text=f"Moy. Jour: {mean_today:.0f}",
                    showarrow=False, xanchor="left", yanchor="bottom", yshift=22, xshift=5,
                    font=dict(color="rgba(0, 0, 139, 0.8)", size=11, family="Arial Black")
                )

                max_historical_hour = df[hour_cols].apply(pd.to_numeric, errors='coerce').max().max()
                if pd.isna(max_historical_hour): max_historical_hour = row_hours.max()

                bar_colors = ['#ffd700' if val >= max_historical_hour and val > 0 else '#1a4d2e' for val in row_hours.values]

                fig.add_trace(go.Bar(
                    x=hours_labels, y=row_hours.values, name=str(selected_date),
                    text=row_hours.values, textposition='outside', marker_color=bar_colors
                ))

                fig.update_layout(
                    plot_bgcolor='white', paper_bgcolor='white', height=515,
                    margin=dict(t=25, b=20, l=20, r=70), showlegend=True,
                    xaxis=dict(type='category'),
                    legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1)
                )
                st.plotly_chart(fig, use_container_width=True)

    # ==========================================
    # NOUVEAU : ENCADRÉ "CADENCE COLIS PAR HEURE"
    # Cadran du haut  = équipe (Excel AO : "Colis/h préparés")
    # Cadran du bas   = par personne (Excel AR : "Colis/h/personne préparés")
    # Max du cadran   = max de toute la colonne -> record = cadran plein, en or
    # ==========================================
    # Recherche par nom (plus fiable que la lettre de colonne, qui est décalée d'un cran dans le CSV)
    col_cad_equipe = 'Colis/h préparés' if 'Colis/h préparés' in df.columns else next(
        (c for c in df.columns if 'colis/h' in str(c).lower() and 'personne' not in str(c).lower()), None)
    col_cad_pers = 'Colis/h/personne préparés' if 'Colis/h/personne préparés' in df.columns else next(
        (c for c in df.columns if 'colis/h/personne' in str(c).lower()), None)

    def draw_cadence_gauge(col_name, obj_key, label, fmt):
        if col_name is None:
            st.warning(f"Colonne « {label} » introuvable dans le CSV.")
            return

        val = to_num([row_veille.get(col_name, 0)]).iloc[0]
        if pd.isna(val): val = 0.0

        s_all = to_num(df[col_name])
        max_val = s_all[s_all > 0].max()
        if pd.isna(max_val) or max_val <= 0: max_val = max(val, 1.0)

        is_record = (val >= max_val) and (val > 0)
        obj = float(st.session_state[obj_key])
        obj_gauge = min(obj, max_val)

        if is_record:
            color = "#b8860b"          # orange doré, comme "RECORD COLIS EXPÉDIÉS"
            banner_bg = "#b8860b"
            banner_txt = f"🏆 RECORD {label.upper()}"
        else:
            color = "#2e7d32" if val >= obj else "#8b0000"
            banner_bg = "#1a4d2e"
            banner_txt = f"{label} <span style='font-weight:normal; opacity:0.85;'>· record {max_val:{fmt}}</span>"

        st.markdown(
            f"<div style='background-color: {banner_bg}; color: white; padding: 4px 8px; font-weight: bold; "
            f"border-radius: 5px; text-align: center; font-size: 0.85em; margin-bottom: 4px;'>{banner_txt}</div>",
            unsafe_allow_html=True)

        steps = [{'range': [0, obj_gauge], 'color': '#ffebee'}]
        if obj_gauge < max_val:
            steps.append({'range': [obj_gauge, max_val], 'color': '#e8f5e9'})

        fig_cad = go.Figure(go.Indicator(
            mode="gauge+number",
            value=min(val, max_val),
            number={'valueformat': fmt, 'font': {'color': color, 'size': 24}},
            gauge={
                'axis': {'range': [0, max_val], 'tickwidth': 1, 'tickcolor': "gray"},
                'bar': {'color': color},
                'bgcolor': "white",
                'steps': steps,
                'threshold': {
                    'line': {'color': "#8b008b", 'width': 4},
                    'thickness': 0.8,
                    'value': obj_gauge
                }
            }
        ))
        fig_cad.update_layout(height=165, margin=dict(t=20, b=5, l=25, r=25))
        st.plotly_chart(fig_cad, use_container_width=True)

    with mid_c3:
        with card():
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>⚡ Cadence colis par heure</div>", unsafe_allow_html=True)
            # Les deux objectifs côte à côte (une seule ligne) pour gagner de la hauteur
            cc1, cc2 = st.columns(2)
            with cc1:
                st.number_input("🎯 Obj. équipe", step=5.0, key='obj_cadence_equipe', on_change=update_config)
            with cc2:
                st.number_input("🎯 Obj. / pers.", step=0.5, key='obj_cadence_pers', on_change=update_config)
            draw_cadence_gauge(col_cad_equipe, 'obj_cadence_equipe', "Équipe (colis/h)", ".0f")
            draw_cadence_gauge(col_cad_pers, 'obj_cadence_pers', "Par personne", ".1f")

    st.markdown('</div>', unsafe_allow_html=True)  # Fin du fond de section Veille


    # ==========================================
    # BLOC 2 : PILOTAGE DU JOUR & ALIGNEMENT
    # ==========================================
    st.markdown('<div class="bg-section-jour">', unsafe_allow_html=True)
    st.markdown('<div class="title-highlight-jour">🐱 Pilotage du Jour & Alignement</div>', unsafe_allow_html=True)

    bot_c1, bot_c2 = st.columns(2)

    with bot_c1:
        with st.container(border=True):
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>🎯 Objectif Colis du Jour</div>", unsafe_allow_html=True)
            st.text_input("Saisir l'objectif de colis du jour", key='obj_colis_val', label_visibility="collapsed", on_change=update_config)

        with st.container(border=True):
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>🔥 Défi Collectif // Informations du Jour</div>", unsafe_allow_html=True)
            st.text_area("Saisir le défi collectif", key='defi_val', label_visibility="collapsed", on_change=update_config)

    with bot_c2:
        with st.container(border=True):
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>✨ Point Positif & Amélioration de la Veille</div>", unsafe_allow_html=True)
            st.text_area("À maintenir ou corriger", key='amelioration_val', label_visibility="collapsed", on_change=update_config)

        with st.container(border=True):
            st.markdown("<div style='background-color: #1a4d2e; color: white; padding: 10px; font-weight: bold; border-radius: 5px; margin-bottom: 10px;'>🛡️ Encart Qualité & Incidents</div>", unsafe_allow_html=True)
            st.text_area("Notes qualité", key='qualite_val', label_visibility="collapsed", on_change=update_config)

    st.markdown('</div>', unsafe_allow_html=True)  # Fin du fond de section Jour

else:
    st.info("👈 Veuillez importer votre fichier CSV quotidien via le menu de gauche.")
