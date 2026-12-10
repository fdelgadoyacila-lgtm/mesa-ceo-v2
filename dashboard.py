"""DASHBOARD.md único (se regenera en cada ronda) + cuadre diario + archivo de alertas para el workflow."""
import csv
import os
from collections import Counter
from datetime import datetime, timezone

import benchmark
import gobierno
import tesorero as tz
from config import DIRS, LIMA, LIMITES
from ejecutor import mesa, registro
from ejecutor.ajustes import modo, pausa, perdida_diaria_aplica
from config import SCALPING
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


def _dt(x):
    try:
        return datetime.fromisoformat(x)
    except (TypeError, ValueError):
        return None


def _ult_entrada(state, now):
    from operativa import ultima_entrada_ts
    t = ultima_entrada_ts(state)
    return f"{datetime.fromtimestamp(t, LIMA):%H:%M:%S} (Lima)" if t else "ninguna"


def _hl(x):
    d = _dt(x)
    return d.astimezone(LIMA).strftime("%H:%M:%S") if d else "?"


def _edad(p, now):
    d = _dt(p.get("opened_at"))
    return (now - d.astimezone(now.tzinfo)).total_seconds() / 60 if d else 0.0


def _dur(p):
    a, b = _dt(p.get("opened_at")), _dt(p.get("closed_at"))
    return f"{(b - a).total_seconds() / 60:.1f} min" if a and b else "?"


