import glob
import os

# Set the root directory for the MLCP project
root_dir = os.path.dirname(os.path.abspath(__file__))

# Find all .py files recursively
code_files = []
for dirpath, _, filenames in os.walk(root_dir):
    for filename in filenames:
        if filename.endswith('.py'):
            code_files.append(os.path.join(dirpath, filename))

# Sort for deterministic order
code_files.sort()

# Output file
output_path = os.path.join(root_dir, 'ALL_CODE_FILES.txt')

with open(output_path, 'w', encoding='utf-8') as out:
    for file_path in code_files:
        rel_path = os.path.relpath(file_path, root_dir)
        out.write(f"\n# ==== {rel_path} ====" + "\n")
        with open(file_path, 'r', encoding='utf-8') as f:
            out.write(f.read())

print(f"Wrote {len(code_files)} files to {output_path}")
