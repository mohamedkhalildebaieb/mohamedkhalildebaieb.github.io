import pandas as pd, numpy as np

D = pd.read_csv(r'c:\Projects\rush-4\data\original\instagram_users_lifestyleSafe.csv')
V = "daily_active_minutes_instagram"
S = "perceived_stress_score"
H = "self_reported_happiness"

for nom, m in [("V == 5", D[V] == 5), ("V <= 5", D[V] <= 5)]:
    print(nom, "| part :", round(m.mean(), 3),
          "| stress :", round(D.loc[m, S].mean(), 2),
          "| bonheur :", round(D.loc[m, H].mean(), 2),
          "| n :", m.sum())

# Bonheur par niveau pour verifier la chute
edges = [83.0, 154.0, 220.0, 291.0]
V_LAB = ["Faible", "Moyen", "Elevé", "Très élevé", "Saturé"]
D["niveau"] = pd.Series(
    np.searchsorted(edges, D[V].values, side="right")
).map(dict(enumerate(V_LAB)))

print()
for niv in V_LAB:
    sub = D[D["niveau"] == niv]
    print(f"{niv:12s}: bonheur={sub[H].mean():.2f}, stress={sub[S].mean():.2f}, n={len(sub)}")

# Chutes consécutives
vals = D.groupby("niveau")[H].mean().loc[V_LAB].values
print()
for i in range(len(vals)-1):
    print(f"{V_LAB[i]} -> {V_LAB[i+1]}: Δbonheur = {vals[i+1]-vals[i]:.3f}")

# ScoreSegmenter stability = 0.873 (from notebook output)
# Check notebook cell 38 output: "Stabilité du score (ARI entre deux moitiés du train) : 0.873"
print()
print("ScoreSegmenter AUC=0.911, stabilité=0.873 (depuis sorties notebook cell 38)")
