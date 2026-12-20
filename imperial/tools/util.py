# Imperial OSINT Tools — camada de UI compartilhada dos módulos migrados
# Distribuído sob GPL-3.0. Créditos upstream em CREDITS.md.

import ctypes
import datetime
import os
import random
import subprocess
import sys
import time

import colorama
import requests

from imperial.tools.config import *

if sys.platform.startswith("win"):
    try:
        colorama.just_fix_windows_console()
    except Exception:
        colorama.init()

# ---------------------------------------------------------------------------
# Tema Imperial: prata/cinza, sem vermelho de terceiros.
# ---------------------------------------------------------------------------
SILVER = "\033[38;2;232;232;232m"
SILVER_DIM = "\033[38;2;176;176;176m"
WHITE = "\033[38;2;255;255;255m"
GREEN = colorama.Fore.GREEN
BLUE = colorama.Fore.BLUE
YELLOW = colorama.Fore.YELLOW
RESET = colorama.Style.RESET_ALL

color = colorama.Fore
red = SILVER
white = WHITE
green = GREEN
blue = BLUE
yellow = YELLOW
reset = RESET

color_webhook = 0xE8E8E8
username_webhook = name_tool
avatar_webhook = "https://cdn.discordapp.com/embed/avatars/0.png"

BEFORE = f"{red}[{white}"
AFTER = f"{red}]"
BEFORE_GREEN = f"{green}[{white}"
AFTER_GREEN = f"{green}]"

INPUT = f"{BEFORE}>{AFTER} |"
INFO = f"{BEFORE}!{AFTER} |"
ERROR = f"{BEFORE}x{AFTER} |"
ADD = f"{BEFORE}+{AFTER} |"
WAIT = f"{BEFORE}~{AFTER} |"
NOTE = f"{BEFORE}NOTE{AFTER} |"

GEN_VALID = f"{BEFORE_GREEN}+{AFTER_GREEN} |"
GEN_INVALID = f"{BEFORE}x{AFTER} |"

INFO_ADD = f"{white}[{red}+{white}]{red}"

try:
    username_pc = os.getlogin()
except Exception:
    username_pc = "usuario"

if sys.platform.startswith("win"):
    os_name = "Windows"
elif sys.platform.startswith("linux"):
    os_name = "Linux"
else:
    os_name = "Unknown"

tool_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def current_time_day_hour():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def current_time_hour():
    return datetime.datetime.now().strftime("%H:%M:%S")


def Censored(text):
    blocked = [website] if website and website not in ("None", "") else []
    for item in blocked:
        if item in text:
            print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Não foi possível consultar \"{white}{text}{red}\".")
            Continue()
            Reset(1)
            return


def Title(title):
    if os_name == "Windows":
        try:
            ctypes.windll.kernel32.SetConsoleTitleW(f"{name_tool} {version_tool} - {title}")
        except Exception:
            pass
    elif os_name == "Linux":
        if not sys.stdout.isatty():
            return
        try:
            sys.stdout.write(f"\x1b]2;{name_tool} {version_tool} - {title}\x07")
            sys.stdout.flush()
        except Exception:
            pass


def Clear():
    if os_name == "Windows":
        os.system("cls")
    else:
        os.system("clear")


def Reset(code=0):
    # O módulo roda como subprocesso do menu Imperial; sair devolve o controle.
    # os._exit evita que um "except:" genérico do módulo engula a saída.
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass
    os._exit(code)


def StartProgram(program):
    module = os.path.splitext(os.path.basename(program))[0].lower().replace("-", "_")
    subprocess.run([sys.executable, "-m", f"imperial.tools.{module}"], cwd=tool_path)


def Slow(text):
    for line in text.split("\n"):
        print(line)
        time.sleep(0.03)


def Continue():
    try:
        input(f"{BEFORE + current_time_hour() + AFTER} {INFO} Pressione Enter para continuar -> " + reset)
    except (EOFError, KeyboardInterrupt):
        pass


def Error(e):
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Erro: {white}{e}", reset)
    Continue()
    Reset(1)


def ErrorChoiceStart():
    print(f"\n{BEFORE + current_time_hour() + AFTER} {ERROR} Opção inválida!", reset)
    time.sleep(1)


def ErrorChoice():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Opção inválida!", reset)
    time.sleep(3)
    Reset(1)


def ErrorId():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} ID inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorUrl():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} URL inválida!", reset)
    time.sleep(3)
    Reset(1)


def ErrorResponse():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Resposta inválida!", reset)
    time.sleep(3)
    Reset(1)


def ErrorEdge():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Edge não instalado ou driver desatualizado!", reset)
    time.sleep(3)
    Reset(1)


def ErrorToken():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Token inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorNumber():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Número inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorWebhook():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Webhook inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorCookie():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Cookie inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorUsername():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Nome de usuário inválido!", reset)
    time.sleep(3)
    Reset(1)


def ErrorPlateform():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Plataforma não suportada!", reset)
    time.sleep(3)
    Reset(1)


def ErrorModule(e):
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Erro no módulo: {white}{e}", reset)
    Continue()
    Reset(1)


