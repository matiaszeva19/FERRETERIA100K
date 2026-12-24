#!/usr/bin/env python3
"""
Vigía automático de COLA_CAPCUT/APROBADOS para la PC local de Matías.

Cómo funciona:
1. Monitorea la carpeta local sincronizada por Google Drive for Desktop:
   ej. G:/Mi unidad/COLA_CAPCUT/APROBADOS
2. Cada vez que aparece una orden nueva (.json o .txt), la envía automáticamente
   al agente de CapCut local configurado en AGENT_CMD.
3. Cuando el agente termina sin error (exit code 0), mueve la orden a HECHOS/
   y guarda un log en HECHOS/<nombre>.log.

Uso rápido:
  python capcut_watcher.py --base "G:/Mi unidad/COLA_CAPCUT" --cmd "TU_COMANDO_AGENTE {file}"

Ejemplo sin comando (modo prueba / solo aviso):
  python capcut_watcher.py --base "G:/Mi unidad/COLA_CAPCUT" --interval 20
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


def log(msg: str) -> None:
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def process_order(order_path: Path, hechos_dir: Path, cmd_template: str | None) -> bool:
    log(f"Nueva orden detectada: {order_path.name}")
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_file = hechos_dir / f"{ts}_{order_path.name}"
    log_file = hechos_dir / f"{ts}_{order_path.stem}.log"

    if not cmd_template:
        log("Modo aviso: no se configuró --cmd. Orden listada pero sin disparar agente.")
        return False

    cmd = cmd_template.replace("{file}", str(order_path))
    log(f"Ejecutando agente CapCut local: {cmd}")
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"CMD: {cmd}\nEXIT: {res.returncode}\n\nSTDOUT:\n{res.stdout}\n\nSTDERR:\n{res.stderr}\n")
        if res.returncode == 0:
            shutil.move(str(order_path), str(dest_file))
            log(f"OK -> Orden movida a HECHOS/{dest_file.name}")
            return True
        log(f"ERROR (exit {res.returncode}) -> Revisá {log_file.name}. La orden queda en APROBADOS/.")
        return False
    except Exception as exc:
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"EXCEPTION: {exc}\n")
        log(f"EXCEPCIÓN: {exc}. La orden queda en APROBADOS/.")
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Vigía automático COLA_CAPCUT -> Agente CapCut local")
    parser.add_argument("--base", required=True, help="Ruta local a la carpeta COLA_CAPCUT (Google Drive Desktop)")
    parser.add_argument("--cmd", default=None, help='Comando del agente local usando {file}, ej: claude -p "Procesa {file}"')
    parser.add_argument("--interval", type=int, default=20, help="Segundos entre cada chequeo (default: 20)")
    args = parser.parse_args()

    base = Path(args.base)
    aprobados = base / "APROBADOS"
    hechos = base / "HECHOS"

    if not base.exists():
        log(f"ERROR: No existe la carpeta base: {base}")
        return 1

    aprobados.mkdir(parents=True, exist_ok=True)
    hechos.mkdir(parents=True, exist_ok=True)

    log(f"Vigía iniciado | Observando: {aprobados} | Intervalo: {args.interval}s")
    seen_failed: dict[str, float] = {}

    try:
        while True:
            orders = sorted(
                p for p in aprobados.iterdir()
                if p.is_file() and p.suffix.lower() in {".txt", ".json", ".md"}
            )
            for order in orders:
                mtime = order.stat().st_mtime
                if seen_failed.get(order.name) == mtime:
                    continue
                ok = process_order(order, hechos, args.cmd)
                if not ok:
                    seen_failed[order.name] = mtime
            time.sleep(args.interval)
    except KeyboardInterrupt:
        log("Vigía detenido por el usuario.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
