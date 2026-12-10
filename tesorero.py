"""El Tesorero v2 — capital, riesgo, salidas y simulación realista. PAPEL SOLAMENTE.
Sin apalancamiento, sin martingala, nunca capital adicional. Tamaño sale del riesgo (stop + costos), no de un % fijo."""
import random
from datetime import datetime, timedelta, timezone

import costos
import indicadores
from config import FALLO_ENTRADA_P, FALLO_VENTA_P, LIMA
from ejecutor.ajustes import perdida_diaria_aplica


def parse(s):
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def valor_liq(p, px=None):
    if p.get("ejec") and px is None:
        # valor conservador: cotización REAL de venta de Jupiter (ya incluye price impact) menos costo estimado de salida.
        # Si aún no hay cotización de esta posición, se valora al costo restante menos 5% (nunca por encima de lo pagado).
        va = p.get("valor_actual")
        if va is None:
            va = p["cost_total"] * p["qty"] / p["qty_initial"] * 0.95
        return max(0.0, va - p["gas_out"])
    px = px or p.get("last_price") or p["entry_price"]
    return max(0.0, p["qty"] * px * (1 - p["slip_out"]) * (1 - p["sell_tax"]) - p["gas_out"])


def equity(state):
    """Patrimonio = USDC + reserva de SOL (en USD) + valor conservador de las posiciones (tras costos de salida)."""
    return state["cash"] + state.get("reserva_usd", 0.0) + sum(valor_liq(p) for p in state["open_positions"])


def pnl_no_realizado(p):
    rem = p["cost_total"] * p["qty"] / p["qty_initial"]
    return valor_liq(p) - rem


def costos_acum(state):
    return state.setdefault("costos", {"gas": 0.0, "slippage": 0.0, "impuestos": 0.0})


# ---------------------------------------------------------------- límites
def actualizar_limites(state, P, now):
    eq = equity(state)
    d = now.astimezone(LIMA).date().isoformat()
    if state.get("day") != d:
        state["day"], state["sod_equity"] = d, eq
    state["peak_equity"] = max(state.get("peak_equity", eq), eq)
    avisos = []
    # metas: al llegar a una, frenar entradas unas rondas y proteger
    for g in P["metas"]:
        if eq >= g and g not in state.setdefault("metas_alcanzadas", {}):
            state["metas_alcanzadas"][g] = now.isoformat()
            state["proteccion"] = True
            state["frenar_hasta_ronda"] = state["rounds"] + 3
            state["piso_proteccion"] = g * 0.90
            avisos.append(f"META ${g:.0f} alcanzada (equity ${eq:.2f}): se frenan entradas 3 rondas, riesgo a la mitad y trailing más corto")
    pausa = None
    if perdida_diaria_aplica() and eq <= state["sod_equity"] * (1 - P["perdida_diaria"]):
        pausa = f"pérdida diaria {1 - eq / state['sod_equity']:.0%} >= {P['perdida_diaria']:.0%}"
    dd = 1 - eq / state["peak_equity"] if state["peak_equity"] else 0
    state["drawdown_actual"] = dd
    if dd >= P["dd_max"] and not state.get("dd_hasta"):
        state["dd_hasta"] = (now + timedelta(minutes=P["dd_pausa_min"])).isoformat()
        state["dd_reducido"] = True
        avisos.append(f"DRAWDOWN {dd:.0%} >= {P['dd_max']:.0%}: se suspenden entradas {P['dd_pausa_min']} min y luego se reanuda con riesgo a la mitad")
    if state.get("dd_hasta"):
        if now < parse(state["dd_hasta"]):
            pausa = pausa or f"drawdown máximo ({dd:.0%}); reanuda {parse(state['dd_hasta']).astimezone(LIMA):%H:%M}"
        else:
            state["dd_hasta"] = None
            state["peak_equity"] = eq   # nuevo pico de referencia tras la revisión
    if state.get("frenar_hasta_ronda", 0) > state["rounds"]:
        pausa = pausa or "meta alcanzada: entradas frenadas para proteger ganancias"
    if state.get("proteccion") and eq < state.get("piso_proteccion", 0):
        pausa = pausa or f"capital bajo el piso protegido ${state['piso_proteccion']:.2f}"
    import os as _os
    from config import DIRS as _DIRS
    _flag = _os.path.join(_DIRS["agresivo"], "PAUSA_ENTRADAS")
    if _os.path.exists(_flag):
        pausa = pausa or ("orden del director: " + (open(_flag, encoding="utf-8").read().strip() or "entradas pausadas"))
    state["pausa"] = pausa
    return avisos


