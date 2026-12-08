import json

path = r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb'
nb = json.load(open(path, encoding='utf-8'))
cells = nb['cells']

CONCLUSION = """\
## 9. Conclusion

### Objectif 1 — Lien entre usage et bien-être

Sur ce réplica synthétique de 200 000 utilisateurs :

| Indicateur | Spearman ρ avec V | R² (HGB, V + âge) |
|---|---|---|
| Stress (0–40) | **+0,84** | **0,74** |
| Bonheur (1–10) | **−0,36** | **0,17** |
| Sommeil, exercice, IMC, tension, pas, loisirs, vie sociale | ≈ 0 (tous < 0,01) | — |

Le stress augmente fortement et de façon quasi-linéaire avec le temps actif.
Le bonheur baisse plus faiblement. Tous les autres indicateurs de santé sont
indépendants de l'usage — c'est un résultat en soi, ou un artefact du générateur.

Profil des 5 niveaux (segmentation principale) :

| Niveau | Stress moy. | Part stress élevé (≥ 30) | Bonheur moy. |
|---|---|---|---|
| Faible (≤ 83 min) | 6,4 / 40 | 0 % | 7,1 / 10 |
| Moyen (83–154 min) | 12,7 / 40 | 1 % | 5,8 / 10 |
| Élevé (154–220 min) | 20,0 / 40 | 13 % | 5,5 / 10 |
| Très élevé (220–291 min) | 27,3 / 40 | 41 % | 5,2 / 10 |
| Saturé (> 291 min) | 33,6 / 40 | 79 % | 3,9 / 10 |

### Objectif 2 — Segmentation retenue

**5 niveaux de volume**, bornes [83 / 154 / 220 / 291 min] apprises sur 70 % du
corpus et évaluées sur 30 %. L'âge (seuil 35 ans) est un **modificateur d'analyse**
documenté séparément : à volume identique, les 35+ ont un stress moyen de +1,6 à
+4,6 points de plus que les < 35 (écart maximal au niveau Élevé, +4,6 pts).

### Critères de qualité vérifiés sur le jeu de test (30 %)

| # | Critère | Résultat | Seuil | |
|---|---|---|---|---|
| **C1** | Valeur ajoutée sur le tri par volume | La segmentation retenue **est** le tri par volume (η² = 0,680 = référence). L'âge ajoute +0,014 à +0,017 d'η² à 20 segments ; le score prédit ajoute +0,025 à +0,030 à 5 segments — tous deux écartés pour lisibilité et stabilité. | > 0 | ⚠️ non satisfait par choix assumé |
| **C2** | Utilité produit (nb segments ≤ 12) | 5 segments | ≤ 12 | ✅ |
| **C3** | Taille minimale ≥ 1 % | 19,9 % (plus petit segment) | ≥ 1 % | ✅ |
| **C4** | Stabilité ARI ≥ 0,9 | 0,986 (deux moitiés du train) | ≥ 0,9 | ✅ |
| **C5** | Assignabilité 100 % | Concordance assign/predict = 100 % (5 000 utilisateurs de test) | 100 % | ✅ |
| **C6** | Pas de fuite de bien-être | Stress, bonheur, sommeil, santé : jamais en entrée | par construction | ✅ |
| **C7** | Risque de révéler la santé documenté | AUC segment→stress élevé = 0,903 (5 niveaux) | documenter | ✅ |

### Pourquoi les règles plutôt que ScoreSegmenter ou K-means

Le `ScoreSegmenter` (HGB → quintiles du score prédit) donne η² = 0,707 contre
0,680 pour les 5 quantiles — gain IC 95 % [+0,025, +0,030]. Il est écarté pour
deux raisons chiffrées :

1. **Stabilité insuffisante** : ARI = 0,873 entre deux moitiés du train, sous
   le seuil de 0,9 (C4).
2. **AUC plus haute** : 0,911 contre 0,903 pour les règles — il révèle davantage
   d'informations de santé, ce qui aggrave le risque RGPD (C7).

K-means sur (minutes, âge) est écarté : η²(stress, k=5) = 0,345, contre 0,680
pour 5 quantiles. Il découpe l'espace euclidien par îlots d'âge, pas par niveau
d'exposition — le cluster k=3 l'illustre : il isole un groupe jeune (âge moyen
25 ans, η² = 0,194) plutôt que des niveaux de volume. La silhouette décroît de
k=3 (0,48) à k=7 (0,40) : les données forment un **continuum de volume**, sans
groupes naturellement séparés.

Les alternatives 1D (K-means 1D, plancher isolé + K-means, mélange gaussien)
donnent η² entre 0,638 et 0,649, toutes sous la référence à 0,680, avec une
stabilité pouvant descendre à ARI = 0,867.

### Effets remarquables documentés dans le réplica

- **Plancher à 5 min/j** : 5,4 % des utilisateurs ont exactement 5 minutes
  actives (n = 10 768). Ce groupe a le stress moyen le plus bas (3,94 / 40)
  et le bonheur le plus élevé (8,16 / 10).
- **Bonheur stable de Moyen à Très élevé, puis effondrement en Saturé** :
  le bonheur passe de 5,75 (Moyen) à 5,51 (Élevé) à 5,23 (Très élevé) — chutes
  de −0,24 et −0,28 — puis s'effondre à 3,87 (Saturé), soit −1,36. La chute
  Faible → Moyen est également de −1,35. Ces deux transitions encadrent une zone
  quasi-stable.
- **Effet plafond du stress** : l'écart entre 35+ et < 35 se comprime au niveau
  Saturé (+1,6 pts) par rapport au niveau Élevé (+4,6 pts), probablement dû au
  plafond de l'échelle à 40.
- **PC1 = 82 %** de la variance de l'espace usage : toutes les variables d'usage
  mesurent essentiellement le même volume. La composition de l'usage n'est pas
  séparable dans ce réplica.

### Ce que les données ne permettent pas de dire

- **Pas de causalité** : association, pas causalité. Une coupe transversale ne
  permet pas de trancher sur le sens du lien usage–stress.
- **Panel de volontaires** : les membres opt-in ne représentent pas l'ensemble
  des utilisateurs. Le lien usage–stress peut différer hors panel.
- **Réplica synthétique** : stress et bonheur sont indépendants entre eux dans
  ces données (r = −0,002) — signe de structure artificielle. Tous les indicateurs
  de santé sont indépendants de l'usage. Aucun chiffre ne se transpose directement
  à de vrais utilisateurs.
- **Un seul axe de variation** : PC1 = 82 %, toutes variables d'usage colinéaires.

### Protection des données (UE / Royaume-Uni)

AUC = 0,903 : appartenir au segment Saturé révèle **probabilistiquement** un stress
élevé. CJUE C-252/21 : des données dont on déduit des informations sensibles peuvent
relever de l'art. 9 RGPD.

| Usage | Position |
|---|---|
| Ciblage publicitaire | ❌ Interdit (DSA art. 26(3), art. 28(2) pour mineurs) |
| Fonctionnalités bien-être (opt-in) | ✅ Possible avec consentement explicite art. 9(2)(a) + AIPD art. 35 |
| Rapports internes agrégés (> 20 utilisateurs) | ✅ Autorisé |
| Mineurs (< 18 ans) | ❌ Exclus du ciblage — `assign()` retourne `ciblable=False` |

Variables autorisées pour segmenter et cibler : **minutes actives** uniquement
(seule variable utile, §4). L'âge en tranches peut s'y ajouter sous base légale.
Toutes les autres variables testées ont un gain < 0,005 en validation croisée (§4)
et sont exclues par minimisation des données (art. 5(1)(c) RGPD).

### Message pour les équipes produit

Les segments sont nommés par le **niveau d'exposition** (Faible → Saturé), jamais
par le niveau de stress. Ne pas exposer le stress moyen d'un segment dans les outils
produit. Toute fonctionnalité de bien-être ciblée sur un segment doit reposer sur le
consentement explicite de l'utilisateur.
"""

