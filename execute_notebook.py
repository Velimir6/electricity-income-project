"""Recompute the notebook in a new kernel using the active Python environment."""

import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import nbformat
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent


def main():
    path = ROOT / "electricity_income.ipynb"
    nb = nbformat.read(path, as_version=4)
    runtime = ROOT / ".runtime"
    runtime.mkdir(exist_ok=True)
    for name in ("IPYTHONDIR", "JUPYTER_RUNTIME_DIR", "MPLCONFIGDIR"):
        os.environ[name] = str(runtime / name.lower())

    with TemporaryDirectory(dir=runtime) as temp:
        kernel_root = Path(temp)
        spec = kernel_root / "python3"
        spec.mkdir()
        (spec / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Python 3", "language": "python",
        }), encoding="utf-8")
        manager = KernelManager(
            kernel_name="python3", connection_file=str(kernel_root / "connection.json"),
            kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernel_root)]),
        )
        client = NotebookClient(nb, km=manager, timeout=180, startup_timeout=45,
                                resources={"metadata": {"path": str(ROOT)}})
        try:
            client.execute()
        finally:
            if manager.has_kernel:
                manager.shutdown_kernel(now=True)
    nbformat.validate(nb)
    code = [cell for cell in nb.cells if cell.cell_type == "code"]
    assert all(cell.execution_count is not None for cell in code)
    assert not any(out.output_type == "error" for cell in code for out in cell.outputs)
    nbformat.write(nb, path)
    print(f"Executed {len(code)} code cells in a fresh kernel without errors.")


if __name__ == "__main__":
    main()
