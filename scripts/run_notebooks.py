"""Execute notebooks from the checkout and refresh their saved outputs."""
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        client = NotebookClient(notebook, timeout=120, kernel_name="python3",
                                record_timing=False, resources={"metadata": {"path": str(ROOT)}})
        client.execute()
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
        print(f"Executed {path.name}")


if __name__ == "__main__":
    main()
