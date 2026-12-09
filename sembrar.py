#!/usr/bin/env python3
"""Siembra ventaja_muestras.json desde velas ya descargadas (velas_cache.pkl). Uso: sembrar.py <dir_estado> [cache.pkl]"""
import sys, pickle, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indicadores, ventaja
from config import PERFILES
D = sys.argv[1]; C = pickle.load(open(sys.argv[2] if len(sys.argv) > 2 else '/workspace/mesa-ceo-auditoria/velas_cache.pkl', 'rb'))
P = PERFILES["agresivo"]; store = ventaja.cargar(D); nuevos = 0
for (ch, pool), v in C.items():
    g5 = v["g5"]
    if len(g5) < 200: continue
    grid = indicadores.rellenar(g5, 300, g5[-1][0])
    mm = ventaja.generar_muestras(grid, v["h1"], v["meta"], P)
    nuevos += sum(ventaja.agregar(store, f"{ch}:{pool}", n, m) for n, m in mm.items())
ventaja.guardar(D, store)
print("muestras nuevas", nuevos, "total", len(store["muestras"]))
for n in ventaja.BACKTEST_FIEL:
    st = ventaja.estadisticas(store, n)
    if st["n"]:
        ok, mot = ventaja.demostrada(st)
        print(f"{n:16s} n={st['n']:4d} pools={st['pools']:3d} p={st['p']:.0%} EV={st['ev_R']:+.2f}±{st['se']:.2f}R reglas={st['ev_reglas_R']:+.2f}R -> {'APRUEBA' if ok else mot[0][:80]}")
