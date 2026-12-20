"""Lançador dos módulos interativos migrados.

Cada ferramenta roda em um subprocesso para manter o estado do menu Imperial
intacto (o módulo pode chamar input(), limpar a tela e sair sem derrubar a UI).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
TOOLS_DIR = Path(__file__).resolve().parent / "tools"
PAYLOAD_DIR = TOOLS_DIR / "file_detected_by_antivirus"
PAYLOAD_ZIP = PAYLOAD_DIR / "payload.zip"
PAYLOAD_PY = PAYLOAD_DIR / "VirusBuilderOptions.py"
PAYLOAD_PASSWORD = b"imperial"


def ensure_virus_builder_payload() -> str | None:
    """Extrai o template do Virus Builder na primeira execução."""
    if PAYLOAD_PY.exists():
        return None
    if not PAYLOAD_ZIP.exists():
        return "payload.zip não encontrado em imperial/tools/file_detected_by_antivirus"

    try:
        import pyzipper
    except Exception as exc:  # noqa: BLE001 - a mensagem vai para a UI
        return f"pyzipper não instalado ({exc})"

    try:
        with pyzipper.AESZipFile(PAYLOAD_ZIP) as archive:
            archive.setpassword(PAYLOAD_PASSWORD)
            archive.extractall(PAYLOAD_DIR)
        return None
    except Exception as exc:  # noqa: BLE001
        return f"falha ao extrair o template ({exc})"


def launch_tool(module: str) -> int:
    """Executa `imperial.tools.<module>` e devolve o código de saída."""
    if module == "virus_builder":
        problem = ensure_virus_builder_payload()
        if problem:
            print(f"[!] Virus Builder: {problem}")
            print("[!] Instale as dependências: pip install -r requirements-tools.txt")
            return 1

    command = [sys.executable, "-m", f"imperial.tools.{module}"]
    try:
        return subprocess.run(command, cwd=str(BASE_DIR)).returncode
    except KeyboardInterrupt:
        return 130
