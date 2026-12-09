#!/usr/bin/env python3
"""Mesa CEO v2 — motor en bucle (proceso de fondo, sin rutinas ni créditos). PAPEL SOLAMENTE.
Corre ronda.py cada 5 min (y una revisión rápida de precios a mitad de camino) durante 24 h exactas
desde el arranque; luego cierra todo (--final) y escribe informe_final.md. Reinicio seguro: reutiliza meta.json.
Detener: touch <dir>/STOP  o  kill <PID> (ver loop.pid)."""
import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from config import DIRS, LIMA  # noqa: E402


def ahora():
    return datetime.now(timezone.utc)


def hl(dt):
    return dt.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S")


def log(D, msg):
    line = f"[{hl(ahora())}] {msg}"
    print(line, flush=True)


def correr(D, perfil, extra, timeout):
    cmd = [sys.executable, os.path.join(BASE, "ronda.py"), "--perfil", perfil] + extra
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=BASE)
        out = (r.stdout or "") + (("\n[stderr]\n" + r.stderr) if r.stderr.strip() else "")
        if r.returncode != 0:
            out += f"\n[código de salida {r.returncode}]"
    except subprocess.TimeoutExpired:
        out = f"[TIMEOUT {timeout}s] la ronda se cortó"
    with open(os.path.join(D, "ultimo_informe.txt" if not extra else "ultimo_precios.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    return out


def latido(D, **kw):
    kw.update(pid=os.getpid(), actualizado=hl(ahora()))
    tmp = os.path.join(D, "loop_estado.json.tmp")
    with open(tmp, "w") as f:
        json.dump(kw, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(D, "loop_estado.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perfil", default="agresivo", choices=list(DIRS))
    ap.add_argument("--horas", type=float, default=24.0)
    ap.add_argument("--intervalo", type=int, default=300)
    ap.add_argument("--precios-cada", type=int, default=150)
    a = ap.parse_args()
    D = DIRS[a.perfil]
    os.makedirs(D, exist_ok=True)
    lockf = open(os.path.join(D, "loop.lock"), "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Ya hay un bucle corriendo para este perfil; no se lanza otro.")
        return
    meta_p = os.path.join(D, "meta.json")
    if os.path.exists(meta_p):
        meta = json.load(open(meta_p))
    else:
        i = ahora()
        meta = {"inicio": i.isoformat(), "fin": (i + timedelta(hours=a.horas)).isoformat(), "perfil": a.perfil}
        json.dump(meta, open(meta_p, "w"))
    inicio = datetime.fromisoformat(meta["inicio"])
    fin = datetime.fromisoformat(meta["fin"])
    open(os.path.join(D, "loop.pid"), "w").write(str(os.getpid()))
    log(D, f"BUCLE INICIADO perfil={a.perfil} PID={os.getpid()} inicio={hl(inicio)} fin={hl(fin)} (Lima) intervalo={a.intervalo}s")
    stop = os.path.join(D, "STOP")
    k = max(0, int((ahora() - inicio).total_seconds() // a.intervalo))
    if (ahora() - inicio).total_seconds() > 5:   # reinicio: no repetir un tick ya pasado
        k += 1
    mid_hecho = set()
    while True:
        if os.path.exists(stop):
            log(D, "STOP detectado: el bucle se detiene (las posiciones abiertas quedan abiertas en el estado).")
            latido(D, estado="detenido por STOP", fin=hl(fin))
            break
        t = ahora()
        if t >= fin:
            log(D, "FIN de las 24 h: cierre final")
            out = correr(D, a.perfil, ["--final"], 280)
            log(D, "informe final:\n" + out)
            latido(D, estado="terminado", fin=hl(fin))
            break
        tick = inicio + timedelta(seconds=k * a.intervalo)
        if t >= tick:
            log(D, f"ronda programada #{k}")
            out = correr(D, a.perfil, [], 285)
            ult = out.strip().splitlines()
            log(D, "resultado: " + (ult[-1] if ult else "(sin salida)") + f" | {len(out)} bytes (ver ultimo_informe.txt)")
            if "Traceback" in out or "TIMEOUT" in out:
                log(D, "ERROR en la ronda:\n" + out[-1500:])
            latido(D, estado="corriendo", ultima_ronda=hl(ahora()), proxima=hl(inicio + timedelta(seconds=(k + 1) * a.intervalo)), fin=hl(fin))
            k += 1
            while inicio + timedelta(seconds=k * a.intervalo) <= ahora():   # si la ronda tardó mucho, salta ticks perdidos
                k += 1
            continue
        mid = tick - timedelta(seconds=a.intervalo - a.precios_cada)
        if t >= mid and k not in mid_hecho and k > 0:
            mid_hecho.add(k)
            out = correr(D, a.perfil, ["--precios"], 120)
            if "CERRÓ" in out or "PARCIAL" in out:
                log(D, "revisión de precios con cambios:\n" + out)
            continue
        time.sleep(min(5.0, max(0.5, (min(tick, fin) - t).total_seconds())))


if __name__ == "__main__":
    main()
