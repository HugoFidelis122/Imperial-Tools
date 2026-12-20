# Imperial OSINT Tools — módulo migrado
# Distribuído sob GPL-3.0. Créditos upstream em CREDITS.md.

from imperial.tools.util import *
from imperial.tools.config import *

Title("Python Obfuscator (Premium)")

Slow(logo_banner)

try:
    print(f"\n{BEFORE + current_time_hour() + AFTER} {INFO} Módulo premium não incluso nesta distribuição Imperial OSINT.")
    print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Use os módulos gratuitos do catálogo ou o pacote oficial.")
    Continue()
    Reset()
except Exception as e:
    Error(e)