def OnlyWindows():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Esta função está disponível apenas no Windows 10/11!", reset)
    Continue()
    Reset(1)


def OnlyLinux():
    print(f"{BEFORE + current_time_hour() + AFTER} {ERROR} Esta função está disponível apenas no Linux!", reset)
    Continue()
    Reset(1)


# ---------------------------------------------------------------------------
# Banner Imperial — mesma arte da UI principal, em gradiente de cinza.
# ---------------------------------------------------------------------------
IMPERIAL_BANNER = r"""
 ██▓ ███▄ ▄███▓  ██▓███  ▓█████  ██▀███   ██▓  ▄▄▄       ██▓
▓██▒ ▓██▒▀█▀ ██▒▓██░  ██▒▓█   ▀ ▓██ ▒ ██▒▓██▒ ▒████▄    ▓██▒
▒██▒ ▓██    ▓██░▓██░ ██▓▒▒███   ▓██ ░▄█ ▒▒██▒ ▒██  ▀█▄  ▒██░
░██░ ▒██    ▒██ ▒██▄█▓▒ ▒▒▓█  ▄ ▒██▀▀█▄  ░██░ ░██▄▄▄▄██ ▒██░
░██░ ▒██▒   ░██▒▒██▒ ░  ░░▒████▒░██▓ ▒██▒░██░  ▓█   ▓██▒░██████▒
░▓   ░ ▒░   ░  ░▒▓▒░ ░  ░░░ ▒░ ░░ ▒▓ ░▒▓░░▓    ▒▒   ▓▒█░░ ▒░▓  ░
 ▒ ░ ░  ░      ░░▒ ░      ░ ░  ░  ░▒ ░ ▒░ ▒ ░   ▒   ▒▒ ░░ ░ ▒  ░
 ▒ ░ ░      ░   ░░          ░     ░░   ░  ▒ ░   ░   ▒     ░ ░
 ░          ░               ░  ░   ░      ░         ░  ░    ░  ░

  ▒█████    ██████  ██▓ ███▄    █  ▄▄▄█████▓
▒██▒  ██▒ ▒██    ▒ ▓██▒  ██ ▀█   █ ▓  ██▒ ▓▒
▒██░  ██▒ ░ ▓██▄   ▒██▒ ▓██  ▀█ ██▒▒ ▓██░ ▒░
▒██   ██░   ▒   ██▒░██░ ▓██▒  ▐▌██▒░ ▓██▓ ░
░ ████▓▒░ ▒██████▒▒░██░ ▒██░   ▓██░  ▒██▒ ░
░ ▒░▒░▒░  ▒ ▒▓▒ ▒ ░░▓   ░ ▒░   ▒ ▒   ▒ ░░
  ░ ▒ ▒░  ░ ░▒  ░ ░ ▒ ░ ░ ░░   ░ ▒░    ░
░ ░ ░ ▒   ░  ░  ░   ▒ ░    ░   ░ ░   ░
    ░ ░         ░   ░            ░

I M P E R I A L   O S I N T   3 . 0
"""

_GRAY_STEPS = 19


def _gradient(text):
    lines = text.split("\n")
    out = []
    for index, line in enumerate(lines):
        step = min(index, _GRAY_STEPS - 1)
        shade = 232 - int(step * (232 - 90) / (_GRAY_STEPS - 1))
        out.append(f"\033[38;2;{shade};{shade};{shade}m{line}\033[0m")
    return "\n".join(out)


def MainColor(text):
    return _gradient(text)


def MainColor2(text):
    return _gradient(text)


_IMPERIAL = MainColor2(IMPERIAL_BANNER)

tor_banner = _IMPERIAL
discord_banner = _IMPERIAL
dox_banner = _IMPERIAL
osint_banner = _IMPERIAL
wifi_banner = _IMPERIAL
phishing_banner = _IMPERIAL
decrypted_banner = _IMPERIAL
encrypted_banner = _IMPERIAL
scan_banner = _IMPERIAL
sql_banner = _IMPERIAL
map_banner = _IMPERIAL
virus_banner = _IMPERIAL
logo_banner = _IMPERIAL


