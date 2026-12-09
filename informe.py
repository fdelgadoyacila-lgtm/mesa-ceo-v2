#!/usr/bin/env python3
"""Informe corto en español (solo lectura). Decisiones primero; última línea CAMBIOS=si|no.
Uso: python3 informe.py --perfil agresivo [--min 30]"""
import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import metricas  # noqa: E402
import tesorero as tz  # noqa: E402
from config import DIRS, LIMA, PERFILES  # noqa: E402


def lj(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def informe_final(a, st, D, P, now):
    m = metricas.calcular(st)
    hl = lambda dt: dt.astimezone(LIMA).strftime("%Y-%m-%d %H:%M")
    cer = st.get("closed_positions", [])
    pn = [(p["realized_pnl"], p) for p in cer]
    gan = [x for x in pn if x[0] > 0]; per = [x for x in pn if x[0] <= 0]
    slip = sum(p["size_usd"] * (p.get("slip_in", 0) + p.get("slip_out", 0)) for p in cer)
    gas = sum(p.get("gas_in", 0) + p.get("gas_out", 0) for p in cer)
    L = [f"# INFORME FINAL Mesa CEO v2 [{a.perfil}] — {hl(now)} Lima — PAPEL (sin dinero real)", ""]
    ini = datetime.fromisoformat(st["inicio"]) if st.get("inicio") else None
    L.append(f"Ventana: desde {hl(ini) if ini else '?'} · rondas {st['rounds']} · el bucle sigue hasta {hl(datetime.fromisoformat(st['fin'])) if st.get('fin') else '?'}")
    L.append(f"Capital inicial ${m['capital_inicial']:.2f} → final (a mercado) ${m['capital_actual']:.3f} · P&L neto {m['capital_actual']-m['capital_inicial']:+.3f} USD ({m['rentabilidad_pct']:+.1%}) · realizado ${m['realizado']:+.3f} · no realizado ${m['no_realizado']:+.3f}")
    metas = st.get("metas_alcanzadas") or {}
    L.append("Metas " + "/".join("$%d" % g for g in P["metas"]) + " (mínima/preferente/extraordinaria): " + (", ".join(f"${float(k):.0f}" for k in metas) if metas else "ninguna alcanzada"))
    L.append(f"Operaciones cerradas {len(cer)} (abiertas {len(st['open_positions'])}) · ganadoras {len(gan)} · perdedoras {len(per)} · aciertos {m['aciertos']:.0%}")
    if pn:
        b, w = max(pn, key=lambda x: x[0]), min(pn, key=lambda x: x[0])
        L.append(f"Mejor: {b[1]['token']} ${b[0]:+.3f} ({b[1]['estrategia']}) · Peor: {w[1]['token']} ${w[0]:+.3f} ({w[1]['estrategia']})")
    L.append(f"Comisiones/costos totales ${m['costos_total']:.3f} (slippage estimado ${slip:.3f}, gas ${gas:.3f}) · profit factor {'∞' if m['profit_factor']==float('inf') else '%.2f' % m['profit_factor']} · drawdown máx {m['drawdown_max']:.1%}")
    L.append("Estrategias: " + (" · ".join(f"{k} {v['n']}op ${v['pnl']:+.3f}" for k, v in sorted(m["por_estrategia"].items(), key=lambda kv: -kv[1]['pnl'])) or "sin operaciones cerradas"))
    ok_e = [k for k, v in m["por_estrategia"].items() if v["pnl"] > 0]; mal_e = [k for k, v in m["por_estrategia"].items() if v["pnl"] <= 0]
    L.append(f"  Funcionaron: {', '.join(ok_e) or 'ninguna'} · Fallaron: {', '.join(mal_e) or 'ninguna'}")
    errs, rechazos_v, n_r = {}, 0, 0
    rp = os.path.join(D, "rondas.jsonl")
    if os.path.exists(rp):
        for line in open(rp, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            n_r += 1
            for e in r.get("errores", []):
                errs[e[:90]] = errs.get(e[:90], 0) + 1
            rechazos_v += (r.get("razones") or {}).get("ventaja", 0)
    L.append(f"Errores registrados: {sum(errs.values())} en {n_r} rondas" + (": " + "; ".join(f"{k} (x{v})" for k, v in sorted(errs.items(), key=lambda kv: -kv[1])[:4]) if errs else ""))
    L.append(f"Puerta de ventaja: {rechazos_v} candidatos rechazados por falta de ventaja demostrada.")
    try:
        import ventaja
        store = ventaja.cargar(D)
        for n in list(ventaja.BACKTEST_FIEL) + list(ventaja.FORWARD):
            sx = ventaja.estadisticas(store, n)
            if sx["n"]:
                L.append(f"  evidencia {n}: {sx['n']} señales/{sx['pools']} pools · p={sx['p']:.0%} · EV {sx['ev_R']:+.2f}R")
    except Exception:
        pass
    L += ["", "## ¿Lista para operar en real? NO (todavía)",
          "- Datos: GeckoTerminal/DexScreener/CoinGecko son gratis, con límites de uso y retrasos de segundos a minutos; el precio de ejecución real puede diferir.",
          "- Ejecución: todo es simulado (fills, slippage y fallos modelados). No se ha probado enrutamiento real, MEV, fallos de transacción ni deslizamiento real.",
          "- Stops: son simulados con velas de 5 min y revisiones cada 2.5 min; en real un stop puede ejecutarse peor (gaps) o no ejecutarse en pools ilíquidos.",
          "- Costos: gas y comisión estimados; en tokens de baja liquidez el slippage real puede ser mayor.",
          f"- Ventaja estadística: {'demostrada en alguna estrategia' if any(v['pnl']>0 for v in m['por_estrategia'].values()) and len(cer) >= 30 else 'NO demostrada (menos de 30 operaciones o resultados no positivos); el backtest de la puerta da EV negativo en las estrategias evaluadas'}.",
          "- Para pasar a real harían falta: >=30 operaciones simuladas con EV positivo neto, verificación de ejecución con montos mínimos autorizados por Fabian y wallets/llaves separadas (no incluidas aquí)."]
    txt = "\n".join(L)
    open(os.path.join(D, "informe_final_0800.md"), "w", encoding="utf-8").write(txt + "\n")
    print(txt)
    print("CAMBIOS=no")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perfil", default="agresivo", choices=list(DIRS))
    ap.add_argument("--min", type=int, default=30)
    ap.add_argument("--final", action="store_true", help="informe final de la ventana (snapshot; no cierra posiciones)")
    a = ap.parse_args()
    D, P = DIRS[a.perfil], PERFILES[a.perfil]
    now = datetime.now(timezone.utc)
    st = lj(os.path.join(D, "estado.json"))
    if not st:
        print("Mesa v2: todavía no hay estado (no ha corrido ninguna ronda).\nCAMBIOS=no")
        return
    if a.final:
        return informe_final(a, st, D, P, now)
    desde = now - timedelta(minutes=a.min)
    filas = []
    jp = os.path.join(D, "journal.csv")
    if os.path.exists(jp):
        for r in csv.DictReader(open(jp, encoding="utf-8")):
            try:
                t = datetime.strptime(r["hora_lima"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=LIMA)
            except ValueError:
                continue
            if t >= desde:
                filas.append((t, r))
    rondas = []
    rp = os.path.join(D, "rondas.jsonl")
    if os.path.exists(rp):
        for line in open(rp, encoding="utf-8"):
            try:
                r = json.loads(line)
                t = datetime.strptime(r["hora_lima"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=LIMA)
                t_fin = t + timedelta(seconds=float(r.get("dur_s") or 0))
                if t_fin >= desde:
                    rondas.append(r)
            except Exception:
                continue
    m = metricas.calcular(st)
    fin = datetime.fromisoformat(st["fin"]) if st.get("fin") else None
    hl = lambda dt: dt.astimezone(LIMA).strftime("%H:%M")
    cambios = [x for x in filas if x[1]["lado"] in ("COMPRA", "VENTA", "VENTA PARCIAL")]
    L = [f"=== Informe Mesa CEO v2 [{a.perfil}] · {hl(now)} Lima · últimos {a.min} min · PAPEL (sin dinero real) ==="]
    L.append("DECISIONES:")
    for t, r in filas:
        if r["lado"] == "COMPRA":
            L.append(f"  {hl(t)} ABRIÓ {r['token']} ({r['cadena']}, {r['sector']}) {r['estrategia']} clase {r['clase']} · ${float(r['tamano_usd']):.2f} · stop {r['stop']} · objetivo {r['objetivo']} · riesgo ${float(r['riesgo_usd']):.2f}")
        elif r["lado"] in ("VENTA", "VENTA PARCIAL"):
            L.append(f"  {hl(t)} {'CERRÓ' if r['lado']=='VENTA' else 'PARCIAL'} {r['token']} ({r['cadena']}, {r['estrategia']}) · PnL neto ${float(r['pnl_neto'] or 0):+.3f} · {r['motivo'][:80]}")
        else:
            L.append(f"  {hl(t)} {r['lado']} {r['token']} · ${float(r['pnl_neto'] or 0):+.3f} · {r['motivo'][:80]}")
    if not filas:
        razones = {}
        for r in rondas:
            for k, v in (r.get("razones") or {}).items():
                razones[k] = razones.get(k, 0) + v
        top = ", ".join(f"{k} {v}" for k, v in sorted(razones.items(), key=lambda kv: -kv[1])[:5]) or "sin datos"
        ult = rondas[-1] if rondas else {}
        L.append(f"  Sin operaciones en la ventana. Se buscó en {len([k for k,v in (ult.get('cadenas') or {}).items() if v])} fuentes/cadenas, "
                 f"{ult.get('examinados', 0)} tokens examinados en la última ronda. Bloqueos principales: {top}")
    L.append(f"Capital ${m['capital_actual']:.3f} (inicial ${m['capital_inicial']:.2f}, {m['rentabilidad_pct']:+.1%}) · realizado ${m['realizado']:+.3f} · no realizado ${m['no_realizado']:+.3f} · efectivo ${st['cash']:.2f}")
    metas = st.get("metas_alcanzadas") or {}
    L.append("Metas " + "/".join("$%d" % g for g in P["metas"]) + " (mínima/preferente/extraordinaria): " + (", ".join(f"${float(k):.0f} ✔" for k in metas) if metas else "ninguna alcanzada todavía"))
    if st["open_positions"]:
        L.append("Abiertas: " + " | ".join(
            f"{p['token']} ({p['chain']}·{p['estrategia']}) {p['last_price']/p['entry_price']-1:+.1%} stop {p['stop']:.6g} obj {p['objetivo']:.6g}" for p in st["open_positions"]))
    else:
        L.append("Abiertas: ninguna")
    if st.get("pausa"):
        L.append(f"⏸ Entradas en pausa: {st['pausa']}")
    if rondas:
        u = rondas[-1]
        L.append(f"Rondas en la ventana: {len(rondas)} (esperadas ~{a.min//5}) · última {u['hora_lima'][11:16]} · régimen {u['regimen']} · "
                 f"cadenas con candidatos: {', '.join(k for k, v in (u.get('cadenas') or {}).items() if v)} · clases A/B/C último: {u['clases']['A']}/{u['clases']['B']}/{u['clases']['C']}")
        vetos = [v for r in rondas for v in r.get("vetos", [])]
        if vetos:
            L.append(f"Vetos del Guardián en la ventana ({len(vetos)}): " + " || ".join(vetos[:3]))
        errs = [e for r in rondas for e in r.get("errores", [])]
        if errs:
            L.append("⚠ Errores: " + "; ".join(sorted(set(errs))[:3]))
    else:
        L.append("⚠ No hubo rondas en la ventana.")
    L.append(f"Operaciones cerradas {m['operaciones']} · aciertos {m['aciertos']:.0%} · expectativa ${m['expectativa']:+.3f} · profit factor "
             f"{'∞' if m['profit_factor']==float('inf') else '%.2f' % m['profit_factor']} · drawdown máx {m['drawdown_max']:.1%} · costos ${m['costos_total']:.3f}")
    if m["por_estrategia"]:
        L.append("Por estrategia: " + " · ".join(f"{k} {v['n']}op ${v['pnl']:+.3f}" for k, v in sorted(m["por_estrategia"].items(), key=lambda kv: -kv[1]['pnl'])))
    pid = None
    try:
        pid = int(open(os.path.join(D, "loop.pid")).read())
        os.kill(pid, 0)
        vivo = True
    except Exception:
        vivo = False
    if st.get("terminado"):
        L.append(f"✔ Simulación terminada a las {st['terminado'][11:16]} Lima. Informe final: {os.path.join(D, 'informe_final.md')}")
    else:
        if fin:
            resta = (fin - now).total_seconds() / 3600
            L.append(f"Tiempo restante: {max(resta,0):.1f} h (fin {hl(fin)} Lima) · bucle {'ACTIVO (PID %s)' % pid if vivo else 'DETENIDO ⚠'}")
        if not vivo:
            L.append("ALERTA: el bucle no está corriendo. Reiniciar: cd /workspace/mesa-ceo/v2 && setsid nohup python3 loop.py --perfil %s >> %s/loop.log 2>&1 &" % (a.perfil, D))
    L.append("CAMBIOS=" + ("si" if cambios else "no"))
    print("\n".join(L))


if __name__ == "__main__":
    main()
