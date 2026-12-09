#!/usr/bin/env python3
"""Calibración del Escéptico: backtest de cada setup sobre velas REALES (5m x1000 + 1h x500) de muchos pools DEX
descubiertos por GeckoTerminal (trending páginas 1-2 y nuevos pools, en las 8 cadenas). Solo lectura de APIs públicas.
Uso: python3 calibrar.py --perfil agresivo --pools 70 [--ritmo 4.5]"""
import argparse, os, sys, time
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE)
import datos, indicadores, ventaja
from config import CHAINS, CHAIN_ORDER, DIRS, PERFILES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perfil", default="agresivo"); ap.add_argument("--pools", type=int, default=70)
    ap.add_argument("--ritmo", type=float, default=4.5); ap.add_argument("--min-liq", type=float, default=10000)
    a = ap.parse_args()
    datos.INTERVALOS["gt"] = a.ritmo
    P, D = PERFILES[a.perfil], DIRS[a.perfil]
    store = ventaja.cargar(D)
    t0 = time.time()
    cands, vistos = [], set()
    for ch in CHAIN_ORDER:
        if ch == "cg":
            continue
        for kind, pages in (("trending_pools", (1, 2)), ("new_pools", (1,))):
            for c in datos.gt_pools(CHAINS[ch][0], kind, pages=pages):
                k = (c["chain"], c.get("pool"))
                if k in vistos or not c.get("pool") or (c.get("liquidity") or 0) < a.min_liq:
                    continue
                vistos.add(k); cands.append(c)
    # reparto por cadena para no sesgar a una sola
    por, sel = {}, []
    for c in cands:
        por.setdefault(c["chain"], []).append(c)
    while len(sel) < a.pools and any(por.values()):
        for ch in list(por):
            if por[ch] and len(sel) < a.pools:
                sel.append(por[ch].pop(0))
    print(f"descubiertos {len(cands)} pools con liquidez>=${a.min_liq:,.0f}; se usan {len(sel)} ({time.time()-t0:.0f}s)", flush=True)
    ahora = time.time()
    usados = 0
    for i, c in enumerate(sel, 1):
        net = CHAINS[c["chain"]][0]
        g5 = datos.gt_ohlcv(net, c["pool"], "minute", 5, 1000)
        h1 = datos.gt_ohlcv(net, c["pool"], "hour", 1, 500)
        ult5 = int(ahora // 300) * 300 - 300
        g5 = [k for k in g5 if k[0] <= ult5]
        if len(g5) < 200:
            print(f"[{i}/{len(sel)}] {c['token']} ({c['chain']}): {len(g5)} velas, omitido", flush=True)
            continue
        grid = indicadores.rellenar(g5, 300, ult5)
        h1 = [k for k in h1 if k[0] + 3600 <= ahora]
        meta = {"chain": c["chain"], "liquidity": c.get("liquidity")}
        mm = ventaja.generar_muestras(grid, h1, meta, P)
        nuevos = sum(ventaja.agregar(store, f"{c['chain']}:{c['pool']}", n, v) for n, v in mm.items())
        usados += 1
        ventaja.guardar(D, store)
        print(f"[{i}/{len(sel)}] {c['token']} ({c['chain']}) liq ${c.get('liquidity') or 0:,.0f}: {len(grid)} velas de rejilla, "
              f"{sum(len(v) for v in mm.values())} señales ({nuevos} nuevas)", flush=True)
    print("\n== RESULTADO POR ESTRATEGIA (R = pérdida neta al stop) ==")
    print(f"{'estrategia':16s} {'señales':>7s} {'pools':>5s} {'p(obj)':>7s} {'p(stop)':>7s} {'EV barrera':>10s} {'±EE':>6s} {'EV reglas':>10s}  gate")
    for n in ventaja.BACKTEST_FIEL:
        st = ventaja.estadisticas(store, n)
        if not st["n"]:
            print(f"{n:16s} {0:7d}"); continue
        ok, mot = ventaja.demostrada(st)
        print(f"{n:16s} {st['n']:7d} {st['pools']:5d} {st['p']:7.0%} {st['q']:7.0%} {st['ev_R']:+10.2f} {st['se']:6.2f} {st['ev_reglas_R']:+10.2f}  "
              f"{'APRUEBA' if ok else 'rechaza: ' + mot[0][:70]}")
    print(f"pools usados {usados}; duración {time.time()-t0:.0f}s")

main()
