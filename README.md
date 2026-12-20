# Imperial OSINT Tools 3.0

Multi-tools com a UI Imperial: **170 consultas OSINT passivas** + **57 ferramentas migradas** para o mesmo menu, mesmo banner cinza, mesma navegação por categorias, busca, paginação e relatórios.

O programa inicia direto no menu. Ferramentas interativas rodam em um subprocesso e devolvem o controle ao menu quando terminam.

## O que tem dentro

| Bloco | Conteúdo |
|---|---|
| OSINT passivo | 170 checagens de domínio/RDAP, DNS, IP, TLS, HTTP, e-mail, metadados, endpoints e utilitários |
| Rede e scanners | 6 ferramentas |
| OSINT e rastreamento | 10 ferramentas |
| Utilitários e ataques | 7 ferramentas |
| Builder | Virus Builder |
| Roblox | 4 ferramentas |
| Discord | 25 ferramentas |
| Módulos premium | 4 stubs informativos |

Total: **227 entradas** no catálogo.

## Instalação

### Linux

```bash
bash install-linux.sh
# com as dependências do Builder:
bash install-linux.sh --builder
```

### Windows

```bat
install-windows.bat
REM com as dependências do Builder:
install-windows.bat --builder
```

### Manual

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m imperial.main
```

O núcleo só precisa de `rich`. As dependências de cada ferramenta são importadas sob demanda; se faltar alguma, o módulo mostra o erro e volta ao menu.

## Uso

```bash
python -m imperial.main
```

Menu:

```
1 executar nº | 2 executar página | 3 próxima | 4 anterior |
5 categorias | 6 buscar | 7 todos | 8 relatórios |
9 definir URL Web | 0 sair
```

- `1` executa uma entrada pelo número (ex.: `171`).
- `2` executa todas as entradas da página atual.
- `5` filtra por categoria; `6` busca por nome/descrição; `7` limpa o filtro.
- `8` grava `reports/imperial-<data>.json/.txt/.csv`.
- `9` define a URL/domínio usada pelos módulos Web do catálogo passivo.

## Ferramentas migradas

### Rede e scanners

- Website Vulnerability Scanner
- Website Info Scanner
- Website URL Scanner
- IP Scanner
- IP Port Scanner
- IP Pinger

### OSINT e rastreamento

- Dox Create
- Dox Tracker
- Get Image EXIF
- Google Dorking
- Username Tracker
- Email Tracker
- Email Lookup
- Phone Number Lookup
- IP Lookup
- Instagram Account

### Utilitários e ataques

- Phishing Attack
- Password ZIP Crack
- Password Hash Decrypt
- Password Hash Encrypt
- Search in Database
- Dark Web Links
- IP Generator

### Builder

- Virus Builder (template extraído de `payload.zip` na primeira execução)

### Roblox

- Roblox Cookie Login
- Roblox Cookie Info
- Roblox ID Info
- Roblox User Info

### Discord

- Token Nuker, Token Info, Token Joiner, Token Leaver, Token Login
- Token to ID, Server Raid, Spammer, Delete Friends, Block Friends
- Mass DM, Delete DM, Status Changer, Language Changer, House Changer
- Theme Changer, Token Generator, Bot Server Nuker, Bot Invite to ID
- Server Info, Nitro Generator, Webhook Info, Webhook Delete
- Webhook Spammer, Webhook Generator

### Módulos premium

Os quatro módulos pagos do pacote original não acompanham esta distribuição. Eles aparecem no catálogo como stubs informativos e não abrem links externos.

## Estrutura

```
imperial-osint-tools-3.0/
├── 1-Output/                  # saídas geradas pelas ferramentas
├── 2-Input/
│   ├── Headers/UserAgent.txt
│   ├── TokenDisc/TokenDisc.txt
│   └── WorldList/common-passwords.txt
├── Img/Imperial_OSINT_icon.ico
├── Imperial.py                # atalho: python Imperial.py
├── imperial/
│   ├── main.py                # menu Imperial (rich)
│   ├── catalog.py             # 170 + 57 entradas
│   ├── engine.py              # motor OSINT passivo
│   ├── launcher.py            # subprocesso + extração do Builder
│   ├── config.py
│   └── tools/                 # 57 módulos migrados + util.py
├── requirements.txt
├── requirements-builder.txt
├── install-linux.sh
├── install-termux.sh
├── install-windows.bat
├── pyproject.toml
├── LICENSE
├── CREDITS.md
└── README.md
```

## Notas por ferramenta

- **Virus Builder**: o template `VirusBuilderOptions.py` fica dentro de `imperial/tools/file_detected_by_antivirus/payload.zip` (AES-256, senha `imperial`) e é extraído no primeiro uso. Para gerar `.exe`, instale `requirements-builder.txt` e rode no Windows com PyInstaller.
- **Password ZIP Crack**: RAR exige o binário `unrar` no PATH; ZIP é tratado pelo `pyzipper`.
- **Discord Token Login / Roblox Cookie Login**: usam Selenium e precisam de um navegador/driver instalado.
- **Get Image EXIF / Search in Database / Password ZIP Crack / Virus Builder**: abrem janelas Tk; em servidor sem display, use ambiente com X/Wayland. No Linux, instale o Tk do sistema (ex.: `sudo apt install python3-tk`).
- **Wordlists**: coloque arquivos `.txt` em `2-Input/WorldList/`. O arquivo `common-passwords.txt` é só um ponto de partida.
- **Tokens Discord**: coloque um token por linha em `2-Input/TokenDisc/TokenDisc.txt`.

## Créditos e licença

A UI, o catálogo passivo e o motor são do Imperial OSINT. As 57 ferramentas foram derivadas de um projeto upstream GPL-3.0 e re-tematizadas para a identidade Imperial. Veja `CREDITS.md` e `LICENSE`.

## Aviso legal

Uso restrito a sistemas próprios ou a alvos com autorização escrita. O projeto é distribuído no estado em que se encontra, sem garantias. O usuário é o único responsável pelo uso das ferramentas e pelo cumprimento das leis locais.
