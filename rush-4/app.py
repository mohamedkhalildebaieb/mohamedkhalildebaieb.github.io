"""Tableau de bord Rush 4 : usage d'Instagram et bien-être.

Ce tableau de bord ne lit QUE des tables agrégées exportées par le notebook
(dossier data/cleaned). Il ne charge jamais les extraits bruts et n'affiche
aucun enregistrement individuel.

Lancer :  streamlit run dashboard/app.py
Dossier de données différent :  DASHBOARD_DATA=/chemin/vers/cleaned streamlit run dashboard/app.py
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Instagram : usage et bien-être", layout="wide")


# ─────────────────────────────────────────────
# DESIGN PREMIUM — Instagram Insights
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --ig-purple: #833AB4;
    --ig-pink: #E1306C;
    --ig-orange: #F77737;
    --ig-blue: #405DE6;
    --surface: rgba(255,255,255,.055);
    --surface-border: rgba(255,255,255,.10);
    --muted: #A7A9B8;
}

/* Fond général */
.stApp {
    background:
        radial-gradient(ellipse at 12% 4%, rgba(131,58,180,.22), transparent 34%),
        radial-gradient(ellipse at 88% 12%, rgba(225,48,108,.15), transparent 30%),
        radial-gradient(ellipse at 75% 90%, rgba(64,93,230,.13), transparent 32%),
        linear-gradient(135deg, #10111B 0%, #171525 48%, #10131F 100%);
    color: #F7F7FB;
    font-family: 'DM Sans', sans-serif;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

/* Zone principale */
.block-container {
    max-width: 1500px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}
[data-testid="stHeader"] { background: rgba(16,17,27,.35); }
[data-testid="stToolbar"] { right: 1rem; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #171426 0%, #111522 100%);
    border-right: 1px solid rgba(255,255,255,.08);
}
section[data-testid="stSidebar"] > div { padding-top: 1.4rem; }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #C7C5D3;
}

/* Titres et textes */
h1 {
    color: #FFFFFF !important;
    font-weight: 800 !important;
    letter-spacing: -1.1px !important;
    line-height: 1.18 !important;
}
h2, h3 {
    color: #F4F1FA !important;
    font-weight: 700 !important;
    letter-spacing: -.35px;
}
p, label, .stCaption { color: #C6C5D2; }
[data-testid="stCaptionContainer"] { color: #A7A9B8; }

/* Ligne d'accent sous le titre */
h1::after {
    content: "";
    display: block;
    width: 76px;
    height: 4px;
    margin-top: 13px;
    border-radius: 20px;
    background: linear-gradient(90deg, #833AB4, #E1306C, #F77737);
}

/* KPI */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(255,255,255,.085), rgba(255,255,255,.025));
    border: 1px solid rgba(255,255,255,.11);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 12px 30px rgba(0,0,0,.16);
    min-height: 118px;
}
[data-testid="stMetricLabel"] p {
    color: #B9B7C7 !important;
    font-size: .88rem !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* Cartes / expanders */
div[data-testid="stExpander"] {
    background: rgba(255,255,255,.035);
    border: 1px solid rgba(255,255,255,.10);
    border-radius: 15px;
    overflow: hidden;
}
div[data-testid="stExpander"] summary { color: #F3EAFB; font-weight: 600; }
div[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,.10);
    background: rgba(255,255,255,.055);
}
/* Encadrés d'explication : contraste renforcé pour une lecture confortable */
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] li,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] span {
    color: #202338 !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    line-height: 1.7 !important;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] strong {
    color: #111426 !important;
    font-weight: 800 !important;
}
div[data-testid="stAlert"] svg {
    color: #34364A !important;
    fill: currentColor;
}

/* Navigation radio */
section[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 7px;
}
section[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,.035);
    border: 1px solid rgba(255,255,255,.055);
    border-radius: 11px;
    padding: 9px 12px;
    transition: all .18s ease;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(225,48,108,.13);
    border-color: rgba(225,48,108,.35);
}

/* Tableaux */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid rgba(255,255,255,.10);
    border-radius: 14px;
    overflow: hidden;
}

/* Champs et boutons */
.stNumberInput input, .stTextInput input, .stSelectbox [data-baseweb="select"] {
    background: rgba(255,255,255,.06);
    border-radius: 10px;
}
.stButton button {
    border: 0;
    border-radius: 11px;
    color: white;
    background: linear-gradient(100deg, #833AB4, #E1306C, #F77737);
    font-weight: 700;
}
hr { border-color: rgba(255,255,255,.10); }

/* Scrollbar discrète */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: #11131E; }
::-webkit-scrollbar-thumb { background: #51405F; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


def find_data_dir() -> Path:
    """Cherche data/cleaned, que app.py soit à la racine du projet ou dans un sous-dossier."""
    env = os.environ.get("DASHBOARD_DATA")
    if env:
        return Path(env)
    here = Path(__file__).resolve().parent
    for cand in (here / "data" / "cleaned", here.parent / "data" / "cleaned", Path.cwd() / "data" / "cleaned"):
        if (cand / "profil5.csv").exists():
            return cand
    return here / "data" / "cleaned"


DATA_DIR = find_data_dir()

# Compatibilité entre versions de Streamlit (use_container_width a été remplacé par width="stretch")
import inspect
DF_W = {"width": "stretch"} if "width" in inspect.signature(st.dataframe).parameters else {"use_container_width": True}
PLOT_W = {"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters else {"use_container_width": True}
MIN_CELL = 20                      # tout groupe plus petit est masqué
V_LAB = ["Faible", "Moyen", "Élevé", "Très élevé", "Saturé"]
# Palette : du vert (exposition faible) au rouge (exposition saturée). Couleur = niveau d'exposition, jamais un diagnostic.
LEVEL_COLORS = {"Faible": "#2A9D8F", "Moyen": "#8AB17D", "Élevé": "#E9C46A", "Très élevé": "#F4A261", "Saturé": "#E76F51"}
LEVEL_TEXT = {"Faible": "#fff", "Moyen": "#fff", "Élevé": "#222", "Très élevé": "#222", "Saturé": "#fff"}
COLOR_STRESS, COLOR_HAPPY = "#E76F51", "#2A9D8F"

HELP = {
    "1": "La courbe montre, pour chaque tranche d'utilisateurs triés par temps passé, le stress moyen et le bonheur moyen. "
         "Plus on va vers la droite, plus le temps quotidien est long. Une courbe qui monte signifie une association, pas une cause.",
    "2": "Chaque colonne est un groupe d'environ 20 % des utilisateurs, classés par temps actif quotidien. "
         "Les graphiques montrent le stress et le bonheur **moyens du groupe**, jamais d'une personne.",
    "3": "À temps passé identique, on compare les moins de 35 ans et les 35 ans et plus. "
         "Plus l'écart est grand, plus l'âge change le niveau de stress à même volume d'usage.",
    "4": "Cette page est une démonstration de la règle de classement : elle prend deux informations (minutes, âge) "
         "d'un utilisateur inventé et applique exactement les seuils du notebook. Elle ne consulte aucune base d'utilisateurs.",
    "5": "Les tableaux justifient les choix : pourquoi des règles plutôt que K-means, quelles variables ont été écartées, "
         "et ce que valent les liens avec la santé.",
}


def how_to(key: str):
    with st.expander("Comment lire cette page ?"):
        st.markdown(HELP[key])



# ----------------------------------------------------------------- chargement
@st.cache_data
def load_csv(name: str, **kw):
    path = DATA_DIR / name
    if not path.exists():
        return None
    df = pd.read_csv(path, **kw)
    if "n" in df.columns:                      # garde-fou : jamais de petit groupe
        df = df[df["n"] >= MIN_CELL].dropna()
    return df


@st.cache_data
def load_config():
    path = DATA_DIR / "segmentation_config.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


EXPECTED = ["curve20.csv", "profil5.csv", "seg10.csv", "corr_usage.csv", "segmentation_config.json"]
missing = [f for f in EXPECTED if not (DATA_DIR / f).exists()]
if missing:
    st.error("Le tableau de bord ne trouve pas toutes les tables exportées par le notebook.")
    st.write("**Dossier lu :**", str(DATA_DIR))
    st.write("**Fichiers manquants :**", missing)
    st.write("**Fichiers présents :**",
             sorted(p.name for p in DATA_DIR.glob("*")) if DATA_DIR.exists() else "dossier introuvable")
    st.info("Solutions : relancer la cellule d'export du notebook, ou indiquer le bon dossier avec la variable "
            "DASHBOARD_DATA avant `streamlit run`. Par défaut, le dossier lu est `data/cleaned` à côté du dossier "
            "`dashboard/`.")
    st.stop()

config = load_config()
curve = load_csv("curve20.csv")
profil = load_csv("profil5.csv")
seg10 = load_csv("seg10.csv")
corr = load_csv("corr_usage.csv")
if any(x is None for x in (config, curve, profil, seg10, corr)):
    st.error(f"Tables manquantes dans {DATA_DIR}. Relancer le notebook (cellule d'export).")
    st.stop()

profil = profil.set_index("niveau").loc[V_LAB]
edges = config["volume_edges_minutes"]
age_cut = config.get("age_modifier_cut", 35)
stress_high = config.get("stress_high_threshold", 30.0)


def level_range(i: int) -> str:
    if i == 0:
        return f"moins de {edges[0]:.0f} min/jour"
    if i == len(edges):
        return f"{edges[-1]:.0f} min/jour et plus"
    return f"de {edges[i-1]:.0f} à {edges[i]:.0f} min/jour"


def assign(minutes: float, age: float) -> dict:
    """Même règle que le notebook : seuils de minutes ; les mineurs ne sont jamais ciblés."""
    i = int(np.searchsorted(edges, minutes, side="right"))
    return {"niveau": V_LAB[i], "plage": level_range(i), "ciblable": age >= config.get("min_age_targeting", 18)}


# ----------------------------------------------------------------- navigation

st.sidebar.markdown("""
<div style="display:flex;align-items:center;gap:12px;padding:8px 4px 18px 4px;">
  <div style="width:48px;height:48px;border-radius:15px;padding:3px;
              background:linear-gradient(135deg,#833AB4 0%,#E1306C 52%,#F77737 100%);
              box-shadow:0 7px 22px rgba(225,48,108,.25);">
    <div style="width:100%;height:100%;border-radius:12px;background:#171426;
                display:flex;align-items:center;justify-content:center;">
      <svg viewBox="0 0 24 24" width="29" height="29" fill="none"
           stroke="url(#igGradient)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"
           xmlns="http://www.w3.org/2000/svg">
        <defs><linearGradient id="igGradient" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#833AB4"/><stop offset="55%" stop-color="#E1306C"/>
          <stop offset="100%" stop-color="#F77737"/>
        </linearGradient></defs>
        <rect x="3" y="3" width="18" height="18" rx="5"/>
        <circle cx="12" cy="12" r="4"/>
        <circle cx="17.5" cy="6.8" r="1" fill="#F77737" stroke="none"/>
      </svg>
    </div>
  </div>
  <div>
    <div style="font-size:17px;font-weight:800;letter-spacing:-.4px;color:#fff;">Instagram</div>
    <div style="font-size:11px;font-weight:600;letter-spacing:1.6px;text-transform:uppercase;
                background:linear-gradient(90deg,#B66BDB,#F06A91,#F7A05E);
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
      INSIGHTS
    </div>
  </div>
</div>
<div style="height:1px;background:linear-gradient(90deg,rgba(131,58,180,.65),rgba(225,48,108,.25),transparent);
            margin:0 0 18px 0;"></div>
""", unsafe_allow_html=True)

st.sidebar.title("Usage et bien-être")
page = st.sidebar.radio("Page", ["1. Constat", "2. Les 5 niveaux d'exposition", "3. Effet de l'âge",
                                 "4. Placer un utilisateur fictif", "5. Méthode et preuves",
                                 "6. Limites", "7. Protection des données"])
st.sidebar.caption("Données : réplica synthétique, agrégats uniquement. "
                   "Aucun utilisateur individuel n'est affiché.")

# ----------------------------------------------------------------- 1. Constat
if page.startswith("1"):
    st.title("Plus l'usage est long, plus le stress déclaré est élevé")
    how_to("1")
    r = corr.set_index("variable").loc["daily_active_minutes_instagram"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Utilisateurs du réplica", f"{int(profil['n'].sum()):,}".replace(",", " "))
    c2.metric("Corrélation minutes actives / stress", f"{r.r_stress:+.2f}")
    c3.metric("Corrélation minutes actives / bonheur", f"{r.r_bonheur:+.2f}")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=curve.minutes_med, y=curve.stress_01, mode="lines+markers", name="Stress (0-40 ramené sur 0-1)", line=dict(color=COLOR_STRESS)))
    fig.add_trace(go.Scatter(x=curve.minutes_med, y=curve.bonheur_01, mode="lines+markers", name="Bonheur (1-10 ramené sur 0-1)", line=dict(color=COLOR_HAPPY)))
    fig.update_layout(xaxis_title="Minutes actives par jour (médiane de la tranche)",
                      yaxis_title="Niveau moyen (0 à 1)", yaxis_range=[0, 1], height=420,
                      legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, **PLOT_W)
    st.caption("Les deux échelles étant différentes, elles sont ramenées sur 0-1. "
               f"La courbe compte {len(curve)} tranches : la première regroupe environ 10 % des utilisateurs "
               "(autour de 5 minutes par jour), les autres environ 5 % chacune.")
    st.info("**Lecture.** Le stress monte presque régulièrement. Le bonheur reste presque stable puis s'effondre "
            "au-delà de 300 minutes par jour. Ce sont des **associations** : le stress peut aussi pousser à "
            "passer plus de temps sur l'application.")

    st.subheader("Quelles mesures d'usage sont liées au bien-être ?")
    c = corr.melt(id_vars="variable", var_name="indicateur", value_name="corrélation de Spearman")
    c["indicateur"] = c["indicateur"].map({"r_stress": "Stress", "r_bonheur": "Bonheur"})
    fig2 = px.bar(c, y="variable", x="corrélation de Spearman", color="indicateur", barmode="group", height=480,
                  color_discrete_map={"Stress": COLOR_STRESS, "Bonheur": COLOR_HAPPY})
    fig2.update_layout(yaxis_title="")
    st.plotly_chart(fig2, **PLOT_W)
    st.caption("Toutes les mesures de temps sont très liées entre elles : elles décrivent un seul axe, le volume. "
               "Le type de contenu (reels, messages, feed) ne se distingue pas.")

# ----------------------------------------------------------------- 2. Niveaux
elif page.startswith("2"):
    st.title("Cinq niveaux d'exposition, définis par le temps actif quotidien")
    how_to("2")
    st.write("Bornes : " + " · ".join(f"**{V_LAB[i]}** {level_range(i)}" for i in range(5)))

    show = profil[["part_users", "minutes_med", "age_moyen", "part_mineurs", "stress",
                   "part_stress_haut", "bonheur"]].copy()
    show["part_users"] = (show.part_users * 100).round(1)
    show["part_mineurs"] = (show.part_mineurs * 100).round(1)
    show["part_stress_haut"] = (show.part_stress_haut * 100).round(1)
    show = show.round({"minutes_med": 0, "age_moyen": 1, "stress": 1, "bonheur": 2})
    show.columns = ["Part des utilisateurs (%)", "Minutes/jour (médiane)", "Âge moyen", "Mineurs (%)",
                    "Stress moyen (0-40)", f"Stress élevé, ≥ {stress_high:.0f} (%)", "Bonheur moyen (1-10)"]
    st.dataframe(show, **DF_W)

    a, b, c_ = st.columns(3)
    for col, y, titre in [(a, "stress", "Stress moyen (0-40)"), (b, "part_stress_haut", "Part en stress élevé"),
                          (c_, "bonheur", "Bonheur moyen (1-10)")]:
        d = profil.reset_index()
        fig = px.bar(d, x="niveau", y=y, title=titre, category_orders={"niveau": V_LAB}, height=320,
                     color="niveau", color_discrete_map=LEVEL_COLORS)
        fig.update_layout(xaxis_title="", yaxis_title="", showlegend=False)
        if y == "part_stress_haut":
            fig.update_yaxes(tickformat=".0%")
        col.plotly_chart(fig, **PLOT_W)

    sat, fai = profil.loc["Saturé"], profil.loc["Faible"]
    st.info(f"**Le niveau « Saturé »** regroupe {sat.part_users:.0%} des utilisateurs : "
            f"{sat.part_stress_haut:.0%} d'entre eux déclarent un stress élevé (contre {fai.part_stress_haut:.0%} en « Faible »), "
            f"et le bonheur moyen y tombe à {sat.bonheur:.1f} sur 10.")
    glob_min = (profil.part_mineurs * profil.n).sum() / profil.n.sum()
    st.warning(f"**Mineurs.** Ils représentent {sat.part_mineurs:.1%} du niveau « Saturé » contre {fai.part_mineurs:.1%} "
               f"en « Faible » (moyenne de la base : {glob_min:.1%}). Ils sont donc sur-représentés parmi les plus gros "
               "utilisateurs. Ils sont **exclus de tout ciblage**.")

# ----------------------------------------------------------------- 3. Âge
elif page.startswith("3"):
    st.title("À volume égal, l'âge décale le niveau de stress")
    how_to("3")
    d = seg10.copy()
    d[["niveau", "tranche"]] = d["seg_age2_label"].str.split(r" \| ", expand=True)
    fig = px.bar(d, x="niveau", y="stress", color="tranche", barmode="group",
                 category_orders={"niveau": V_LAB, "tranche": [f"<{age_cut}", f"{age_cut}+"]}, height=420,
                 labels={"stress": "Stress moyen (0-40)", "niveau": "", "tranche": "Âge"},
                 color_discrete_map={f"<{age_cut}": "#8ECAE6", f"{age_cut}+": "#1D3557"})
    st.plotly_chart(fig, **PLOT_W)

    p = d.pivot(index="niveau", columns="tranche", values="stress").loc[V_LAB]
    young, old = f"<{age_cut}", f"{age_cut}+"
    p["Écart (points)"] = (p[old] - p[young]).round(2)
    st.dataframe(p.round(2), **DF_W)
    imax = p["Écart (points)"].idxmax()
    st.info(f"L'écart entre les {age_cut}+ et les moins de {age_cut} ans est maximal au niveau « {imax} » "
            f"({p.loc[imax, 'Écart (points)']:+.1f} points) et se réduit aux deux extrémités, "
            "probablement à cause du plancher et du plafond de l'échelle de stress.")
    st.caption("L'âge n'entre pas dans la segmentation utilisée pour agir : c'est un **modificateur d'analyse**. "
               "À nombre de segments égal, son apport est réel mais petit (voir « Méthode et preuves »).")

# ----------------------------------------------------------------- 4. Assignation
elif page.startswith("4"):
    st.title("Placer un utilisateur fictif dans un niveau")
    how_to("4")
    st.warning("Démonstration avec un **utilisateur inventé**. Ne saisissez aucune donnée d'une vraie personne.")
    c1, c2 = st.columns(2)
    minutes = c1.number_input("Minutes actives par jour", min_value=0.0, max_value=1440.0, value=120.0, step=5.0)
    age = c2.number_input("Âge", min_value=13, max_value=100, value=30, step=1)
    res = assign(minutes, age)
    badges = "".join(
        f'<span style="display:inline-block;padding:10px 16px;margin:0 6px 6px 0;border-radius:10px;'
        f'background:{LEVEL_COLORS[n]};color:{LEVEL_TEXT[n]};font-weight:{700 if n == res["niveau"] else 400};'
        f'opacity:{1.0 if n == res["niveau"] else 0.3};border:{"3px solid #111" if n == res["niveau"] else "3px solid transparent"}">{n}</span>'
        for n in V_LAB)
    st.markdown(badges, unsafe_allow_html=True)
    st.success(f"Niveau d'exposition : **{res['niveau']}** ({res['plage']})")
    if res["ciblable"]:
        st.write("Ciblage possible, sous réserve d'une base légale (voir page 7).")
    else:
        st.write("**Mineur : exclu de tout ciblage.**")
    st.caption("Seules deux informations détenues pour tous les utilisateurs sont utilisées : le temps actif et l'âge. "
               "Le niveau de stress n'est volontairement **pas** affiché ici : en déduire un état pour une personne "
               "reviendrait à inférer une donnée de santé.")

# ----------------------------------------------------------------- 5. Méthode
elif page.startswith("5"):
    st.title("Méthode et preuves")
    how_to("5")
    st.markdown("""
**Segmentation retenue** : 5 niveaux du temps actif quotidien (quantiles appris sur 70 % des utilisateurs, évalués sur 30 %).

**Pourquoi des règles plutôt que K-means** : à même nombre de segments, K-means explique moins bien le stress,
et ses segments sont moins stables. L'usage forme un continuum, sans groupes naturellement séparés.
""")
    comp = load_csv("comparaison_segmentations.csv", index_col=0)
    gains = load_csv("gains_variables.csv", index_col=0)
    sante = load_csv("corr_sante.csv", index_col=0)
    meta = load_csv("meta.csv", index_col=0)
    if comp is not None:
        st.subheader("Comparaison des segmentations (jeu de test)")
        st.dataframe(comp, **DF_W)
    if gains is not None:
        st.subheader("Gain de R² de chaque variable ajoutée à (minutes actives + âge)")
        st.dataframe(gains, **DF_W)
    if sante is not None:
        st.subheader("Santé et sommeil contre le temps actif (corrélation de Spearman)")
        st.dataframe(sante, **DF_W)
    if meta is not None:
        st.subheader("Indicateurs clés")
        st.dataframe(meta, **DF_W)
    if all(x is None for x in (comp, gains, sante, meta)):
        st.info("Les tables de preuves ne sont pas exportées. Ajouter la cellule d'export complémentaire du notebook.")

# ----------------------------------------------------------------- 6. Limites
elif page.startswith("6"):
    st.title("Ce que ces données ne permettent pas de dire")
    st.markdown("""
* **Pas de causalité.** Association seulement : le stress peut pousser à scroller autant que l'inverse.
* **Panel de volontaires.** Les membres d'une étude de bien-être ne représentent pas forcément tous les utilisateurs.
* **Réplica synthétique.** Stress et bonheur sont indépendants entre eux, et sommeil et santé sont indépendants de
  tout. Ce sont des signes de structure générée. Aucun chiffre ne se transpose à de vrais utilisateurs.
* **Auto-déclaration et échelles différentes.** Stress sur 0-40, bonheur sur 1-10 : on ne compare pas leurs moyennes brutes.
* **Plancher et plafond.** Une partie des utilisateurs est collée aux bornes des échelles et à environ 5 minutes par
  jour (plancher du générateur) ; l'effet de l'usage est probablement sous-estimé aux extrêmes.
* **Un seul axe d'usage.** La composition du temps (reels, messages…) ne se distingue pas dans ce réplica.
* **Seuil de « stress élevé » ≥ 30.** C'est un choix de l'équipe, pas une valeur clinique.
""")

# ----------------------------------------------------------------- 7. Protection
else:
    st.title("Protection des données (UE et Royaume-Uni)")
    st.caption("Analyse de l'équipe, à faire valider par le DPO ou un juriste.")
    st.markdown("""
* **Changement de finalité.** Le panel a consenti à une étude de bien-être, pas à du ciblage de fonctionnalités.
* **Variables utilisables pour le ciblage** : le temps actif quotidien uniquement (minimisation). Stress, bonheur, santé,
  profil (revenu, relation, enfants…) n'entrent jamais.
* **Un niveau peut révéler la santé.** Avec le seul temps actif, on devine un stress élevé avec une AUC d'environ 0,90 :
  appartenir à un niveau élevé est une **inférence de santé** (RGPD art. 9).
* **Garde-fous.** Niveaux nommés par le volume, jamais par le stress ; pas de publicité ciblée sur ces niveaux ;
  fonctionnalités de bien-être activées **par l'utilisateur** ; analyse d'impact avant déploiement.
* **Mineurs (< 18 ans)** : exclus du ciblage (DSA art. 28, Age Appropriate Design Code).
* **Ce tableau de bord** n'affiche que des agrégats, aucun groupe de moins de 20 personnes, aucune ligne individuelle.
""")