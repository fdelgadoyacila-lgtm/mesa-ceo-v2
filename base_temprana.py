#!/usr/bin/env python3
"""Tasa base de 'deteccion_temprana' con velas REALES de 1 min de GeckoTerminal en pools nuevos recientes (70 min-48 h de vida,
5 cadenas). Señal: 1ª vela verde con volumen >= $100 dentro de los primeros 30 min del pool (proxy de compra >= $100: la API de trades
solo conserva ~300 trades, no alcanza para el inicio de pools viejos), sin perseguir (ext<=60%, 5m<=30%). Entrada en la apertura
de la vela siguiente; salidas del Tesorero; costos con liquidez ACTUAL del pool (limitación). Guarda en ventaja_muestras.json.
Uso: python3 base_temprana.py --pools 70 --ritmo 4"""
import argparse, math, os, sys, time
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE)
import costos, datos, indicadores, temprana, ventaja
from config import CHAINS, DIRS, PERFILES
ap = argparse.ArgumentParser(); ap.add_argument("--pools", type=int, default=70); ap.add_argument("--ritmo", type=float, default=4.0)
a = ap.parse_args(); datos.INTERVALOS["gt"] = a.ritmo
P = PERFILES["agresivo"]; D = DIRS["agresivo"]; store = ventaja.cargar(D); now = time.time(); t0 = now
por = {}
for ch in temprana.CADENAS:
    for pg in (1, 2, 3):
        for c in datos.gt_pools(CHAINS[ch][0], "new_pools", pages=(pg,)):
            cr = datos.parse_iso(c.get("created_at"))
            if cr and 70 * 60 <= now - cr.timestamp() <= 24 * 3600 and (c.get("liquidity") or 0) >= temprana.MIN_LIQ:
                por.setdefault(ch, []).append(c)
sel = []
while len(sel) < a.pools and any(por.values()):
    for ch in list(por):
        if por[ch] and len(sel) < a.pools:
            sel.append(por[ch].pop(0))
print(f"pools nuevos elegibles: {len(sel)} ({time.time()-t0:.0f}s)", flush=True)
res_l, salt = [], {}
for k, c in enumerate(sel, 1):
    cr = datos.parse_iso(c["created_at"]).timestamp()
    m1, before = [], None
    for _ in range(3):   # pagina hacia atrás hasta cubrir el inicio del pool
        x = datos.gt_ohlcv(CHAINS[c["chain"]][0], c["pool"], "minute", 1, 1000, before)
        if not x:
            break
        m1 = x + m1; before = x[0][0]
        if m1[0][0] <= cr + 600 or len(x) < 900:
            break
    if len(x) < 900 and m1 and m1[0][0] <= cr + 3600:
        cr = m1[0][0]   # historia completa: el 'inicio de vida' es el primer trade (el pool puede crearse un poco antes)
    if len(m1) < 40 or m1[0][0] > cr + 600:
        salt["historia no cubre el inicio del pool"] = salt.get("historia no cubre el inicio del pool", 0) + 1; continue
    grid = indicadores.rellenar(m1, 60, m1[-1][0])
    sig = None
    for i in range(3, len(grid)):
        if grid[i][0] > cr + 1800:
            break
        k0 = grid[i]
        if k0[5] >= 100 and k0[4] > k0[1]:
            low = min(x[3] for x in grid[:i + 1]); ext = k0[4] / low - 1; r5 = k0[4] / grid[i - 5][4] - 1 if i >= 5 else 0
            if ext <= 0.60 and r5 <= 0.30:
                sig = i; break
    if sig is None:
        salt["sin señal (vela >=$100 sin perseguir)"] = salt.get("sin señal (vela >=$100 sin perseguir)", 0) + 1; continue
    rng = [(x[2] - x[3]) / x[4] for x in grid[max(0, sig - 9):sig + 1] if x[4] > 0]
    atr5 = min(max((sum(rng) / len(rng)) * math.sqrt(5), 0.01), 0.5)
    cst = costos.estimar({"chain": c["chain"], "liquidity": c["liquidity"]}, temprana.SIZE_REF, atr5)
    if cst["total_pct"] > P["max_costo"]:
        salt["costo ida/vuelta > 7% (gas fijo; p.ej. Ethereum con $2)"] = salt.get("costo ida/vuelta > 7% (gas fijo; p.ej. Ethereum con $2)", 0) + 1; continue
    sim = temprana.simular_1m(grid, sig, cst, temprana.SIZE_REF)
    if not sim:
        salt["ventana de 25 min incompleta"] = salt.get("ventana de 25 min incompleta", 0) + 1; continue
    e0 = grid[sig + 1][1]; stop, obj = e0 * 0.8, e0 * 1.6; p60 = None
    for j in range(sig + 1, sig + 27):
        if grid[j][3] <= stop: p60 = False; break
        if grid[j][2] >= obj: p60 = True; break
    sim.update(ts=int(grid[sig][0])); sim["p60"] = bool(p60); res_l.append((c, sim))
    ventaja.agregar(store, f"{c['chain']}:{c['pool']}", temprana.EST, [sim])
    print(f"[{k}/{len(sel)}] {c['token']} ({c['chain']}) liq ${c['liquidity']:,.0f}: señal min {int((grid[sig][0]-cr)/60)}, costo ida/vuelta {cst['total_pct']:.1%}, {sim['res']}, R={sim['r_rules']:+.2f}", flush=True)
ventaja.guardar(D, store)
st = ventaja.estadisticas(store, temprana.EST); ok, mot = ventaja.demostrada(st, 0.0)
n = len(res_l)
print(f"\n== TASA BASE deteccion_temprana ==\nseñales nuevas esta corrida: {n}; omitidos: {salt}")
if n:
    print(f"esta corrida: p(+33% antes que -20%) {sum(1 for c,s in res_l if s['res']=='win')/n:.0%} · p(+60% antes que -20%) {sum(1 for c,s in res_l if s['p60'])/n:.0%} · "
          f"p(stop primero) {sum(1 for c,s in res_l if s['res']=='loss')/n:.0%} · EV con reglas {sum(s['r_rules'] for c,s in res_l)/n:+.2f}R")
print(f"acumulado en ventaja_muestras.json: {st}\npuerta: {'APRUEBA' if ok else 'RECHAZA: ' + '; '.join(mot)}")
