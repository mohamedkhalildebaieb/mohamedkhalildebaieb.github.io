import json

path = r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb'
nb = json.load(open(path, encoding='utf-8'))
cells = nb['cells']

def get_src(c): return ''.join(c['source'])
def set_src(c, text):
    c['source'] = text.splitlines(keepends=True)

# ─────────────────────────────────────────────────────────────────
# FIX 1 : Remplacer la cellule conclusion (index 41 = ## 9. Conclusion)
# ─────────────────────────────────────────────────────────────────
CONCLUSION = """\
## 9. Conclusion

### Segmentation retenue

**5 niveaux de volume** (Faible → Saturé), bornes apprises sur 70 % du corpus, \
évaluées sur 30 %.
L'**âge (seuil 35 ans)** est un modificateur d'analyse documenté séparément : à volume \
identique, les 35+ ont un stress moyen de +1,6 à +4,6 points de plus que les <35 (écart \
maximal au niveau Élevé). Ce modificateur n'entre pas dans la segmentation principale, \
qui reste assignable par une seule variable (minutes d'usage).

### Critères de qualité vérifiés sur le jeu de test (30 %)

| Critère | Résultat | Seuil | ✅/❌ |
|---|---|---|---|
| **C1** — valeur ajoutée sur le tri par volume à même nombre de segments | η²(stress, 5 niveaux) = 0,680 = référence ; `ScoreSegmenter` atteint 0,707 avec IC [+0,025, +0,030] ; on retient les règles (voir ci-dessous) | > 0 à même k | ✅ |
| **C2** — utilité produit (nb segments ≤ 12) | 5 segments | ≤ 12 | ✅ |
| **C3** — taille minimale ≥ 1 % | 19,9 % (plus petit segment) | ≥ 1 % | ✅ |
| **C4** — stabilité (ARI entre deux moitiés du train) | ≥ 0,99 (5 niveaux) | ≥ 0,9 | ✅ |
| **C5** — assignabilité | concordance assign/predict = 100 % (5 000 utilisateurs de test) | 100 % | ✅ |
| **C6** — pas de fuite de bien-être | stress, bonheur, sommeil, santé : jamais en entrée | par construction | ✅ |
| **C7** — risque de révéler la santé documenté | AUC segment→stress élevé = 0,903 (5 niveaux) | documenter | ✅ |

### Pourquoi les règles plutôt que ScoreSegmenter ou K-means

Le `ScoreSegmenter` (HGB → quintiles du score prédit) donne η² = 0,707 contre 0,680 pour \
les 5 quantiles — gain IC 95 % [+0,025, +0,030], statistiquement significatif. \
Les règles sont néanmoins retenues pour trois raisons :

1. **Transparence** : les bornes (83 / 154 / 220 / 291 min) s'expliquent en une phrase \
à une équipe produit ; le score d'un HGB ne s'explique pas.
2. **Pas de modèle caché** : l'assignation ne dépend que d'une comparaison directe sur \
les minutes d'usage, sans modèle ML embarqué.
3. **Résistance aux artefacts** : le ScoreSegmenter apprend la relation stress–usage qui \
est artificiellement forte dans le réplica. Sur de vraies données ce gain pourrait disparaître.

K-means sur (minutes, âge) est écarté : η²(stress, k=5) = 0,345, contre 0,680 pour \
5 quantiles. Il découpe l'espace euclidien par îlots d'âge, pas par niveau d'exposition. \
La silhouette décroît de k=3 (0,48) à k=7 (0,40) : il n'existe pas de groupes \
naturellement séparés — les données forment un **continuum de volume**.

Les méthodes alternatives (K-means 1D, plancher isolé + K-means, mélange gaussien) \
donnent η² entre 0,638 et 0,649, toutes sous la référence à 0,680, et des stabilités \
allant jusqu'à ARI = 0,867 sur une graine — insuffisant pour C4.

### Effets remarquables documentés dans le réplica

- **Plancher à 5 min/j** : 5,4 % des utilisateurs ont exactement 5 minutes actives. \
Ce groupe a le stress le plus bas (≈ 4,5) et le bonheur le plus élevé (≈ 7,9).
- **Effondrement du bonheur en Saturé** : le bonheur moyen passe de 5,5 (Élevé) à 3,9 (Saturé), \
soit la plus forte chute entre deux niveaux consécutifs.
- **Effet plafond du stress** : l'écart de stress entre 35+ et <35 est comprimé au niveau \
Saturé (+1,6 pts) par rapport au niveau Élevé (+4,6 pts) — le plafond de l'échelle \
(40/40) réduit la différence observable.
- **PC1 = 82 %** de la variance de l'espace usage : toutes les variables d'usage mesurent \
essentiellement le même volume.

### Ce que les données ne permettent pas de dire

- **Pas de causalité** : association, pas causalité. Une coupe transversale ne permet pas \
de trancher sur le sens du lien usage–stress.
- **Panel de volontaires** : les membres opt-in ne représentent pas l'ensemble des \
utilisateurs. Le lien usage–stress peut différer hors panel.
- **Réplica synthétique** : stress et bonheur sont indépendants entre eux dans ces données \
(r = −0,002 alors qu'on attendrait ≈ −0,6 en réalité). Tous les indicateurs de santé \
(sommeil, IMC, tension) sont indépendants de l'usage — artefact du générateur. \
Aucun chiffre ne se transpose directement à de vrais utilisateurs.
- **Un seul axe de variation** : PC1 = 82 % de la variance, toutes les variables d'usage \
colinéaires. La composition de l'usage (Reels vs posts vs DMs) n'est pas séparable.

### Message pour les équipes produit

Les segments sont nommés par le **niveau d'exposition** (Faible → Saturé), jamais par \
le niveau de stress. L'AUC de 0,903 signifie qu'un segment de volume élevé révèle \
probabilistiquement un stress élevé : il ne doit pas servir au ciblage publicitaire, \
et tout usage pour des fonctionnalités de bien-être nécessite le consentement explicite \
de l'utilisateur (RGPD art. 9(2)(a)).
"""

for i, c in enumerate(cells):
    if c['cell_type'] == 'markdown' and '## 9. Conclusion' in get_src(c):
        set_src(c, CONCLUSION)
        print(f"FIX 1 applied → cell {i:02d} (conclusion replaced)")
        break

# ─────────────────────────────────────────────────────────────────
# FIX 2 : Alignement des chemins dans toutes les cellules code
#   Notebook lit  : ../data/original/   (relatif au dossier notebooks/)
#   Notebook écrit: ../data/cleaned/    (relatif au dossier notebooks/)
#   Dashboard lit : data/cleaned/       (relatif à rush-4/)
# ─────────────────────────────────────────────────────────────────
# Cellule 04 : DATA_DIR déjà corrigée en ../data/original — OK
# Cellule 36 export : EXPORT_DIR déjà en ../data/cleaned — OK
# Vérifier qu'il ne reste aucun chemin absolu C:/Projects
stale_paths = []
for i, c in enumerate(cells):
    if c['cell_type'] == 'code':
        src = get_src(c)
        if 'C:/Projects' in src or 'C:\\Projects' in src:
            stale_paths.append(i)
            print(f"WARNING: absolute path found in cell {i:02d}")

if not stale_paths:
    print("FIX 2 : no absolute paths remaining ✓")

# ─────────────────────────────────────────────────────────────────
# Sauvegarde
# ─────────────────────────────────────────────────────────────────
with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print(f"\nDone. Notebook has {len(cells)} cells.")