# Remplacer la cellule conclusion
for i, c in enumerate(cells):
    if c['cell_type'] == 'markdown' and '## 9. Conclusion' in ''.join(c['source']):
        c['source'] = CONCLUSION.splitlines(keepends=True)
        print(f"Conclusion replaced at cell {i:02d}")
        break

# ── Cellule 18 : décision sur les variables ──────────────────────────────────
CELL18_NEW = """\
### Décision sur les variables

Le tableau ci-dessus teste 31 variables (ou groupes). **Aucune n'atteint le seuil
de gain de 0,005** en R² de validation croisée, ni pour le stress ni pour le bonheur.
Les gains sont tous négatifs ou nuls, avec une plage de −0,0009 à +0,0001.

Conséquence : la segmentation n'utilise que **minutes actives + âge**, les deux
seules variables qui ajoutent quelque chose (§ 4, cellule suivante). Toute autre
variable est exclue, ce qui satisfait aussi la **minimisation des données**
(RGPD art. 5(1)(c), § 8).

On ne teste pas le sommeil, la santé ni le bonheur comme entrées : ces champs
n'existent que pour le panel, donc un nouvel utilisateur ne pourrait pas être
assigné (critère C6).
"""

for i, c in enumerate(cells):
    if c['cell_type'] == 'markdown' and 'Décision sur les variables' in ''.join(c['source']):
        c['source'] = CELL18_NEW.splitlines(keepends=True)
        print(f"Cell 18 (variable decision) replaced at cell {i:02d}")
        break

# ── Export cell : remplacer .resolve() par chemin relatif ────────────────────
for i, c in enumerate(cells):
    if c['cell_type'] == 'code' and 'EXPORT_DIR' in ''.join(c['source']) and '.resolve()' in ''.join(c['source']):
        src = ''.join(c['source'])
        src = src.replace(
            'print("\\nTous les exports dans :", EXPORT_DIR.resolve())',
            'print("\\nTous les exports dans : data/cleaned/")'
        )
        c['source'] = src.splitlines(keepends=True)
        c['outputs'] = []
        c['execution_count'] = None
        print(f"Export cell .resolve() fixed at cell {i:02d}")
        break

with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print(f"\nDone. {len(cells)} cells.")
