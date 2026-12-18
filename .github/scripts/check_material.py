"""Check tracked notebooks and reject execution archives."""
import json
import os
from pathlib import Path
import subprocess
import sys


def check_notebook(path):
    try:
        notebook = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return [f"{path} — unreadable file or invalid JSON."]
    if not isinstance(notebook, dict) or not isinstance(notebook.get("cells"), list):
        return [f"{path} — missing notebook cells."]
    errors = []
    for index, cell in enumerate(notebook["cells"], start=1):
        if not isinstance(cell, dict):
            errors.append(f"{path}, cell {index} — invalid cell structure.")
        elif cell.get("cell_type") == "code" and (
            cell.get("outputs") != [] or cell.get("execution_count") is not None
        ):
            errors.append(f"{path}, cell {index} — clear the outputs and execution count.")
    return errors


def main():
    errors = []
    count = 0
    files = subprocess.check_output(["git", "ls-files", "-z"])
    for name in files.split(b"\0"):
        if not name:
            continue
        path = Path(os.fsdecode(name))
        if path.suffix.lower() == ".dbc":
            errors.append(f"{path} — submit a clean .ipynb instead of a .dbc export.")
        elif path.suffix.lower() == ".ipynb":
            count += 1
            errors.extend(check_notebook(path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Checked {count} notebooks. No .dbc files or saved outputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
