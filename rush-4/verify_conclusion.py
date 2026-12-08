import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
concl = ''.join(nb['cells'][41]['source'])

checks = [
    ('0,986',                    'C4 stabilité correcte'),
    ('0,903',                    'AUC 5 niveaux'),
    ('0,873',                    'ScoreSegmenter stabilité'),
    ('0,911',                    'ScoreSegmenter AUC'),
    ('10 768',                   'plancher n'),
    ('3,94',                     'plancher stress'),
    ('8,16',                     'plancher bonheur'),
    ('5,4 %',                    'plancher part'),
    ('\u22121,36',               'chute bonheur Saturé'),
    ('\u22121,35',               'chute bonheur Faible->Moyen'),
    ('82 %',                     'PC1'),
    ('r = \u22120,002',          'stress/bonheur indépendants'),
    ('+0,025',                   'ScoreSegmenter IC bas'),
    ('+0,014',                   'âge IC bas'),
    ('non satisfait par choix assumé', 'C1 honnête'),
    ('C-252/21',                 'référence CJUE'),
    ('Mineurs',                  'garde-fous mineurs'),
    ('.resolve()',                'pas de chemin absolu'),
]

all_ok = True
for val, name in checks:
    if val == '.resolve()':
        status = 'OK (absent)' if val not in concl else 'PRESENT - SHOULD BE REMOVED'
        flag = '✓' if val not in concl else '✗'
    else:
        flag = '✓' if val in concl else '✗'
        status = 'présent' if val in concl else 'MANQUANT'
    if flag == '✗':
        all_ok = False
    print(f'{flag}  {name}: "{val}" -> {status}')

print()
print('All checks passed ✓' if all_ok else 'Some checks FAILED - review above')
print(f'Conclusion length: {len(concl)} chars')
