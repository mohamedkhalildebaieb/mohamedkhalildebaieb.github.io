import pandas as pd, numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

SEED = 0
np.random.seed(SEED)
D = pd.read_csv(r'c:\Projects\rush-4\data\original\instagram_users_lifestyleSafe.csv')

V = 'daily_active_minutes_instagram'
S = 'perceived_stress_score'
H = 'self_reported_happiness'
USAGE_COLS = ['sessions_per_day', 'time_on_feed_per_day', 'time_on_reels_per_day',
              'time_on_explore_per_day', 'time_on_messages_per_day', 'reels_watched_per_day',
              'stories_viewed_per_day', 'posts_created_per_week', 'ads_viewed_per_day']

Xs = StandardScaler().fit_transform(np.log1p(D[[V] + USAGE_COLS]))
km5 = KMeans(n_clusters=5, random_state=SEED, n_init=10)
D['segment'] = km5.fit_predict(Xs)

# Remap segments sorted by median volume
order = D.groupby('segment')[V].median().sort_values()
remap = {old: new for new, old in enumerate(order.index)}
D['segment'] = D['segment'].map(remap)

print("=== SEGMENTS TRIES PAR VOLUME CROISSANT ===")
print()
names = ['Utilisateurs dormants', 'Consommateurs legers', 'Consommateurs moderes',
         'Utilisateurs intensifs', 'Ultra-intensifs']

for k in range(5):
    mask = D['segment'] == k
    sub = D[mask]
    print(f"Seg {k} | n={mask.sum():6d} | {100*mask.mean():.1f}% | V_med={sub[V].median():5.0f} min/j | stress={sub[S].mean():.1f}/40 | bonheur={sub[H].mean():.1f}/10 | '{names[k]}'")

print()
print("=== POURQUOI LES CLUSTERS = TRANCHES DE VOLUME ===")
print()
print("Correlations Spearman entre daily_active_minutes et les autres variables:")
for col in USAGE_COLS:
    r = D[[V, col]].corr(method='spearman').iloc[0,1]
    print(f"  {col:35s}: r={r:.3f}")

print()
print("=> Toutes les variables usage sont quasi-lineairement liees a V.")
print("   K-means voit 10 dimensions mais elles racontent toutes la meme histoire.")
print("   Resultat = 5 tranches de volume, comme pd.qcut(V, 5).")

print()
print("=== COMPARAISON AVEC QD.QCUT (tri pur par volume) ===")
D['vol5'] = pd.qcut(D[V], q=5, labels=False)
for k in range(5):
    mask = D['vol5'] == k
    sub = D[mask]
    print(f"Vol{k} | n={mask.sum():6d} | {100*mask.mean():.1f}% | V_med={sub[V].median():5.0f} min/j | stress={sub[S].mean():.1f}/40 | bonheur={sub[H].mean():.1f}/10")

print()
print("=== ECART ENTRE K-MEANS ET VOLUME-RANKING ===")
print()
print("K-means eta2(stress):", end=" ")
def eta2(y, g):
    y = pd.Series(np.asarray(y, dtype=float))
    g = pd.Series(np.asarray(g))
    grp = y.groupby(g)
    within = (grp.var(ddof=0) * grp.size()).sum()
    return 1 - within / (len(y) * y.var(ddof=0))

print(round(eta2(D[S], D['segment']), 4))
print("Volume  eta2(stress):", round(eta2(D[S], D['vol5']), 4))
print()
print("=> Volume ranking explique PLUS de variance du stress que K-means.")
print("   Raison: K-means optimise la distance euclidienne dans l'espace usage,")
print("   pas la separation du stress. Ses frontieres ne coincident pas parfaitement")
print("   avec les frontières optimales pour predire le stress.")
print()
print("=== DISTRIBUTION DU STRESS (preuve que c'est artificiel) ===")
vc = D[S].value_counts().sort_index()
print(f"Valeurs uniques stress: {D[S].nunique()} (de 0 a 40)")
print(f"Chaque valeur apparait entre {vc.min()} et {vc.max()} fois (std={vc.std():.1f})")
print("=> Distribution UNIFORME = artefact du generateur synthetique")
print()
print("=== STRESS vs BONHEUR ===")
r_sh = D[[S, H]].corr(method='spearman').iloc[0,1]
print(f"Spearman(stress, bonheur) = {r_sh:.4f}")
print("=> Quasiment 0 = les deux ont ete generes INDEPENDAMMENT")
print("   Dans la realite: r ~= -0.5 a -0.7")