def generar(state, D, info):
    now = datetime.now(timezone.utc).astimezone(LIMA)
    hoy = now.date().isoformat()
    d = mesa.cuadre_del_dia(state)
    ab = [p for p in state["open_positions"] if p.get("ejec")]
    abierto = sum((p.get("valor_actual") or tz.valor_liq(p)) - p["cost_total"] * p["qty"] / p["qty_initial"] for p in ab)
    cerr = [p for p in state["closed_positions"] if p.get("ejec")]
    gan = [p for p in cerr if p["realized_pnl"] > 0]
    per = [p for p in cerr if p["realized_pnl"] <= 0]
    realizado = sum(p["realized_pnl"] for p in cerr)
    eq = tz.equity(state)
    try:
        bm = benchmark.resumen()
    except Exception as e:
        bm = {"error": str(e)}
    ks = pausa()
    cd = state.get("costos_detalle") or {}
    fall = sum(1 for o in (state.get("ordenes") or {}).values() if o.get("estado") in ("FALLIDA", "EXPIRADA")) + d.get("fallidas", 0)
    estado_mesa = ("STOP TOTAL (requiere a Fabian)" if state.get("stop_total") else "PAUSA (sin nuevas entradas)" if ks else
                   "BLOQUEADA por pérdida diaria" if perdida_diaria_aplica() and d["realizado_usd"] <= -LIMITES["perdida_diaria_max_usd"] else
                   f"BLOQUEADA: {state['reserva_error']}" if state.get("reserva_error") else "ACTIVA")
    L = ["# Mesa CEO v2 — Dashboard", f"Última ejecución: {now:%Y-%m-%d %H:%M} (hora de Lima) · ronda {state['rounds']} · última ronda procesada {state.get('ultima_ronda_procesada')}", "",
         "## Estado del sistema",
         f"- Estado de la mesa: **{estado_mesa}**",
         f"- Modo: **{modo().upper()}** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)",
         f"- PAUSA (sin entradas): {'ACTIVA' if ks else 'no'} · STOP TOTAL: {state.get('stop_total') or 'no'} · Pausa del Tesorero: {state.get('pausa') or 'no'}",
         f"- Orden pendiente de confirmar: {(state.get('orden_pendiente') or {}).get('firma') or 'ninguna'}",
         f"- Incidencias de la ronda: {'; '.join(info.get('errores') or []) or 'ninguna'}", "",
         "## Capital (tope total $15 incluida la reserva de SOL)",
         f"- **Capital total (patrimonio): ${eq:.3f}** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)",
         f"- USDC disponible: ${state['cash']:.3f}",
         f"- Reserva SOL: {state.get('reserva_sol', 0)} SOL ≈ ${state.get('reserva_usd', 0):.3f}",
         f"- Posiciones (valor conservador): ${sum(tz.valor_liq(p) for p in ab):.3f}", "",
         "## P&L y riesgo",
         f"- Hoy: realizado ${d['realizado_usd']:+.3f} · operaciones {d['operaciones']} (sin límite diario) · fallidas {d['fallidas']}",
         f"- Total realizado: **${realizado:+.3f}** · no realizado: **${abierto:+.3f}**",
         (f"- Riesgo restante hoy: ${max(0, LIMITES['perdida_diaria_max_usd'] + min(0, d['realizado_usd'])):.2f} antes del bloqueo · STOP TOTAL si patrimonio ≤ ${LIMITES['capital_pausa_usd']:.0f}"
          if perdida_diaria_aplica() else
          f"- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ ${LIMITES['capital_pausa_usd']:.0f}"),
         f"- Entradas forzadas (papel): si pasan {SCALPING['entrada_forzada_cada_min']} min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: {_ult_entrada(state, now)}",
         f"- Reglas papel: Guardián solo advierte (no veta ni bloquea) · tiempo máximo {SCALPING['max_hold_min']} min y solo se cierra en ganancia neta (si no, 'esperando positivo') · "
         f"tamaño de la próxima entrada (interés compuesto): ${gobierno.tamano_compuesto(state):.2f}"
         + f" (base: {gobierno.base_compuesto(state)[1]}; topes: USDC disponible y capital libre bajo $15)",
         ("- Bucle del job: " + (lambda b: f"{b.get('hora_lima')} · {b.get('ciclos')} revisiones · {b.get('busquedas_entradas')} búsquedas de entradas · error: {b.get('error') or 'ninguno'}")(state["bucle_diag"])) if state.get("bucle_diag") else "- Bucle del job: sin datos",
         ("- Último intento forzado: " + (lambda u: f"{u.get('hora_lima')} · " + (("abrió " + ", ".join(u.get('abrio') or [])) if u.get('abrio') else "sin entrada · " + " | ".join(u.get('rechazos') or [])[:300]))(state["ultima_forzada"])) if state.get("ultima_forzada") else "- Último intento forzado: ninguno todavía",
         f"- Drawdown máx: {_dd(state.get('equity_curve', [])):.1%} · actual {state.get('drawdown_actual', 0):.1%}",
         f"- Operaciones cerradas: {len(cerr)} · ganadoras {len(gan)} · perdedoras {len(per)} · órdenes fallidas/expiradas {fall}", "",
         "## Costos acumulados (por separado; el monto cotizado NO es el recibido)",
         "| Concepto | USD |", "|---|---|",
         f"| Comisión de red | {cd.get('comision_red_usd', 0):.5f} |", f"| Priority fee | {cd.get('priority_fee_usd', 0):.5f} |",
         f"| Slippage (medido; en papel = 0, no existe fill real) | {cd.get('slippage_usd', 0):.5f} |",
         f"| Price impact (ya incluido en la cotización) | {cd.get('price_impact_usd', 0):.5f} |",
         f"| Apertura de cuenta de token (renta) | {cd.get('apertura_cuenta_token_usd', 0):.5f} |",
         f"| Renta recuperada al cerrar cuenta | {cd.get('renta_recuperada_usd', 0):.5f} |",
         f"| **Total entrada** | {cd.get('total_entrada_usd', 0):.5f} |", f"| **Total salida** | {cd.get('total_salida_usd', 0):.5f} |", "",
         f"## Benchmark (papel, mismas cotizaciones reales de Jupiter)",
         f"- Compra al azar ({bm.get('aleatorias_cerradas', 0)} cerradas): ${bm.get('aleatorias_pnl_usd', 0):+.3f} · mantener SOL (sobre $15): ${bm.get('hold_sol_pnl_usd', 0):+.3f}"
         + (f" (SOL ${bm['sol_inicio']:.2f} → ${bm['sol_ahora']:.2f})" if bm.get("sol_inicio") and bm.get("sol_ahora") else ""), "",
         "## Posiciones abiertas"]
    if ab:
        L.append("| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado | Guardián |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for p in ab:
            rem = p["cost_total"] * p["qty"] / p["qty_initial"]
            L.append(f"| {p['token']}{' (entrada forzada cada 5 min)' if p.get('entrada_forzada') else ''} | {rem:.3f} | {p.get('valor_actual', 0):.3f} | {p.get('pnl_pct', 0):+.2%} | {_edad(p, now):.1f} min | "
                     f"{SCALPING['max_hold_min']} min | {p['stop']:.6g} (-{p.get('stop_pct', 0):.1%}) | "
                     f"{p.get('objetivo_neto_usd', 0):.4f} | ${p.get('liq_actual') or p.get('liq_entrada') or 0:,.0f} | "
                     f"{'ATASCADA' if p.get('atascada') else ('esperando positivo' if p.get('esperando_positivo') else 'ok')} | "
                     f"{(p.get('advertencia_guardian') or ('advertencia del Guardián: ' + str(p.get('veredicto') or '?')))[:140]} |")
    else:
        L.append("Ninguna.")
    L += ["", "## Operaciones cerradas (scalping) — P&L neto tras costos y duración"]
    if cerr:
        L.append("| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo | Guardián |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for p in cerr[-30:][::-1]:
            L.append(f"| {p['token']}{' (entrada forzada cada 5 min)' if p.get('entrada_forzada') else ''} | {_hl(p.get('opened_at'))} | {_hl(p.get('closed_at'))} | {_dur(p)} | {p['realized_pnl']:+.4f} | "
                     f"{p.get('costos_pagados', 0):.4f} | {(p.get('exit_reason') or '')[:80]} | "
                     f"{'PAPEL (fill simulado con cotización real de Jupiter)' if p.get('modo') != 'real' else 'REAL'} | "
                     f"{(p.get('advertencia_guardian') or ('advertencia del Guardián: ' + str(p.get('veredicto') or '?')))[:140]} |")
    else:
        L.append("Ninguna todavía.")
    invertido = sum(p.get("cost_total", 0) * p["qty"] / p["qty_initial"] for p in ab)
    L += ["", "## Criptomonedas operadas y capital invertido",
          f"- **Capital invertido ahora: ${invertido:.3f}** en {len(ab)} posición(es) · disponible en USDC: ${state['cash']:.3f}"]
    ops = state.get("operadas") or {}
    if ops:
        L.append("| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |")
        L.append("|---|---|---|---|---|---|")
        for mint, o in sorted(ops.items(), key=lambda kv: -kv[1]["comprado_usd"]):
            L.append(f"| {o['token']} (`{mint[:6]}…`) | {o.get('categoria', 'desconocida')} | {o['compras']} | {o['ventas']} | {o['comprado_usd']:.3f} | {o['vendido_usd']:.3f} |")
    else:
        L.append("Ninguna todavía.")
    cats = {}
    for c in RONDA["candidatos"]:
        k = c.get("categoria") or "desconocida"
        cats[k] = cats.get(k, 0) + 1
    L += ["", "Categorías de los candidatos explorados (si no hay dato: desconocida): " + (", ".join(f"{k} {v}" for k, v in sorted(cats.items(), key=lambda kv: -kv[1])) or "ninguno")]
    L += ["", "## Candidatos de la ronda", ", ".join(info.get("candidatos") or []) or "ninguno", "", "## Veredictos del Guardián"]
    L += [f"- {t}: **{v}** — {r}" for t, v, r in RONDA["guardian"]] or ["Sin revisiones esta ronda."]
    L += ["", "## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)"]
    L += [f"- {t}: **{dec}** — {m}" for t, dec, m in RONDA["decisiones"]] or ["Ninguna."]
    L += ["", "## Rechazos de hoy por motivo"]
    rc = _rechazos_hoy(D, hoy)
    L += [f"- {k}: {v}" for k, v in rc.most_common(15)] or ["Ninguno."]
    if RONDA["alertas"]:
        L += ["", "## Alertas de la ronda"] + [f"- {a}" for a in RONDA["alertas"]]
    destino = os.environ.get("DASHBOARD_FILE", os.path.join(RAIZ, "DASHBOARD.md"))
    tmp = destino + ".tmp"
    open(tmp, "w", encoding="utf-8").write("\n".join(L) + "\n")
    os.replace(tmp, destino)
    registro.evento("ronda", ronda=state["rounds"], modo=modo(), equity=round(eq, 4), candidatos=info.get("candidatos"),
                    guardian=[list(x) for x in RONDA["guardian"]], decisiones=[list(x) for x in RONDA["decisiones"]],
                    rechazos_hoy=dict(rc), errores=info.get("errores"))
    huella = (d["dia"], round(d["realizado_usd"], 4), d["operaciones"], d["fallidas"], len(ab))
    if tuple(state.get("_ult_cuadre") or ()) != huella:
        registro.cuadre({"dia": d["dia"], "realizado_usd": round(d["realizado_usd"], 4), "abierto_usd": round(abierto, 4),
                         "comisiones_usd": round(d["comisiones_usd"], 5), "operaciones": d["operaciones"],
                         "ordenes_fallidas": d["fallidas"], "posiciones_abiertas": len(ab), "equity": round(eq, 4),
                         "costos_detalle": cd})
        state["_ult_cuadre"] = list(huella)
    # ---- alertas para el workflow (Issue de GitHub)
    al = list(RONDA["alertas"])
    if state.get("stop_total") and state.get("_alerta_stop_total") != state["stop_total"]:
        al.append(f"**STOP TOTAL / CAPITAL MÍNIMO** — {state['stop_total']}: la mesa no abre nuevas posiciones hasta que Fabian autorice (borrar 'stop_total' en estado.json de la rama `estado`)")
        state["_alerta_stop_total"] = state["stop_total"]
    if perdida_diaria_aplica() and d["realizado_usd"] <= -LIMITES["perdida_diaria_max_usd"] and state.get("_alerta_bloqueo") != d["dia"]:
        al.append(f"**PÉRDIDA DIARIA MÁXIMA** — pérdida realizada ${-d['realizado_usd']:.2f} ≥ ${LIMITES['perdida_diaria_max_usd']:.0f}; sin entradas hasta mañana")
        state["_alerta_bloqueo"] = d["dia"]
    if (ks or None) != state.get("_alerta_pausa"):
        al.append(f"**KILL SWITCH** — PAUSA {'ACTIVADA (sin nuevas entradas)' if ks else 'desactivada'}")
        state["_alerta_pausa"] = ks or None
    if len(RONDA["conexion"]) >= 2:
        al.append("**PROBLEMAS DE CONEXIÓN** — " + "; ".join(RONDA["conexion"][:4])[:800])
    if info.get("errores"):
        al.append("**ERROR CRÍTICO** — " + "; ".join(info["errores"])[:1500])
    f = os.environ.get("ALERTA_FILE", os.path.join(RAIZ, "alerta_ronda.md"))
    if al:
        open(f, "w", encoding="utf-8").write(f"Ronda {state['rounds']} · {now:%Y-%m-%d %H:%M} Lima · modo {modo()}\n\n" + "\n".join(f"- {a}" for a in al) + "\n")
    elif os.path.exists(f):
        os.remove(f)
