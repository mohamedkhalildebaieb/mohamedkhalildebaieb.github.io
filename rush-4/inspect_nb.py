import json

nb = json.load(open(r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb', encoding='utf-8'))
cells = nb['cells']
print(f"Total cells: {len(cells)}")
print()
for i, c in enumerate(cells):
    ctype = c['cell_type']
    if ctype == 'markdown':
        src = ''.join(c['source'])[:120].replace('\n', ' ')
        print(f"[{i:02d}] MARKDOWN: {src}")
    elif ctype == 'code':
        src = ''.join(c['source'])[:120].replace('\n', ' ')
        # check outputs
        outputs = c.get('outputs', [])
        out_summary = ""
        for o in outputs:
            if o.get('output_type') == 'stream':
                out_summary += "[stdout] "
            elif o.get('output_type') == 'display_data':
                out_summary += "[plot] "
            elif o.get('output_type') == 'execute_result':
                out_summary += "[result] "
            elif o.get('output_type') == 'error':
                out_summary += f"[ERROR: {o.get('ename','')}] "
        exec_count = c.get('execution_count', '?')
        print(f"[{i:02d}] CODE (exec={exec_count}) {out_summary}: {src}")
