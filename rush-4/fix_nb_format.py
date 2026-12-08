import json

path = r'c:\Projects\rush-4\notebooks\instagram_segmentation.ipynb'
nb = json.load(open(path, encoding='utf-8'))

# Fix kernelspec to use the standard Python 3 kernel
nb['metadata']['kernelspec'] = {
    "display_name": "Python 3",
    "language": "python",
    "name": "python3"
}
nb['metadata']['language_info'] = {
    "codemirror_mode": {"name": "ipython", "version": 3},
    "file_extension": ".py",
    "mimetype": "text/x-python",
    "name": "python",
    "nbconvert_exporter": "python",
    "pygments_lexer": "ipython3",
    "version": "3.13.1"
}

# Ensure every cell has required fields
for c in nb['cells']:
    if c['cell_type'] == 'code':
        if 'outputs' not in c:
            c['outputs'] = []
        if 'execution_count' not in c:
            c['execution_count'] = None
    if c['cell_type'] == 'markdown':
        if 'attachments' not in c:
            c['attachments'] = {}
    # Ensure id exists and is a valid string
    if 'id' not in c or not c['id']:
        import uuid
        c['id'] = str(uuid.uuid4())[:8]

# Save with proper indent=1 (nbformat standard) and ensure_ascii=False
with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print(f"Fixed. {len(nb['cells'])} cells, kernel=python3")
print("Validating JSON...")
nb2 = json.load(open(path, encoding='utf-8'))
print("JSON valid ✓")
print("nbformat:", nb2['nbformat'], "| cells:", len(nb2['cells']))
