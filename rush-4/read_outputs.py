import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
cells = nb['cells']

for i, c in enumerate(cells):
    ctype = c['cell_type']
    if ctype != 'code':
        continue
    outputs = c.get('outputs', [])
    if not outputs:
        continue
    src_preview = ''.join(c['source'])[:80].replace('\n', ' ')
    print(f"\n=== CELL {i:02d} | exec={c.get('execution_count','?')} ===")
    print(f"Code: {src_preview}")
    print("--- OUTPUT ---")
    for o in outputs:
        ot = o.get('output_type', '')
        if ot == 'stream':
            text = ''.join(o.get('text', []))
            print(text)
        elif ot in ('display_data', 'execute_result'):
            keys = list(o.get('data', {}).keys())
            if 'text/plain' in o.get('data', {}):
                print('[result]', ''.join(o['data']['text/plain'])[:200])
            if 'image/png' in keys:
                print('[PLOT generated]')
        elif ot == 'error':
            print(f"[ERROR] {o.get('ename','')} : {o.get('evalue','')}")
            tb = o.get('traceback', [])
            for line in tb[-5:]:
                # strip ANSI
                import re
                line = re.sub(r'\x1b\[[0-9;]*m', '', line)
                print(line)
