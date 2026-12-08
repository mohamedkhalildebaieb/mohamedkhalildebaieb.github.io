import json, copy

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
cells = nb['cells']

def get_src(cell): return ''.join(cell['source'])
def set_src(cell, text): cell['source'] = text.splitlines(keepends=True)

# ─────────────────────────────────────────────────────────────────────────────
# FIX 1 : Chemin de chargement → DATA_DIR  (cell 04, A = pd.read_csv(...))
# ─────────────────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'pd.read_csv("C:/Projects' in get_src(c):
        old = get_src(c)
        new = old.replace(
            'A = pd.read_csv("C:/Projects/rush-4/data/original/instagram_usage_lifestyleSafe.csv")',
            'DATA_DIR = Path(os.environ.get("RUSH4_DATA_DIR", "../data/original"))\n'
            'FILE_A = DATA_DIR / "instagram_usage_lifestyleSafe.csv"\n'
            'FILE_B = DATA_DIR / "instagram_users_lifestyleSafe.csv"\n'
            'A = pd.read_csv(FILE_A)'
        ).replace(
            'B = pd.read_csv("C:/Projects/rush-4/data/original/instagram_users_lifestyleSafe.csv")',
            'B = pd.read_csv(FILE_B)'
        )
        set_src(c, new)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"FIX 1 applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────────────────
# FIX 2 : bonheur_01 = (H-1)/9 au lieu de /10  (cell 27)
# ─────────────────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'bonheur_01' in get_src(c) and 'SCALE[H]' in get_src(c):
        old = get_src(c)
        new = old.replace(
            'D["bonheur_01"] = D[H] / SCALE[H]',
            '# Bonheur va de 1 à 10 → normalisation [0,1] : (x-1)/9\nD["bonheur_01"] = (D[H] - 1) / 9'
        )
        set_src(c, new)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"FIX 2 applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────────────────
# FIX 3 : Témoin zone — multiplier par nb modalités  (cell 20)
# ─────────────────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'TÉMOIN 5 volume x zone' in get_src(c):
        old = get_src(c)
        new = old.replace(
            'ctl = RuleSegmenter(5, ()).fit(tr).predict(te) * 2 + te.urban_rural.astype("category").cat.codes.to_numpy()',
            '# Témoin : on multiplie par le nombre de modalités de urban_rural\n'
            '_n_zone = te.urban_rural.nunique()\n'
            'ctl = RuleSegmenter(5, ()).fit(tr).predict(te) * _n_zone + te.urban_rural.astype("category").cat.codes.to_numpy()'
        )
        set_src(c, new)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"FIX 3 applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────────────────
# FIX 4 : Tableau âge §3 — ajouter tranche <18  (cell 13)
# ─────────────────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'age_grp' in get_src(c) and 'pd.cut' in get_src(c):
        old = get_src(c)
        new = old.replace(
            'D["age_grp"] = pd.cut(D.age, [0,17, 24, 34, 49, 120], labels=[ "0-17","18-24", "25-34", "35-49", "50+"])',
            'D["age_grp"] = pd.cut(D.age, [0, 17, 24, 34, 49, 120],\n'
            '                      labels=["<18", "18-24", "25-34", "35-49", "50+"])'
        )
        set_src(c, new)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"FIX 4 applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────────────────