def factor_riesgo(state, P):
    eq, cap = equity(state), state["capital_inicial"]
    f = 1.0
    if eq < cap:
        f *= max(0.5, eq / cap)          # menos exposición si el capital baja
    if state.get("consec_perdidas", 0) >= 3:
        f *= 0.6                          # nunca subir tamaño tras pérdidas
    if state.get("proteccion") or state.get("dd_reducido"):
        f *= 0.5
    return f


def permitido(state, P, c, sector, narr):
    """Límites de cupos y correlación. Devuelve motivo o None."""
    ab = state["open_positions"]
    if any(p["contract"].lower() == (c.get("contract") or "").lower() for p in ab):
        return "ya hay una posición abierta en este activo (no se recompra)"
    if len(ab) >= P["max_pos"]:
        return f"sin cupos ({P['max_pos']} posiciones)"
    if sum(1 for p in ab if p["chain"] == c["chain"]) >= P["max_por_cadena"] and c["chain"] != "cg":
        return f"correlación: ya hay {P['max_por_cadena']} posiciones en {c['chain']}"
    if c["chain"] == "cg" and sum(1 for p in ab if p["chain"] == "cg") >= P["max_cg"]:
        return "ya hay el máximo de monedas grandes"
    if sum(1 for p in ab if p["sector"] == sector) >= P["max_por_sector"]:
        return f"correlación: ya hay {P['max_por_sector']} posiciones del sector {sector}"
    if narr and sum(1 for p in ab if p.get("narrativa") == narr) >= P["max_por_narr"]:
        return f"correlación: ya hay una posición con la narrativa '{narr}'"
    return None


def dimensionar(state, P, clase, plan, cst):
    """Tamaño por riesgo: size = (riesgo$ - gas) / (stop% + slippage ida/vuelta + impuestos). Devuelve (size, motivo)."""
    eq = equity(state)
    riesgo_pct = P["riesgo_A"] * (1.0 if clase == "A" else 0.5)
    riesgo = eq * riesgo_pct * factor_riesgo(state, P)
    cap_abierto = eq * P["riesgo_abierto_max"] - sum(p["riesgo_usd"] for p in state["open_positions"])
    if cap_abierto <= 0:
        return 0.0, "riesgo abierto total al límite"
    riesgo = min(riesgo, cap_abierto)
    var = plan["stop_pct"] + cst["slip_in"] + cst["slip_out"] + cst["buy_tax"] + cst["sell_tax"]
    size = (riesgo - cst["gas_in"] - cst["gas_out"]) / var
    size = min(size, eq * P["tam_max"], state["cash"] - cst["gas_in"] - 0.01)
    if size < P["tam_min"]:
        return 0.0, f"tamaño ${max(size,0):.2f} < mínimo ${P['tam_min']:.2f} (riesgo ${riesgo:.2f}, efectivo ${state['cash']:.2f})"
    return size, None


# ---------------------------------------------------------------- ejecución
def abrir(state, P, c, plan, clase, size, cst, now, ronda, guard, inv, sector, narr, nota_sent, forzada=False):
    """Intenta abrir. Devuelve (pos|None, evento_fallo|None)."""
    import gobierno
    if gobierno.activo(c.get("chain")):   # Solana: ticket -> Ejecutor (Jupiter); cifras reales de cotización/ejecución
        import operativa
        return operativa.abrir(state, P, c, plan, clase, size, cst, now, ronda, guard, inv, sector, narr, nota_sent, equity(state), forzada=forzada)
    px0 = c.get("price")
    try:
        px0 = float(px0) if px0 is not None else 0.0
    except (TypeError, ValueError):
        px0 = 0.0
    if px0 <= 0:
        return None, {"lado": "FALLO_ENTRADA", "costos": 0.0, "pnl": 0.0,
                      "motivo": "precio inválido (<=0); no se simula la entrada"}
    ac = costos_acum(state)
    if random.random() < FALLO_ENTRADA_P:
        state["cash"] -= cst["gas_in"]
        ac["gas"] += cst["gas_in"]
        state["fallos_ejecucion"] = state.get("fallos_ejecucion", 0) + 1
        return None, {"lado": "FALLO_ENTRADA", "costos": cst["gas_in"], "pnl": -cst["gas_in"],
                      "motivo": "orden no se llenó (fallo de ejecución simulado); se pagó el gas"}
    fill = c["price"] * (1 + cst["slip_in"])
    qty = size * (1 - cst["buy_tax"]) / fill
    state["cash"] -= size + cst["gas_in"]
    ac["gas"] += cst["gas_in"]
    ac["slippage"] += size * cst["slip_in"]
    ac["impuestos"] += size * cst["buy_tax"]
    px = c["price"]
    tp1 = px * (1 + 0.55 * plan["target_pct"])
    riesgo_usd = size * (plan["stop_pct"] + cst["slip_in"] + cst["slip_out"] + cst["buy_tax"] + cst["sell_tax"]) + cst["gas_in"] + cst["gas_out"]
    pos = {
        "id": f"{c['chain']}:{c['contract']}:{int(now.timestamp())}", "token": c["token"], "contract": c["contract"],
        "chain": c["chain"], "pool": c["pool"], "sector": sector, "narrativa": narr, "estrategia": plan["estrategia"],
        "clase": clase, "establecida": bool(c.get("establecida")), "opened_at": now.isoformat(), "ronda_apertura": ronda,
        "entry_price": px, "entry_fill": fill, "size_usd": size, "cost_total": size + cst["gas_in"],
        "qty": qty, "qty_initial": qty, "stop": plan["stop"], "stop_pct": plan["stop_pct"], "objetivo": plan["objetivo"],
        "tp1": tp1, "inval_px": plan["invalidacion_px"], "horizonte_min": plan["horizonte_min"], "peak": px,
        "parcial": False, "trail_pct": max(0.02, min(0.10, 0.5 * plan["target_pct"])) if not c.get("establecida") else 0.02,
        "riesgo_usd": riesgo_usd, "slip_in": cst["slip_in"], "slip_out": cst["slip_out"], "buy_tax": cst["buy_tax"],
        "sell_tax": cst["sell_tax"], "gas_in": cst["gas_in"], "gas_out": cst["gas_out"],
        "riesgo_venta": bool(guard.get("riesgo_venta")), "realized_pnl": 0.0, "last_price": px,
        "motivo": plan["motivo"], "temporalidad": plan["temporalidad"], "invalidacion": plan["invalidacion"],
        "rr_plan": plan["rr"], "guardian": guard.get("resumen"), "investigador": inv.get("resumen"),
        "sentimiento": nota_sent, "last_check_ts": now.timestamp(), "fallos_venta": 0, "costos_pagados": cst["gas_in"] + size * (cst["slip_in"] + cst["buy_tax"]),
    }
    state["open_positions"].append(pos)
    return pos, None