def ChoiceUserAgent():
    file_user_agent = os.path.join(tool_path, "2-Input", "Headers", "UserAgent.txt")
    try:
        with open(file_user_agent, "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]
        if lines:
            return random.choice(lines)
    except Exception:
        pass
    return (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/109.0.5414.120 Safari/537.36"
    )


def CheckWebhook(webhook):
    try:
        response = requests.get(webhook)
        return response.status_code == 200
    except Exception:
        return None


def ChoiceMultiChannelDiscord():
    try:
        num_channels = int(input(f"{BEFORE + current_time_hour() + AFTER} {INPUT} Quantos canais de spam -> {reset}"))
    except Exception:
        ErrorNumber()

    selected_channels = []
    number = 0
    for _ in range(num_channels):
        try:
            number += 1
            selected_channel_number = input(
                f"{BEFORE + current_time_hour() + AFTER} {INPUT} ID do canal {number}/{num_channels} -> {reset}"
            )
            selected_channels.append(selected_channel_number)
        except Exception:
            ErrorId()

    return selected_channels


def ChoiceMultiTokenDisord():
    def CheckToken(token_number, token):
        response = requests.get(
            "https://discord.com/api/v8/users/@me",
            headers={"Authorization": token, "Content-Type": "application/json"},
        )
        if response.status_code == 200:
            user = requests.get("https://discord.com/api/v8/users/@me", headers={"Authorization": token}).json()
            username_discord = user["username"]
            token_sensur = token[:-25] + "." * 3
            print(f" {BEFORE}{token_number}{AFTER} -> {red}Status: {white}Válido{red} | Usuário: {white}{username_discord}{red} | Token: {white}{token_sensur}")
        else:
            print(f" {BEFORE}{token_number}{AFTER} -> {red}Status: {white}Inválido{red} | {red}Token: {white}{token}")

    file_token_discord_relative = "/2-Input/TokenDisc/TokenDisc.txt"
    file_token_discord = os.path.join(tool_path, "2-Input", "TokenDisc", "TokenDisc.txt")
    tokens = {}
    token_discord_number = 0

    try:
        with open(file_token_discord, "r", encoding="utf-8") as file_token:
            for line in file_token:
                if not line.strip():
                    continue
                token_discord_number += 1
    except Exception:
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Nenhum token Discord no arquivo: {white}{file_token_discord_relative}{red} Adicione tokens ao arquivo.")
        Continue()
        Reset(1)

    if token_discord_number == 0:
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Nenhum token Discord no arquivo: {white}{file_token_discord_relative}{red} Adicione tokens ao arquivo.")
        Continue()
        Reset(1)
    else:
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} {white}{token_discord_number}{red} tokens Discord encontrados ({white}{file_token_discord_relative}{red})")

    try:
        num_tokens = int(input(f"{BEFORE + current_time_hour() + AFTER} {INPUT} Quantos tokens (máx {token_discord_number}) -> {reset}"))
        if num_tokens > token_discord_number:
            ErrorNumber()
    except Exception:
        ErrorNumber()

    token_discord_number = 0
    with open(file_token_discord, "r", encoding="utf-8") as file_token:
        print()
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Tokens Discord ({white}{file_token_discord}{red}):\n")
        for line in file_token:
            if not line.strip():
                continue
            token_discord_number += 1
            modified_token = line.strip()
            tokens[token_discord_number] = modified_token
            CheckToken(token_discord_number, modified_token)

    number = 0
    selected_tokens = []
    print()
    for _ in range(num_tokens):
        try:
            number += 1
            selected_token_number = int(input(f"{BEFORE + current_time_hour() + AFTER} {INPUT} Número do token {number}/{num_tokens} -> {reset}"))
        except Exception:
            ErrorNumber()
            continue

        selected_token = tokens.get(selected_token_number)
        if selected_token:
            selected_tokens.append(selected_token)
        else:
            ErrorNumber()
    return selected_tokens


ChoiceMultiTokenDiscord = ChoiceMultiTokenDisord


def Choice1TokenDiscord():
    def CheckToken(token_number, token):
        response = requests.get(
            "https://discord.com/api/v8/users/@me",
            headers={"Authorization": token, "Content-Type": "application/json"},
        )
        if response.status_code == 200:
            user = requests.get("https://discord.com/api/v8/users/@me", headers={"Authorization": token}).json()
            username_discord = user["username"]
            token_sensur = token[:-25] + "." * 3
            print(f" {BEFORE}{token_number}{AFTER} -> {red}Status: {white}Válido{red} | Usuário: {white}{username_discord}{red} | Token: {white}{token_sensur}")
        else:
            print(f" {BEFORE}{token_number}{AFTER} -> {red}Status: {white}Inválido{red} | {red}Token: {white}{token}")

    file_token_discord_relative = "/2-Input/TokenDisc/TokenDisc.txt"
    file_token_discord = os.path.join(tool_path, "2-Input", "TokenDisc", "TokenDisc.txt")

    tokens = {}
    token_discord_number = 0

    try:
        with open(file_token_discord, "r", encoding="utf-8") as file_token:
            print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Tokens Discord ({white}{file_token_discord_relative}{red}):\n")
            for line in file_token:
                if not line.strip():
                    continue
                token_discord_number += 1
                modified_token = line.strip()
                tokens[token_discord_number] = modified_token
                CheckToken(token_discord_number, modified_token)
    except Exception:
        pass

    if not tokens:
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Nenhum token Discord no arquivo: {white}{file_token_discord_relative}{red} Adicione tokens ao arquivo.")
        Continue()
        Reset(1)
        return None

    try:
        selected_token_number = int(input(f"\n{BEFORE + current_time_hour() + AFTER} {INPUT} Número do token -> {reset}"))
    except Exception:
        ErrorChoice()

    selected_token = tokens.get(selected_token_number)
    if selected_token:
        r = requests.get(
            "https://discord.com/api/v8/users/@me",
            headers={"Authorization": selected_token, "Content-Type": "application/json"},
        )
        if r.status_code != 200:
            ErrorToken()
    else:
        ErrorChoice()
    return selected_token
