"""DASHBOARD.md único (se regenera en cada ronda) + cuadre diario + archivo de alertas para el workflow."""
import csv
import os
from collections import Counter
from datetime import datetime, timezone

import benchmark
import tesorero as tz
from config import DIRS, LIMA, LIMITES
from ejecutor import mesa, registro
from ejecutor.ajustes import modo, pausa
from operativa import RONDA

RAIZ = os.path.dirname(os.path.abspath(__file__))


def _rechazos_hoy(D, hoy):
    p = os.path.join(D, "rejections.csv")
    c = Counter()
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if (r.get("hora_lima") or "").startswith(hoy):
                c[r.get("categoria") or "?"] += 1
    return c


def _dd(curva):
    pico, dd = None, 0.0
    for x in curva:
        e = x["equity"]
        pico = e if pico is None else max(pico, e)
        dd = max(dd, 1 - e / pico if pico else 0)
    return dd


def generar(state, D, info):
    now = datetime.now(timezone.utc).astimezone(LIMA)
    hoy = now.date().isoformat()
    d = mesa.cuadre_del_dia(state)
    ab = [p for p in state["open_positions"] if p.get("ejec")]
    abierto = sum((p.get("valor_actual") or tz.valor_liq(p)) - p["cost_total"] * p["qty"] / p["qty_initial"] for p in ab)
    cerr = [p for p in state["closed_positions"] if p.get("ejec")]
    gan = [p for p in cerr if p["realized_pnl"] > 0]
    eq = tz.equity(state)
    bm = {}
    try:
        bm = benchmark.resumen()
    except Exception as e:
        bm = {"error": str(e)}
    ks = pausa()
    L = [f"# Mesa CEO v2 — Dashboard", f"Actualizado: {now:%Y-%m-%d %H:%M} (hora de Lima) · ronda {state['rounds']}", "",
         "## Estado del sistema",
         f"- Modo: **{modo().upper()}** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)",
         f"- Kill switch: {ks or 'no'} · Stop total: {state.get('stop_total') or 'no'} · Pausa del Tesorero: {state.get('pausa') or 'no'}",
         f"- Orden pendiente de confirmar: {(state.get('orden_pendiente') or {}).get('firma') or 'ninguna'}",
         f"- Incidencias de la ronda: {'; '.join(info.get('errores') or []) or 'ninguna'}", "",
         "## P&L y riesgo",
         f"- Capital (equity): **${eq:.3f}** de ${LIMITES['capital_max_usd']:.0f} · efectivo ${state['cash']:.3f}",
         f"- Hoy: realizado ${d['realizado_usd']:+.3f} · abierto ${abierto:+.3f} · comisiones ${d['comisiones_usd']:.4f} · operaciones {d['operaciones']}/{LIMITES['max_operaciones_dia']} · órdenes fallidas {d['fallidas']}",
         f"- Riesgo restante hoy: ${max(0, LIMITES['perdida_diaria_max_usd'] + min(0, d['realizado_usd'])):.2f} de pérdida antes del bloqueo · stop total si capital ≤ ${LIMITES['capital_pausa_usd']:.0f}",
         f"- Operaciones cerradas (ejecutor): {len(cerr)} · ganadoras {len(gan)} · P&L neto ${sum(p['realized_pnl'] for p in cerr):+.3f} · drawdown máx {_dd(state.get('equity_curve', [])):.1%}",
         f"- Benchmark: compra al azar ({bm.get('aleatorias_cerradas', 0)} cerradas) ${bm.get('aleatorias_pnl_usd', 0):+.3f} · mantener SOL ${bm.get('hold_sol_pnl_usd', 0):+.3f}"
         + (f" (SOL ${bm['sol_inicio']:.2f} → ${bm['sol_ahora']:.2f})" if bm.get("sol_inicio") and bm.get("sol_ahora") else ""), "",
         "## Posiciones abiertas"]
    if ab:
        L.append("| Token | Costo $ | Valor $ | P&L | Stop | Objetivo | Trailing | Liquidez | Estado |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for p in ab:
            rem = p["cost_total"] * p["qty"] / p["qty_initial"]
            L.append(f"| {p['token']} | {rem:.3f} | {p.get('valor_actual', 0):.3f} | {p.get('pnl_pct', 0):+.1%} | {p['stop']:.6g} | {p['objetivo']:.6g} | "
                     f"{'activo' if p.get('trail_on') else 'no'} | ${p.get('liq_actual') or p.get('liq_entrada') or 0:,.0f} | {'ATASCADA' if p.get('atascada') else 'ok'} |")
    else:
        L.append("Ninguna.")
    L += ["", "## Candidatos de la ronda", ", ".join(info.get("candidatos") or []) or "ninguno", "",
          "## Veredictos del Guardián"]
    g = RONDA["guardian"]
    L += [f"- {t}: **{v}** — {r}" for t, v, r in g] or ["Sin revisiones esta ronda."]
    L += ["", "## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)"]
    L += [f"- {t}: **{dec}** — {m}" for t, dec, m in RONDA["decisiones"]] or ["Ninguna."]
    L += ["", f"## Rechazos de hoy por motivo"]
    rc = _rechazos_hoy(D, hoy)
    L += [f"- {k}: {v}" for k, v in rc.most_common(15)] or ["Ninguno."]
    if RONDA["alertas"]:
        L += ["", "## Alertas de la ronda"] + [f"- {a}" for a in RONDA["alertas"]]
    open(os.path.join(RAIZ, "DASHBOARD.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    registro.evento("ronda", ronda=state["rounds"], modo=modo(), equity=round(eq, 4), candidatos=info.get("candidatos"),
                    guardian=[list(x) for x in RONDA["guardian"]], decisiones=[list(x) for x in RONDA["decisiones"]],
                    rechazos_hoy=dict(rc), errores=info.get("errores"))
    # cuadre diario (append-only): una línea por ronda con cambios
    huella = (d["dia"], round(d["realizado_usd"], 4), d["operaciones"], d["fallidas"], len(ab))
    if tuple(state.get("_ult_cuadre") or ()) != huella:
        registro.cuadre({"dia": d["dia"], "realizado_usd": round(d["realizado_usd"], 4), "abierto_usd": round(abierto, 4),
                         "comisiones_usd": round(d["comisiones_usd"], 5), "operaciones": d["operaciones"],
                         "ordenes_fallidas": d["fallidas"], "posiciones_abiertas": len(ab), "equity": round(eq, 4)})
        state["_ult_cuadre"] = list(huella)
    # alertas para el workflow (Issue de GitHub)
    al = list(RONDA["alertas"])
    if state.get("stop_total") and not state.get("_alerta_stop_total"):
        al.append(f"**STOP TOTAL** — {state['stop_total']}: la mesa queda pausada hasta que Fabian autorice (borrar 'stop_total' en estado/estado.json)")
        state["_alerta_stop_total"] = True
    if d["realizado_usd"] <= -LIMITES["perdida_diaria_max_usd"] and state.get("_alerta_bloqueo") != d["dia"]:
        al.append(f"**BLOQUEO DIARIO** — pérdida realizada ${-d['realizado_usd']:.2f} ≥ ${LIMITES['perdida_diaria_max_usd']:.0f}")
        state["_alerta_bloqueo"] = d["dia"]
    if info.get("errores"):
        al.append("**ERROR** — " + "; ".join(info["errores"])[:1500])
    f = os.environ.get("ALERTA_FILE", os.path.join(RAIZ, "alerta_ronda.md"))
    if al:
        open(f, "w", encoding="utf-8").write(f"Ronda {state['rounds']} · {now:%Y-%m-%d %H:%M} Lima · modo {modo()}\n\n" + "\n".join(f"- {a}" for a in al) + "\n")
    elif os.path.exists(f):
        os.remove(f)
