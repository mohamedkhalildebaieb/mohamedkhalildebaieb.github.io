import json

path = r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb'
nb = json.load(open(path, encoding='utf-8'))

for i, c in enumerate(nb['cells']):
    if c['cell_type'] != 'code':
        continue
    src = ''.join(c['source'])
    if 'D.seg // 2' in src and 'D.seg % 2' in src:
        new_src = (
            "# Ce que les segments disent de plus que le tri par temps passé :\n"
            "# à volume égal, l'écart de stress entre <35 et 35+ (agrégats, effectifs masqués)\n"
            "# On utilise FINAL_AGE2 (5 × 2 âge) pour ce calcul spécifique\n"
            "seg2 = FINAL_AGE2.predict(D)\n"
            "pivot = D.groupby([seg2 // 2, seg2 % 2])[S].agg([\"mean\", \"size\"])\n"
            "pivot.loc[pivot[\"size\"] < MIN_CELL, \"mean\"] = np.nan\n"
            "tab = pivot[\"mean\"].unstack().round(2); tab.columns = A_LAB; tab.index = V_LAB\n"
            "tab[\"écart 35+ moins <35\"] = (tab[\"35+\"] - tab[\"<35\"]).round(2)\n"
            "print(\"Stress moyen à volume égal :\"); print(tab)\n"
        )
        c['source'] = new_src.splitlines(keepends=True)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"Fixed cell {i:02d}")
        break

with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Saved.")
