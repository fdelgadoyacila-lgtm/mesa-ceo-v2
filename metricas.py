"""Métricas v2: capital, realizado/no realizado, aciertos, expectativa, profit factor, drawdown, costos,
rendimiento por estrategia / cadena / sector, duración promedio."""
from datetime import datetime, timezone

import tesorero as tz


def _dur_min(p):
    try:
        return (tz.parse(p["closed_at"]) - tz.parse(p["opened_at"])).total_seconds() / 60
    except Exception:
        return None


def _grupo(cerradas, clave):
    out = {}
    for p in cerradas:
        g = out.setdefault(p.get(clave) or "?", {"n": 0, "pnl": 0.0, "gan": 0})
        g["n"] += 1
        g["pnl"] += p["realized_pnl"]
        g["gan"] += 1 if p["realized_pnl"] > 0 else 0
    for g in out.values():
        g["aciertos"] = g["gan"] / g["n"] if g["n"] else 0.0
        g["pnl"] = round(g["pnl"], 4)
    return out


def calcular(state):
    cerradas = state["closed_positions"]
    abiertas = state["open_positions"]
    cap0 = state["capital_inicial"]
    eq = tz.equity(state)
    realizado = sum(p["realized_pnl"] for p in cerradas) + sum(p["realized_pnl"] for p in abiertas)
    no_real = sum(tz.pnl_no_realizado(p) for p in abiertas)
    pn = [p["realized_pnl"] for p in cerradas]
    gan = [x for x in pn if x > 0]
    per = [x for x in pn if x <= 0]
    gp, gl = sum(gan), -sum(per)
    wr = len(gan) / len(pn) if pn else 0.0
    avg_g = gp / len(gan) if gan else 0.0
    avg_p = gl / len(per) if per else 0.0
    curva = [e["equity"] for e in state.get("equity_curve", [])] + [eq]
    pico, dd = 0.0, 0.0
    for v in curva:
        pico = max(pico, v)
        dd = max(dd, (pico - v) / pico if pico else 0)
    durs = [d for d in (_dur_min(p) for p in cerradas) if d is not None]
    ac = state.get("costos", {"gas": 0.0, "slippage": 0.0, "impuestos": 0.0})
    return {
        "capital_inicial": cap0, "capital_actual": round(eq, 4), "rentabilidad_neta": round(eq - cap0, 4),
        "rentabilidad_pct": (eq / cap0 - 1) if cap0 else 0.0, "realizado": round(realizado, 4),
        "no_realizado": round(no_real, 4), "perdidas_realizadas": round(-gl, 4),
        "operaciones": len(pn), "ganadoras": len(gan), "perdedoras": len(per), "aciertos": wr,
        "ganancia_media": round(avg_g, 4), "perdida_media": round(avg_p, 4),
        "expectativa": round(sum(pn) / len(pn), 4) if pn else 0.0,
        "profit_factor": (gp / gl) if gl > 0 else (float("inf") if gp > 0 else 0.0),
        "drawdown_max": dd, "comisiones_gas": round(ac["gas"], 4), "slippage": round(ac["slippage"], 4),
        "impuestos": round(ac["impuestos"], 4), "costos_total": round(ac["gas"] + ac["slippage"] + ac["impuestos"], 4),
        "duracion_media_min": round(sum(durs) / len(durs), 1) if durs else None,
        "por_estrategia": _grupo(cerradas, "estrategia"), "por_cadena": _grupo(cerradas, "chain"),
        "por_sector": _grupo(cerradas, "sector"), "abiertas": len(abiertas),
        "fallos_ejecucion": state.get("fallos_ejecucion", 0),
    }


def pesos_aprendidos(state, minimo=6):
    """Peso por estrategia según expectativa neta real (solo con >= 6 operaciones; sin sobreajustar)."""
    g = _grupo(state["closed_positions"], "estrategia")
    pesos = {}
    for k, v in g.items():
        if v["n"] >= minimo:
            exp = v["pnl"] / v["n"]
            pesos[k] = 1.1 if exp > 0 else 0.7
    return pesos


def texto(m, state=None):
    pf = "∞" if m["profit_factor"] == float("inf") else f"{m['profit_factor']:.2f}"
    L = [
        f"Capital: inicial ${m['capital_inicial']:.2f} → actual ${m['capital_actual']:.2f} ({m['rentabilidad_pct']:+.1%}) · neto ${m['rentabilidad_neta']:+.3f}",
        f"Realizado ${m['realizado']:+.3f} (pérdidas ${m['perdidas_realizadas']:+.3f}) · no realizado ${m['no_realizado']:+.3f}",
        f"Operaciones cerradas {m['operaciones']}: {m['ganadoras']} ganadoras / {m['perdedoras']} perdedoras · aciertos {m['aciertos']:.0%}",
        f"Ganancia media ${m['ganancia_media']:.3f} · pérdida media ${m['perdida_media']:.3f} · expectativa ${m['expectativa']:+.3f}/op · profit factor {pf}",
        f"Drawdown máx {m['drawdown_max']:.1%} · costos: gas ${m['comisiones_gas']:.3f}, slippage ${m['slippage']:.3f}, impuestos ${m['impuestos']:.3f} (total ${m['costos_total']:.3f})",
        f"Duración media {m['duracion_media_min'] if m['duracion_media_min'] is not None else 's/d'} min · fallos de ejecución {m['fallos_ejecucion']}",
    ]
    for nombre, g in (("Por estrategia", m["por_estrategia"]), ("Por cadena", m["por_cadena"]), ("Por sector", m["por_sector"])):
        if g:
            L.append(f"{nombre}: " + " · ".join(f"{k} {v['n']}op ${v['pnl']:+.3f} ({v['aciertos']:.0%})" for k, v in sorted(g.items(), key=lambda kv: -kv[1]['pnl'])))
    return "\n".join(L)