# FIX 5 : Segmentation FINAL → RuleSegmenter(5, ()) — 5 niveaux SANS âge
#          + garder FINAL_AGE2 = 5×2 âge pour les tests AUC/stabilité
#          (cell 24)
# ─────────────────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'FINAL = RuleSegmenter(n_vol=5, age_cuts=(35,))' in get_src(c):
        old = get_src(c)
        # Remplacer la définition de FINAL
        new = old.replace(
            '# ---- Segmentation retenue : 5 tranches de volume x 2 tranches d\'âge (à confirmer par le tableau) ----\nFINAL = RuleSegmenter(n_vol=5, age_cuts=(35,)).fit(tr)',
            '# ---- Segmentation retenue : 5 niveaux de volume (sans croisement âge) ----\n'
            '# Le croisement avec l\'âge est analysé séparément (§5, §6) mais la\n'
            '# segmentation principale reste sur le volume seul pour la lisibilité produit.\n'
            'FINAL = RuleSegmenter(n_vol=5, age_cuts=()).fit(tr)\n'
            'FINAL_AGE2 = RuleSegmenter(n_vol=5, age_cuts=(35,)).fit(tr)  # pour AUC et stabilité'
        )
        # Adapter label_of pour FINAL sans âge
        new = new.replace(
            'A_LAB = ["<35", "35+"]\n\ndef label_of(code):\n    code = int(code); return f"{V_LAB[code // len(A_LAB)]} | {A_LAB[code % len(A_LAB)]}"',
            'A_LAB = ["<35", "35+"]\n\n'
            'def label_of(code):\n'
            '    """Label pour FINAL (5 niveaux sans âge)."""\n'
            '    return V_LAB[int(code)]\n\n'
            'def label_of_age2(code):\n'
            '    """Label pour FINAL_AGE2 (5 niveaux × 2 âges)."""\n'
            '    code = int(code); return f"{V_LAB[code // len(A_LAB)]} | {A_LAB[code % len(A_LAB)]}"'
        )
        set_src(c, new)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"FIX 5 applied → cell {i:02d}")
        break

# ─────────────────────────────────────────────────────────────────────────────
# FIX 6 : Ajouter cellule export dashboard (avant la conclusion)
# ─────────────────────────────────────────────────────────────────────────────
dashboard_export_code = """\
# =====================================================================
# EXPORT DES TABLES POUR LE TABLEAU DE BORD (dashboard_export)
# Toutes les tables sont agrégées — aucune ligne individuelle.
# =====================================================================
import json
from pathlib import Path

EXPORT_DIR = Path("../data/cleaned")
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

# --- Table 3 : écart âge (10 segments) ---
seg10 = D.groupby("seg_label").agg(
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
    "r_stress": [D[[V] + USAGE_ALL].corrwith(D[S], method="spearman")[c] for c in [V] + USAGE_ALL],
    "r_bonheur": [D[[V] + USAGE_ALL].corrwith(D[H], method="spearman")[c] for c in [V] + USAGE_ALL],
}).round(4)
corr_usage.to_csv(EXPORT_DIR / "corr_usage.csv", index=False)
print("corr_usage.csv →", len(corr_usage), "lignes")

# --- Config segmentation (JSON) ---
config = {
    "volume_variable": V,
    "volume_edges_minutes": [round(float(x), 2) for x in FINAL.edges_],
    "volume_labels": V_LAB,
    "age_cuts": list(FINAL_AGE2.age_cuts),
    "age_labels": A_LAB,
    "min_age_targeting": 18,
    "seed": SEED,
    "stress_high_threshold": round(STRESS_HIGH, 1),
}
(EXPORT_DIR / "segmentation_config.json").write_text(
    json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("segmentation_config.json ✓")
print("\\nTous les exports dans :", EXPORT_DIR.resolve())
"""

export_cell = {
    "cell_type": "code",
    "id": "dashboard_export_cell",
    "metadata": {},
    "source": dashboard_export_code.splitlines(keepends=True),
    "outputs": [],
    "execution_count": None,
}

# Insérer avant la conclusion (cell 41 = index -1 → index 41)
conclusion_idx = next(
    (i for i, c in enumerate(cells)
     if c['cell_type'] == 'markdown' and '## 9. Conclusion' in get_src(c)),
    len(cells)
)
cells.insert(conclusion_idx, export_cell)
print(f"FIX 6 applied → export cell inserted at index {conclusion_idx}")

# ─────────────────────────────────────────────────────────────────────────────
# Sauvegarde
# ─────────────────────────────────────────────────────────────────────────────
json.dump(nb, open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print(f"\nDone. Notebook has {len(nb['cells'])} cells.")
