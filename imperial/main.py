from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

from .catalog import CHECKS
from .engine import normalize_target, run_check
from .launcher import BASE_DIR, launch_tool

ROOT = Path(BASE_DIR)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel

    console = Console()
    RICH = True
except Exception:
    RICH = False
    console = None


class App:
    def __init__(self):
        self.target = None
        self.results = []
        self.filtered = CHECKS[:]
        self.page = 0
        self.size = 10

    def print(self, *a, **k):
        if RICH:
            console.print(*a, **k)
        else:
            print(*a)

    def ask(self, prompt):
        try:
            return input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            return None

    def banner(self):
        art = """[bold #e8e8e8] ██▓ ███▄ ▄███▓  ██▓███  ▓█████  ██▀███   ██▓  ▄▄▄       ██▓[/]
[bold #d5d5d5]▓██▒ ▓██▒▀█▀ ██▒▓██░  ██▒▓█   ▀ ▓██ ▒ ██▒▓██▒ ▒████▄    ▓██▒[/]
[bold #c3c3c3]▒██▒ ▓██    ▓██░▓██░ ██▓▒▒███   ▓██ ░▄█ ▒▒██▒ ▒██  ▀█▄  ▒██░[/]
[bold #b0b0b0]░██░ ▒██    ▒██ ▒██▄█▓▒ ▒▒▓█  ▄ ▒██▀▀█▄  ░██░ ░██▄▄▄▄██ ▒██░[/]
[bold #9e9e9e]░██░ ▒██▒   ░██▒▒██▒ ░  ░░▒████▒░██▓ ▒██▒░██░  ▓█   ▓██▒░██████▒[/]
[bold #8c8c8c]░▓   ░ ▒░   ░  ░▒▓▒░ ░  ░░░ ▒░ ░░ ▒▓ ░▒▓░░▓    ▒▒   ▓▒█░░ ▒░▓  ░[/]
[bold #797979] ▒ ░ ░  ░      ░░▒ ░      ░ ░  ░  ░▒ ░ ▒░ ▒ ░   ▒   ▒▒ ░░ ░ ▒  ░[/]
[bold #676767] ▒ ░ ░      ░   ░░          ░     ░░   ░  ▒ ░   ░   ▒     ░ ░[/]
[bold #555555] ░          ░               ░  ░   ░      ░         ░  ░    ░  ░[/]

[bold #e8e8e8]  ▒█████    ██████  ██▓ ███▄    █  ▄▄▄█████▓[/]
[bold #d5d5d5]▒██▒  ██▒ ▒██    ▒ ▓██▒  ██ ▀█   █ ▓  ██▒ ▓▒[/]
[bold #c3c3c3]▒██░  ██▒ ░ ▓██▄   ▒██▒ ▓██  ▀█ ██▒▒ ▓██░ ▒░[/]
[bold #b0b0b0]▒██   ██░   ▒   ██▒░██░ ▓██▒  ▐▌██▒░ ▓██▓ ░[/]
[bold #9e9e9e]░ ████▓▒░ ▒██████▒▒░██░ ▒██░   ▓██░  ▒██▒ ░[/]
[bold #8c8c8c]░ ▒░▒░▒░  ▒ ▒▓▒ ▒ ░░▓   ░ ▒░   ▒ ▒   ▒ ░░[/]
[bold #797979]  ░ ▒ ▒░  ░ ░▒  ░ ░ ▒ ░ ░ ░░   ░ ▒░    ░[/]
[bold #676767]░ ░ ░ ▒   ░  ░  ░   ▒ ░    ░   ░ ░   ░[/]
[bold #555555]    ░ ░         ░   ░            ░[/]

[bold #c0c0c0]I M P E R I A L   O S I N T   3 . 0[/]"""
        if RICH:
            self.print(Panel(art, border_style="#777777", subtitle="MULTI-TOOLS • OSINT • UTILITIES"))
        else:
            self.print(__import__("re").sub(r"\[/?[^\]]*\]", "", art))

    def show(self):
        start = self.page * self.size
        subset = self.filtered[start:start + self.size]
        if RICH:
            table = Table("Nº", "Ferramenta", "Categoria", "Descrição", border_style="#777777")
            for item in subset:
                table.add_row(item["id"], item["name"], item["category"], item["description"])
            self.print(table)
        else:
            for item in subset:
                self.print(f'{item["id"]}. {item["name"]} [{item["category"]}]')
        pages = max(1, (len(self.filtered) + self.size - 1) // self.size)
        self.print(f"Página {self.page + 1}/{pages} | {len(self.filtered)} itens")

    def run(self, item):
        self.print(f'\n[{item["id"]}/{len(CHECKS)}] {item["name"]}')
        row = {
            "id": item["id"],
            "tool": item["name"],
            "category": item["category"],
            "target": self.target if item.get("requires_target") else None,
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
        try:
            if item.get("kind") == "tool":
                code = launch_tool(item["target"])
                row["status"] = "ok" if code == 0 else "error"
                row["result"] = {"exit_code": code}
                if code != 0:
                    row["error"] = f"módulo finalizado com código {code}"
            else:
                target = self.target
                if item.get("requires_target") and not target:
                    value = self.ask("URL/domínio (módulo Web): ")
                    if not value:
                        raise ValueError("alvo não informado")
                    target = normalize_target(value)
                    self.target = target
                    row["target"] = target
                result = run_check(item, target)
                row["status"] = "ok"
                row["result"] = result
                self.print(json.dumps(result, ensure_ascii=False, indent=2)[:3500])
        except Exception as exc:
            row["status"] = "error"
            row["error"] = f"{type(exc).__name__}: {exc}"
            self.print(f"Erro: {row['error']}")
        self.results.append(row)

    def reports(self):
        if not self.results:
            self.print("Nenhum resultado ainda.")
            return
        reports_dir = ROOT / "reports"
        reports_dir.mkdir(exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        base = reports_dir / f"imperial-{stamp}"
        base.with_suffix(".json").write_text(
            json.dumps(self.results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        with base.with_suffix(".txt").open("w", encoding="utf-8") as handle:
            for result in self.results:
                handle.write(f'{result["tool"]} | {result["status"]}\n')
                handle.write(
                    json.dumps(result.get("result", result.get("error")), ensure_ascii=False) + "\n\n"
                )
        with base.with_suffix(".csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["id", "tool", "category", "target", "timestamp", "status", "result", "error"],
            )
            writer.writeheader()
            for result in self.results:
                writer.writerow(
                    {
                        "id": result.get("id", ""),
                        "tool": result.get("tool", ""),
                        "category": result.get("category", ""),
                        "target": result.get("target") or "",
                        "timestamp": result.get("timestamp", ""),
                        "status": result.get("status", ""),
                        "result": json.dumps(result["result"], ensure_ascii=False) if "result" in result else "",
                        "error": result.get("error", ""),
                    }
                )
        self.print(f"Relatórios gravados em {base} (.json/.txt/.csv)")

    def menu(self):
        while True:
            self.banner()
            self.print(
                f"Alvo: {self.target} | Ferramentas: {len(CHECKS)} | Resultados: {len(self.results)}"
            )
            self.show()
            self.print(
                "1 executar nº | 2 executar página | 3 próxima | 4 anterior | "
                "5 categorias | 6 buscar | 7 todos | 8 relatórios | 9 definir URL Web | 0 sair"
            )
            choice = self.ask("> ")
            if choice in (None, "0"):
                break
            if choice == "1":
                number = self.ask("Número: ") or ""
                item = next((entry for entry in CHECKS if entry["id"] == number.zfill(3)), None)
                if item:
                    self.run(item)
                else:
                    self.print("Número não encontrado.")
            elif choice == "2":
                for item in self.filtered[self.page * self.size:(self.page + 1) * self.size]:
                    self.run(item)
            elif choice == "3":
                self.page = min(self.page + 1, max(0, (len(self.filtered) - 1) // self.size))
            elif choice == "4":
                self.page = max(0, self.page - 1)
            elif choice == "5":
                categories = list(dict.fromkeys(entry["category"] for entry in CHECKS))
                for index, category in enumerate(categories, 1):
                    self.print(f"{index}. {category}")
                number = self.ask("Categoria: ") or ""
                if number.isdigit() and 1 <= int(number) <= len(categories):
                    self.filtered = [entry for entry in CHECKS if entry["category"] == categories[int(number) - 1]]
                    self.page = 0
            elif choice == "6":
                query = (self.ask("Buscar: ") or "").lower()
                self.filtered = [
                    entry
                    for entry in CHECKS
                    if query in (entry["name"] + " " + entry["description"] + " " + entry["category"]).lower()
                ]
                self.page = 0
            elif choice == "7":
                self.filtered = CHECKS[:]
                self.page = 0
            elif choice == "8":
                self.reports()
            elif choice == "9":
                value = self.ask("URL/domínio para módulo Web: ")
                if value:
                    self.target = normalize_target(value)


def main():
    parser = argparse.ArgumentParser(description="Imperial OSINT Tools 3.0 — OSINT passivo + multi-tools")
    parser.add_argument("--version", action="version", version="Imperial OSINT 3.0")
    parser.parse_args()
    App().menu()


if __name__ == "__main__":
    main()
