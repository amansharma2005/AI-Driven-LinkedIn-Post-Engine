# © Aman Sharma
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
CREDIT = "# © Aman Sharma"  # for Python files
CREDIT_JS = "// © Aman Sharma"  # for .js and .cjs files

def prepend_to_file(file_path: pathlib.Path, credit_line: str):
    with file_path.open('r', encoding='utf-8') as f:
        lines = f.readlines()
    if not lines:
        # empty file, just write credit
        new_lines = [credit_line + "\n"]
    else:
        first = lines[0].rstrip("\n")
        # If already contains credit, skip
        if credit_line.strip() in first:
            return
        new_lines = [credit_line + "\n", *lines]
    with file_path.open('w', encoding='utf-8') as f:
        f.writelines(new_lines)

for dirpath, _, filenames in os.walk(ROOT):
    for fname in filenames:
        fpath = pathlib.Path(dirpath) / fname
        if fpath.suffix == ".py":
            prepend_to_file(fpath, CREDIT)
        elif fpath.suffix in {".js", ".cjs"}:
            prepend_to_file(fpath, CREDIT_JS)
print("Credit lines added where needed.")
