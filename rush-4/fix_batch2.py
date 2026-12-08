import json

path = r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb'
nb = json.load(open(path, encoding='utf-8'))
cells = nb['cells']

def get_src(c): return ''.join(c['source'])
def set_src(c, text):
    c['source'] = text.splitlines(keepends=True)
    c['outputs'] = []
    c['execution_count'] = None

# ─────────────────────────────────────────────────────────────────
# FIX A : Cellule 25 — stabilité pour les deux segmentations
# ─────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'Stabilité des règles' in get_src(c) and 'RuleSegmenter(5, (35,)).fit(h1)' in get_src(c):
        new = """\
# Critère C4 : stabilité
# Bornes ajustées sur deux moitiés différentes du train, appliquées au test
rng = np.random.RandomState(SEED); perm = rng.permutation(len(tr))
h1, h2 = tr.iloc[perm[:len(tr)//2]], tr.iloc[perm[len(tr)//2:]]

for name, cuts in [("5 niveaux (retenue)", ()), ("5 niveaux x 2 âges", (35,))]:
    l1 = RuleSegmenter(5, cuts).fit(h1).predict(te)
    l2 = RuleSegmenter(5, cuts).fit(h2).predict(te)
    print(name, "| stabilité ARI :", round(ari(l1, l2), 4))

# K-means : graines différentes
labs = [km_pipeline("min_age", 5, seed=s).fit(tr[KM_COLS["min_age"]].to_numpy(float)).predict(te[KM_COLS["min_age"]].to_numpy(float)) for s in range(5)]
print("Stabilité de K-means (ARI vs graine 0) :", [round(ari(labs[0], l), 3) for l in labs[1:]])

# Critères C3 et C5 sur la segmentation finale (5 niveaux)
share_te = pd.Series(FINAL.predict(te)).value_counts(normalize=True)
print("\\nPlus petit segment (test, 5 niveaux) :", round(share_te.min(), 4), "| nombre de segments :", len(share_te))
share_te2 = pd.Series(FINAL_AGE2.predict(te)).value_counts(normalize=True)
print("Plus petit segment (test, 5×2 âge)    :", round(share_te2.min(), 4), "| nombre de segments :", len(share_te2))
if share_te.min() < MIN_SEG_SHARE: print("ATTENTION : un segment est sous le seuil de 1 %")
"""
        set_src(c, new)
        print(f"FIX A applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────
# FIX B : Cellule 36 — supprimer (doublon export)
# ─────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'segmentation_config.json' in get_src(c) and 'Path("segmentation_config.json")' in get_src(c):
        cells.pop(i)
        print(f"FIX B applied → cell {i:02d} deleted (old config export)")
        break

# ─────────────────────────────────────────────────────────────────
# FIX C : Cellule export dashboard — corriger seg10 + config JSON
# ─────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'dashboard_export' in get_src(c) and 'EXPORT_DIR' in get_src(c):
        new = """\
# =====================================================================
# EXPORT DES TABLES POUR LE TABLEAU DE BORD (dashboard_export)
# Toutes les tables sont agrégées — aucune ligne individuelle.
# =====================================================================
import json as _json
from pathlib import Path as _Path

EXPORT_DIR = _Path("../data/cleaned")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# --- Table 1 : courbe stress/bonheur (20 tranches) ---
curve20 = D.groupby("pct20").agg(
    n=(V, "size"),
    minutes_med=(V, "median"),
    stress=(S, "mean"),
    bonheur=(H, "mean"),
    stress_01=("stress_01", "mean"),
    bonheur_01=("bonheur_01", "mean"),
).round(3).reset_index()
curve20 = mask_small(curve20)
curve20.to_csv(EXPORT_DIR / "curve20.csv", index=False)
print("curve20.csv →", len(curve20), "lignes")

# --- Table 2 : profil des 5 niveaux ---
profil5 = D.groupby("niveau").agg(
    n=(S, "size"),
    minutes_med=(V, "median"),
    age_moyen=("age", "mean"),
    part_mineurs=("age", lambda x: (x < 18).mean()),
    part_50plus=("age", lambda x: (x >= 50).mean()),
    sessions_par_jour=("sessions_per_day", "mean"),
    posts_par_semaine=("posts_created_per_week", "mean"),
    likes_par_jour=("likes_given_per_day", "mean"),
    dms_envoyes_semaine=("dms_sent_per_week", "mean"),
    stress=(S, "mean"),
    part_stress_haut=("stress_haut", "mean"),
    bonheur=(H, "mean"),
    sommeil=("sleep_hours_per_night", "mean"),
).round(3)
profil5["part_users"] = (profil5.n / len(D)).round(3)
profil5 = mask_small(profil5).loc[V_LAB5]
profil5.to_csv(EXPORT_DIR / "profil5.csv")
print("profil5.csv →", len(profil5), "lignes")

# --- Table 3 : 10 segments (5 niveaux x 2 âges) pour l'analyse par âge ---
D["seg_age2_label"] = pd.Series(FINAL_AGE2.predict(D), index=D.index).map(label_of_age2)
seg10 = D.groupby("seg_age2_label").agg(
    n=(S, "size"),
    minutes_med=(V, "median"),
    stress=(S, "mean"),
    part_stress_haut=("stress_haut", "mean"),
    bonheur=(H, "mean"),
    part_mineurs=("age", lambda x: (x < 18).mean()),
).round(3)
seg10["part_users"] = (seg10.n / len(D)).round(3)
seg10 = mask_small(seg10)
seg10.to_csv(EXPORT_DIR / "seg10.csv")
print("seg10.csv →", len(seg10), "lignes")

# --- Table 4 : corrélations usage vs bien-être ---
corr_usage = pd.DataFrame({
    "variable": [V] + USAGE_ALL,
    "r_stress":  [D[[V] + USAGE_ALL].corrwith(D[S], method="spearman")[c] for c in [V] + USAGE_ALL],
    "r_bonheur": [D[[V] + USAGE_ALL].corrwith(D[H], method="spearman")[c] for c in [V] + USAGE_ALL],
}).round(4)
corr_usage.to_csv(EXPORT_DIR / "corr_usage.csv", index=False)
print("corr_usage.csv →", len(corr_usage), "lignes")

# --- Config segmentation (JSON) ---
# FINAL = 5 niveaux purs (age_cuts vide) — segmentation principale
# FINAL_AGE2 = 5 × 2 âge — modificateur d'analyse uniquement
config = {
    "volume_variable": V,
    "volume_edges_minutes": [round(float(x), 2) for x in FINAL.edges_],
    "volume_labels": V_LAB,
    "age_cuts": [],                          # segmentation principale sans âge
    "age_modifier_cut": 35,                  # seuil pour l'analyse par âge
    "age_labels": A_LAB,
    "min_age_targeting": 18,
    "seed": SEED,
    "stress_high_threshold": round(STRESS_HIGH, 1),
}
(EXPORT_DIR / "segmentation_config.json").write_text(
    _json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("segmentation_config.json ✓")
print("\\nTous les exports dans :", EXPORT_DIR.resolve())
"""
        set_src(c, new)
        print(f"FIX C applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────
# Reset outputs sur toutes les cellules périmées
# (25, 29, 30, 34, 37 — elles seront recalculées à l'exécution)
# ─────────────────────────────────────────────────────────────────
stale_keywords = [
    'STRESS_HIGH',           # cell 29
    'AUC « segment',         # cell 34
    'AUC, 5 niveaux',        # cell 37
]
for i, c in enumerate(cells):
    if c['cell_type'] == 'code':
        src = get_src(c)
        if any(kw in src for kw in stale_keywords):
            if c.get('execution_count') is not None:
                c['outputs'] = []
                c['execution_count'] = None
                print(f"Reset outputs → cell {i:02d}")

# ─────────────────────────────────────────────────────────────────
# Sauvegarde
# ─────────────────────────────────────────────────────────────────
with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print(f"\nDone. Notebook has {len(cells)} cells.")
