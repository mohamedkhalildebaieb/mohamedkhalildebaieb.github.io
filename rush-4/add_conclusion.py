import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))

# ---- Markdown conclusion cell ----
conclusion_md = {
    "cell_type": "markdown",
    "id": "conclusion_finale",
    "metadata": {},
    "source": [
        "## 9. Conclusion\n",
        "\n",
        "### Ce que la segmentation apporte\n",
        "\n",
        "La segmentation retenue est **5 niveaux de volume × 2 tranches d'âge** (seuil 35 ans), "
        "apprise sur 70 % des utilisateurs et évaluée sur 30 %.\n",
        "\n",
        "| Critère | Résultat | Seuil | ✅/❌ |\n",
        "|---|---|---|---|\n",
        "| **C1** — valeur ajoutée sur le tri par volume | η²(stress) = 0.698 vs 0.680 (volume seul, 10 seg. comparables) ; gain IC 95 % [+0.014, +0.017] | > 0 | ✅ |\n",
        "| **C2** — utilité produit (nb de segments lisible) | 10 segments (5 niveaux × 2 âges) | ≤ 12 | ✅ |\n",
        "| **C3** — taille minimale | plus petit segment = 5,9 % du test | ≥ 1 % | ✅ |\n",
        "| **C4** — stabilité | ARI = 0.987 entre deux moitiés du train | ≥ 0.9 | ✅ |\n",
        "| **C5** — assignabilité | concordance assign/predict = 100 % (5 000 utilisateurs de test) | 100 % | ✅ |\n",
        "| **C6** — pas de fuite de bien-être | stress, bonheur, sommeil, santé : jamais en entrée | par construction | ✅ |\n",
        "| **C7** — risque de révéler la santé | AUC segment→stress élevé = 0.913 (documenté § 8) | documenter | ✅ |\n",
        "\n",
        "### Ce que l'âge ajoute au volume\n",
        "\n",
        "À volume d'usage identique, les utilisateurs de 35 ans et plus ont un stress moyen **+1,6 à +4,6 points** supérieur "
        "à celui des moins de 35 ans. L'écart est maximal dans les niveaux Moyen et Élevé (+3,7 et +4,6). "
        "C'est ce que le simple tri par volume ne révèle pas.\n",
        "\n",
        "### Pourquoi les règles plutôt que le ScoreSegmenter ou K-means\n",
        "\n",
        "Le `ScoreSegmenter` (HGB → quintiles du score prédit) donne η² = 0.707 contre 0.698 pour les règles "
        "— gain de 0.009, statistiquement significatif. Mais les règles sont retenues pour trois raisons :\n",
        "\n",
        "1. **Transparence** : les bornes (83 / 154 / 220 / 291 min, seuil d'âge 35 ans) s'expliquent en "
        "une phrase à une équipe produit ; le score d'un gradient boosting ne s'explique pas.\n",
        "2. **Pas de modèle interne caché** : l'assignation d'un nouvel utilisateur ne dépend que de deux "
        "lectures directes (minutes d'usage, âge), sans modèle ML embarqué.\n",
        "3. **Résistance aux artefacts** : le ScoreSegmenter apprend la relation stress–usage qui est "
        "artificiellement forte dans le réplica synthétique. Sur de vraies données, ce gain pourrait disparaître.\n",
        "\n",
        "K-means sur (minutes, âge) est écarté : η²(stress) = 0.345 (k=5) contre 0.680 pour les quantiles "
        "de volume — il découpe l'espace euclidien (minutes, âge) en créant des îlots d'âge, pas des niveaux "
        "d'exposition. La silhouette décroît de k=3 (0.48) à k=7 (0.40), confirmant qu'il n'existe pas de "
        "groupes naturellement séparés : les données forment un **continuum de volume**.\n",
        "\n",
        "### Ce que les données ne permettent pas de dire\n",
        "\n",
        "- **Pas de causalité** : l'association usage–stress est forte, mais une coupe transversale ne permet "
        "pas de dire si l'usage cause le stress ou l'inverse.\n",
        "- **Panel de volontaires** : les membres opt-in ne représentent pas l'ensemble des utilisateurs. "
        "Le lien usage–stress peut différer hors panel.\n",
        "- **Réplica synthétique** : plusieurs artefacts sont visibles (stress uniforme, tous les indicateurs "
        "de santé indépendants de l'usage, stress et bonheur indépendants entre eux). Aucun chiffre ne se "
        "transpose directement à de vrais utilisateurs.\n",
        "- **Un seul axe de variation** : toutes les variables d'usage mesurent le même volume "
        "(PC1 = 83 % de la variance). La composition de l'usage (type de contenu, posture active/passive) "
        "n'est pas séparable dans ce réplica.\n",
        "\n",
        "### Message pour les équipes produit\n",
        "\n",
        "Les segments sont nommés par le **niveau d'exposition** (Faible → Saturé), jamais par le niveau "
        "de stress. L'AUC de 0.913 signifie qu'un segment de volume élevé **révèle probabilistiquement** "
        "un stress élevé : il ne doit pas être utilisé pour du ciblage publicitaire, et tout usage pour "
        "des fonctionnalités de bien-être nécessite le consentement explicite de l'utilisateur (RGPD art. 9)."
    ]
}

# Insert the conclusion cell at the end (after cell 40, which is the last code cell)
nb['cells'].append(conclusion_md)

json.dump(nb, open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"Done. Notebook now has {len(nb['cells'])} cells.")
print("Last cell id:", nb['cells'][-1].get('id', 'no-id'))
