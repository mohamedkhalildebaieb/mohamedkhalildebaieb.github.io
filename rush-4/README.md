# Rush 4 — Instagram User Segmentation

## Organisation du dépôt

```
rush-4/
├── data/
│   ├── original/          ← extraits synthétiques fournis (ne pas modifier)
│   │   ├── instagram_usage_lifestyleSafe.csv
│   │   └── instagram_users_lifestyleSafe.csv
│   └── cleaned/           ← tables agrégées générées par le notebook
│       ├── curve20.csv
│       ├── profil5.csv
│       ├── seg10.csv
│       ├── corr_usage.csv
│       └── segmentation_config.json
├── notebooks/
│   └── instagram_segmentation.ipynb   ← notebook principal
├── app.py                 ← dashboard Streamlit
└── README.md
```

## Chemins

- Le notebook lit depuis `../data/original/` (relatif à `notebooks/`).
- Le notebook écrit les tables agrégées dans `../data/cleaned/` (relatif à `notebooks/`).
- Le dashboard (`app.py`) lit depuis `data/cleaned/` (relatif à la racine `rush-4/`).

Pour surcharger le dossier de données : `export RUSH4_DATA_DIR=/chemin/vers/data/original`

## Lancer le notebook

```bash
cd notebooks
jupyter lab instagram_segmentation.ipynb
# Kernel → Restart & Run All
```

Les fichiers `data/cleaned/` sont générés à la dernière cellule de code (export dashboard).
Le notebook doit s'exécuter de haut en bas sans erreur et produire tous les résultats
affichés dans la défense.

## Lancer le dashboard

```bash
# Depuis la racine rush-4/
# Générer les tables d'abord (Restart & Run All dans le notebook)
python -m streamlit run app.py
```

## Responsabilités

| Membre | Responsabilité |
|--------|---------------|
| À compléter | Exploration et choix des données (§ 2–3) |
| À compléter | Feature engineering et sélection des variables (§ 4) |
| À compléter | Segmentation et évaluation (§ 5) |
| À compléter | Profils et bien-être (§ 6) |
| À compléter | Limites, RGPD et dashboard (§ 7–8 + app.py) |

## Graine fixe

Tous les résultats sont reproductibles avec `SEED = 0`.
