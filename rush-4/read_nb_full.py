import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
cells = nb['cells']

for i, c in enumerate(cells):
    ctype = c['cell_type']
    src = ''.join(c['source'])
    print(f"\n{'='*60}")
    print(f"CELL {i:02d} [{ctype.upper()}]")
    print('='*60)
    print(src)