def _be_price(pos):
    rem = pos["cost_total"] * pos["qty"] / pos["qty_initial"]
    return (rem + pos["gas_out"]) / (pos["qty"] * (1 - pos["slip_out"]) * (1 - pos["sell_tax"]))


def vender(state, pos, frac, px, now, motivo):
    """Vende una fracción de lo que queda. Devuelve (evento, cerrada)."""
    if pos.get("ejec"):   # posición del Ejecutor: venta vía Jupiter (con reintentos solo en salidas)
        import operativa
        return operativa.vender(state, pos, frac, px, now, motivo, equity(state))
    try:
        pxv = float(px) if px is not None else 0.0
    except (TypeError, ValueError):
        pxv = 0.0
    if pxv <= 0:
        return {"lado": "FALLO_VENTA", "pos": pos, "precio": px, "size": 0.0, "pnl": 0.0, "costos": 0.0,
                "motivo": f"precio inválido ({px}); no se simula la salida. Intención: {motivo}"}, False
    px = pxv
    ac = costos_acum(state)
    if pos["riesgo_venta"] and random.random() < FALLO_VENTA_P:
        state["cash"] -= pos["gas_out"]
        pos["realized_pnl"] -= pos["gas_out"]
        pos["fallos_venta"] += 1
        pos["costos_pagados"] += pos["gas_out"]
        ac["gas"] += pos["gas_out"]
        state["fallos_ejecucion"] = state.get("fallos_ejecucion", 0) + 1
        return {"lado": "FALLO_VENTA", "pos": pos, "precio": px, "size": 0.0, "pnl": -pos["gas_out"], "costos": pos["gas_out"],
                "motivo": f"fallo de venta simulado (riesgo de venta marcado por el Guardián); se reintenta. Intención: {motivo}"}, False
    q = pos["qty"] * frac
    bruto = q * px
    sl = bruto * pos["slip_out"]
    tax = (bruto - sl) * pos["sell_tax"]
    ingreso = bruto - sl - tax - pos["gas_out"]
    parte = pos["cost_total"] * (q / pos["qty_initial"])
    pnl = ingreso - parte
    state["cash"] += ingreso
    pos["qty"] -= q
    pos["realized_pnl"] += pnl
    pos["costos_pagados"] += sl + tax + pos["gas_out"]
    ac["gas"] += pos["gas_out"]; ac["slippage"] += sl; ac["impuestos"] += tax
    cerrada = pos["qty"] <= pos["qty_initial"] * 1e-9
    return {"lado": "VENTA" if cerrada else "VENTA PARCIAL", "pos": pos, "precio": px, "size": ingreso, "pnl": pnl,
            "costos": sl + tax + pos["gas_out"], "motivo": motivo}, cerrada


