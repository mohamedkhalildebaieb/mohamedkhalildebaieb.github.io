import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
cells = nb['cells']

# Print full source of each cell
for i, c in enumerate(cells):
    ctype = c['cell_type']
    src = ''.join(c['source'])
    print(f"\n{'='*70}")
    print(f"CELL {i:02d} [{ctype.upper()}]")
    print('='*70)
    print(src[:3000])  # first 3000 chars per cell
    if len(src) > 3000:
        print(f"... [truncated, total {len(src)} chars]")

    # Print outputs for code cells
    if ctype == 'code':
        outputs = c.get('outputs', [])
        if outputs:
            print("--- OUTPUTS ---")
            for o in outputs:
                ot = o.get('output_type', '')
                if ot == 'stream':
                    text = ''.join(o.get('text', []))[:1000]
                    print(f"[STDOUT]: {text}")
                elif ot in ('display_data', 'execute_result'):
                    keys = list(o.get('data', {}).keys())
                    print(f"[{ot.upper()}]: data keys={keys}")
                elif ot == 'error':
                    print(f"[ERROR]: {o.get('ename','')} - {o.get('evalue','')}")