def gestionar(state, P, pos, velas, price, now):
    """Salidas: stop, parcial, trailing, objetivo, invalidación, agotamiento, time stop, corta perdedora."""
    try:
        price = float(price) if price is not None else 0.0
    except (TypeError, ValueError):
        price = 0.0
    if price <= 0:
        return []
    ev = []
    opened = parse(pos["opened_at"])
    since = pos.get("last_check_ts") or opened.timestamp()
    obs = []
    for ts, o, h, l, cl, v in velas:
        if ts + 300 <= since and not pos["establecida"]:
            continue
        if pos["establecida"]:
            continue   # velas de 30m de CG no se usan para stops intra-vela (solo precio actual)
        obs.append((cl, cl, cl, cl) if ts < since else (o, h, l, cl))
    obs.append((price, price, price, price))
    cerrada = False
    for o, h, l, cl in obs:
        pos["peak"] = max(pos["peak"], h)
        if not pos["parcial"]:
            if l <= pos["stop"]:
                px = pos["stop"] if o >= pos["stop"] else o
                e, cerrada = vender(state, pos, 1.0, px, now, f"stop -{pos['stop_pct']:.1%} (plan previo)")
                ev.append(e); break
        else:
            trail = max(pos["peak"] * (1 - pos["trail_pct"]), pos["stop"])
            if l <= trail:
                px = trail if o >= trail else o
                e, cerrada = vender(state, pos, 1.0, px, now, f"trailing {pos['trail_pct']:.0%} desde pico {pos['peak']:.6g}")
                ev.append(e); break
        if not pos["parcial"] and h >= pos["tp1"]:
            e, _ = vender(state, pos, 0.5, pos["tp1"], now, f"parcial 50% en {pos['tp1']:.6g} (55% del objetivo)")
            ev.append(e)
            if e["lado"] == "VENTA PARCIAL":
                pos["parcial"] = True
                pos["stop"] = max(pos["stop"], _be_price(pos))
                if state.get("proteccion"):
                    pos["trail_pct"] = max(0.01, pos["trail_pct"] / 2)
        if pos["parcial"] and h >= pos["objetivo"]:
            e, cerrada = vender(state, pos, 1.0, pos["objetivo"], now, f"objetivo {pos['objetivo']:.6g} alcanzado")
            ev.append(e); break
        if ev and ev[-1]["lado"] == "FALLO_VENTA":
            break
    if cerrada or pos["qty"] <= pos["qty_initial"] * 1e-9:
        return ev, True
    if ev and ev[-1]["lado"] == "FALLO_VENTA":
        pos["last_price"] = price
        return ev, False
    pos["last_price"] = price
    edad = (now - opened).total_seconds() / 60
    chg = price / pos["entry_price"] - 1
    closes = [v[4] for v in velas[-40:]] if velas else []
    rsi = indicadores.rsi(closes) if len(closes) >= 16 else None
    razon = None
    if price <= pos["inval_px"] and not pos["parcial"]:
        razon = f"invalidación técnica: precio {price:.6g} <= {pos['inval_px']:.6g}"
    elif pos.get("max_min") and edad >= pos["max_min"]:
        razon = f"tiempo máximo {pos['max_min']} min (detección temprana): salida a mercado con ganancia/pérdida {chg:+.1%}"
    elif rsi is not None and chg >= 0.3 * (pos["objetivo"] / pos["entry_price"] - 1) and velas and velas[-1][4] < velas[-1][1] and rsi >= 82:
        razon = f"agotamiento: RSI {rsi:.0f} y vela roja con ganancia {chg:+.1%}"
    elif edad >= pos["horizonte_min"] and not pos["parcial"] and chg < 0.015:
        razon = f"time stop {pos['horizonte_min']} min sin avance ({chg:+.1%})"
    elif edad >= 2 * pos["horizonte_min"]:
        razon = f"time stop 2x ({2*pos['horizonte_min']} min)"
    elif edad >= 0.4 * pos["horizonte_min"] and chg < -0.6 * pos["stop_pct"] and not pos["parcial"] and not pos.get("max_min"):
        razon = f"corta perdedora ({chg:+.1%}, sin esperar recuperación)"
    if razon:
        e, cerrada = vender(state, pos, 1.0, price, now, razon)
        ev.append(e)
        return ev, cerrada
    # protección de ganancias (sin cerrar): agotamiento leve o capital protegido
    if rsi is not None and rsi >= 75 and chg > 0:
        pos["trail_pct"] = min(pos["trail_pct"], 0.02)
        if not pos["parcial"]:
            pos["stop"] = max(pos["stop"], _be_price(pos))
    if state.get("proteccion") and chg > 0 and not pos["parcial"]:
        pos["stop"] = max(pos["stop"], _be_price(pos))
    return ev, False
