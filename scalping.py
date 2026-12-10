"""Mesa CEO v2 — SCALPING Solana (especificación definitiva de Fabian, 2026-12-09).
Tenencias de 1 a 5 minutos. Señales de entrada con velas de 1 min (GeckoTerminal) + actividad de compras (DEX) +
ruta real de salida (cotización de venta de Jupiter). Costos antes de comprar con cotizaciones REALES de Jupiter
(ida y vuelta) + comisiones de red/prioridad + renta de cuenta de token. Salidas: objetivo NETO tras costos, stop
definido antes de comprar, invalidación técnica, caída fuerte de liquidez / riesgo de seguridad, máximo 5 min."""
import time
from datetime import datetime

import datos
from config import BASE_DECIMALES, BASE_MINT, CHAINS, SCALPING
from ejecutor import jupiter, mesa
from ejecutor.ajustes import solo_ganancia

EST = "scalping_1m"


# ------------------------------------------------------------------ velas
def velas_1m(c, ahora=None, limite=60):
    ahora = ahora or time.time()
    net = CHAINS[c["chain"]][0]
    v = datos.gt_ohlcv(net, c["pool"], "minute", 1, limite)
    return sorted([k for k in v if k[0] + 60 <= ahora])


def analizar_1m(m1):
    """Indicadores de las velas de 1 min cerradas. None si hay menos de SCALPING['min_velas_1m']."""
    n = len(m1)
    if n < SCALPING["min_velas_1m"]:
        return None
    cl = [k[4] for k in m1]
    vol = [k[5] for k in m1]
    ult = cl[-1]
    v_rec = sum(vol[-3:]) / 3
    prev = vol[-13:-3] if n >= 13 else vol[:-3]
    v_prev = (sum(prev) / len(prev)) if prev else 0.0
    verdes = sum(1 for k in m1[-3:] if k[4] > k[1])
    max_prev = max(k[2] for k in m1[-11:-1]) if n >= 2 else ult
    rng = [(k[2] - k[3]) / k[4] for k in m1[-10:] if k[4] > 0]
    rango = sum(rng) / len(rng) if rng else 0.0
    base5 = cl[-6] if n >= 6 else cl[0]
    return {
        "n": n, "ult": ult,
        "vol_ratio": (v_rec / v_prev) if v_prev > 0 else (99.0 if v_rec > 0 else 0.0),
        "ret_3m": ult / cl[-4] - 1 if n >= 4 and cl[-4] > 0 else 0.0,
        "ret_5m": ult / base5 - 1 if base5 > 0 else 0.0,
        "verdes_3": verdes,
        "ruptura": ult >= max_prev,
        "max_prev": max_prev,
        "min_5": min(k[3] for k in m1[-5:]),
        "rango_1m": rango,
    }


# ------------------------------------------------------------------ costos reales (cotizaciones Jupiter ida y vuelta)
def _sol_usd():
    try:
        return mesa._precio_sol() or 0.0
    except Exception:
        return 0.0


def costos_ida_vuelta(mint, monto_usd, sol_usd=None):
    """Cotiza compra USDC->token y la venta inmediata token->USDC. Devuelve dict o None si no hay ruta de salida.
    Incluye: comisiones de red (base) x2, priority fee x2 (tope configurado), renta de cuenta de token (se recupera al
    cerrarla; se informa aparte). El price impact y la comisión del pool ya están dentro de las cotizaciones."""
    sol_usd = _sol_usd() if sol_usd is None else sol_usd
    bps = int(SCALPING["slippage_entrada_pct"] * 100)
    qc = mesa.cotizar_compra(mint, monto_usd, bps)
    qty_raw = int(qc["outAmount"])
    if qty_raw <= 0:
        return None
    try:
        qv = mesa.cotizar_venta(mint, qty_raw, bps)
    except jupiter.ErrorJupiter:
        return None
    usdc_in = int(qc["inAmount"]) / 10 ** BASE_DECIMALES
    usdc_back = int(qv["outAmount"]) / 10 ** BASE_DECIMALES
    base = jupiter.FEE_BASE_LAMPORTS / 1e9 * sol_usd
    prio = jupiter.PRIORIDAD_MAX_LAMPORTS / 1e9 * sol_usd
    renta = jupiter.RENTA_ATA_SOL * sol_usd
    mercado = max(0.0, usdc_in - usdc_back)          # impacto + comisión del pool + spread de ruta (cotizaciones reales)
    red = 2 * (base + prio)
    total = mercado + red
    return {"qc": qc, "qv": qv, "qty_raw": qty_raw, "usdc_in": usdc_in, "usdc_back_inmediato": usdc_back,
            "costo_mercado_usd": mercado, "comision_red_usd": 2 * base, "priority_fee_usd": 2 * prio,
            "renta_cuenta_token_usd": renta, "costos_totales_usd": total,
            "costos_totales_pct": total / usdc_in if usdc_in else 1.0,
            "impacto_compra_pct": float(qc.get("priceImpactPct") or 0) * 100,
            "impacto_venta_pct": float(qv.get("priceImpactPct") or 0) * 100, "sol_usd": sol_usd}


# ------------------------------------------------------------------ señal de entrada
def evaluar(c, monto_usd, ahora=None, sol_usd=None, forzada=False):
    """Evalúa un candidato ya aprobado por el Guardián (CLEARED). Devuelve dict con ok, motivos, plan, costos, indicadores.
    forzada=True (solo papel, entrada forzada cada 5 min): los filtros de señal NO bloquean (quedan en r['filtros_ignorados']);
    siguen siendo obligatorios: liquidez mínima forzada, precio válido y cotización REAL de Jupiter de compra y venta."""
    r = {"ok": False, "motivos": [], "senales": {}, "plan": None, "costos": None, "ind": None, "filtros_ignorados": []}
    mot = r["motivos"]
    liq = float(c.get("liquidity") or 0)
    liq_min = SCALPING["liquidez_min_forzada_usd"] if forzada else SCALPING["liquidez_min_usd"]
    if liq < liq_min:
        mot.append(f"liquidez ${liq:,.0f} < ${liq_min:,}")
    try:
        m1 = velas_1m(c, ahora)
    except Exception as e:
        m1 = []
        mot.append(f"velas 1m no disponibles ({type(e).__name__})")
    ind = analizar_1m(m1)
    if ind is None and forzada:
        try:
            px0 = float(c.get("price") or 0)
        except (TypeError, ValueError):
            px0 = 0.0
        if px0 > 0:   # sin velas suficientes: indicadores neutros construidos solo con el precio real del candidato
            ind = {"n": 0, "ult": px0, "vol_ratio": 0.0, "ret_3m": 0.0, "ret_5m": 0.0, "verdes_3": 0, "ruptura": False,
                   "max_prev": px0, "min_5": px0 * (1 - SCALPING["stop_min_pct"]), "rango_1m": 0.003, "sintetico": True}
            r["filtros_ignorados"].append("menos de 5 velas de 1 min (indicadores neutros)")
            r["filtros_ignorados"] += [m for m in mot if m.startswith("velas 1m no disponibles")]
            mot[:] = [m for m in mot if not m.startswith("velas 1m no disponibles")]
    r["ind"] = ind
    if ind is None:
        mot.append(f"menos de {SCALPING['min_velas_1m']} velas de 1 min")
        return r
    s = r["senales"]
    s["volumen_creciente"] = ind["vol_ratio"] >= SCALPING["vol_ratio_min"]
    s["momentum_favorable"] = ind["ret_3m"] > 0
    b5, v5 = (c.get("buys") or {}).get("m5", 0) or 0, (c.get("sells") or {}).get("m5", 0) or 0
    s["compras_verificables"] = b5 >= SCALPING["compras_m5_min"] and b5 >= v5
    s["estructura_favorable"] = ind["verdes_3"] >= 1 and (ind["ruptura"] or ind["ret_5m"] > -0.01)
    n_motivos_duros = len(mot)   # lo anterior (liquidez, velas) es duro; lo siguiente son filtros de señal
    extendido = ind["ret_5m"] > SCALPING["extension_max_5m"]
    for k, txt in (("volumen_creciente", f"volumen 1m no creciente (x{ind['vol_ratio']:.2f})"),
                   ("momentum_favorable", f"momentum 3 min {ind['ret_3m']:+.2%} no favorable"),
                   ("compras_verificables", f"compras m5 {b5} vs ventas {v5}: actividad compradora no verificable"),
                   ("estructura_favorable", "estructura 1m no favorable")):
        if not s[k] and sum(1 for kk in ("volumen_creciente", "momentum_favorable", "compras_verificables",
                                         "estructura_favorable") if s[kk]) < SCALPING["senales_min"]:
            mot.append(txt)
    if extendido:
        mot.append(f"ya subió {ind['ret_5m']:+.1%} en 5 min: entrada tardía (no comprar solo porque sube)")
    # stop definido ANTES de comprar: mínimo de las últimas 5 velas de 1 min, acotado [stop_min, stop_max]
    px = ind["ult"]
    stop_pct = (1 - ind["min_5"] / px) if px > 0 else SCALPING["stop_max_pct"]
    stop_pct = min(max(stop_pct, SCALPING["stop_min_pct"]), SCALPING["stop_max_pct"])
    # movimiento restante esperado: hasta la resistencia previa (máximo de las 10 velas anteriores); si ya rompió,
    # la mediana del rango de 1 min x factor (proyección conservadora, no una promesa)
    if ind["ruptura"]:
        esperado = max(0.0, ind["rango_1m"] * SCALPING["factor_ruptura"])
        base_esp = "ruptura: rango medio 1m x%.1f" % SCALPING["factor_ruptura"]
    else:
        esperado = max(0.0, ind["max_prev"] / px - 1) if px > 0 else 0.0
        base_esp = "hasta resistencia previa (máx 10 velas)"
    esperado = min(esperado, SCALPING["esperado_max_pct"])
    if forzada:   # filtros de señal (señales, extensión): se registran pero no bloquean
        r["filtros_ignorados"] += mot[n_motivos_duros:]
        del mot[n_motivos_duros:]
    try:
        cst = costos_ida_vuelta(c["contract"], monto_usd, sol_usd)
    except jupiter.ErrorJupiter as e:
        cst = None
        mot.append(f"cotización Jupiter falló ({e})")
    r["costos"] = cst
    if cst is None:
        if not any("Jupiter" in m for m in mot):
            mot.append("sin ruta real de salida (Jupiter no cotiza la venta)")
        s["ruta_salida"] = False
        return r
    s["ruta_salida"] = True
    costo_pct = cst["costos_totales_pct"]
    neto_esperado = esperado - costo_pct
    s["movimiento_cubre_costos"] = neto_esperado >= SCALPING["margen_neto_min_pct"]
    if not s["movimiento_cubre_costos"] and forzada:
        r["filtros_ignorados"].append(f"movimiento esperado {esperado:.2%} no supera costos {costo_pct:.2%}")
    elif not s["movimiento_cubre_costos"]:
        mot.append(f"movimiento restante esperado {esperado:.2%} ({base_esp}) no supera costos {costo_pct:.2%} "
                   f"+ margen {SCALPING['margen_neto_min_pct']:.2%}")
    objetivo_bruto_pct = costo_pct + max(neto_esperado, SCALPING["margen_neto_min_pct"])
    r["plan"] = {
        "estrategia": EST, "entrada": px, "stop": px * (1 - stop_pct), "stop_pct": stop_pct,
        "objetivo": px * (1 + objetivo_bruto_pct), "target_pct": objetivo_bruto_pct,
        "objetivo_neto_pct": max(neto_esperado, SCALPING["margen_neto_min_pct"]),
        "esperado_pct": esperado, "base_esperado": base_esp, "costo_pct": costo_pct,
        "invalidacion_px": px * (1 - stop_pct),
        "invalidacion": f"cierre de vela de 1 min bajo {px * (1 - stop_pct):.6g} (mínimo de las últimas 5 velas de 1 min)",
        "rr": objetivo_bruto_pct / stop_pct if stop_pct else 0.0, "horizonte_min": SCALPING["max_hold_min"],
        "temporalidad": f"scalping 1m · máximo {SCALPING['max_hold_min']} min",
        "score": round(10 * sum(1 for v in s.values() if v) / max(1, len(s)), 2),
        "motivo": "scalping: " + ", ".join(k for k, v in s.items() if v), "atr_pct": max(ind["rango_1m"], 0.003),
        "rsi": None, "alternativas": [],
    }
    r["ok"] = not mot
    return r


# ------------------------------------------------------------------ salidas
def edad_min(pos, now):
    return (now - datetime.fromisoformat(pos["opened_at"])).total_seconds() / 60


def revisar_salida(pos, now, valor_venta, fee_salida_usd, precio_1m_cierre=None, liquidez_actual=None):
    """Decide si cerrar. valor_venta = USDC de la cotización REAL de venta de Jupiter (incluye impacto).
    Devuelve (motivo|None, pnl_neto_usd|None)."""
    edad = edad_min(pos, now)
    if valor_venta is None:
        if solo_ganancia() and edad >= SCALPING["max_hold_min"]:
            pos["esperando_positivo"] = True
        return None, None     # sin ruta ejecutable: no se registra venta
    neto = valor_venta - fee_salida_usd + pos.get("renta_ata_usd", 0.0)
    pnl = neto - pos["cost_total"]
    pnl_pct = pnl / pos["cost_total"] if pos["cost_total"] else 0.0
    pos["valor_actual"], pos["pnl_pct"], pos["pnl_neto_usd"] = valor_venta, pnl_pct, pnl
    if pnl >= pos.get("objetivo_neto_usd", float("inf")) and pnl > 0:
        pos.pop("esperando_positivo", None)
        return f"objetivo neto alcanzado: P&L neto ${pnl:+.4f} >= objetivo neto ${pos['objetivo_neto_usd']:.4f}", pnl
    if solo_ganancia():
        # Papel: nunca se cierra en pérdida (sin stop ni salida por tiempo en pérdida).
        if pnl > 0 and edad >= SCALPING["max_hold_min"]:
            pos.pop("esperando_positivo", None)
            return f"tiempo máximo {SCALPING['max_hold_min']} min ({edad:.1f} min) con P&L neto positivo ${pnl:+.4f}: cierre", pnl
        if edad >= SCALPING["max_hold_min"]:
            pos["esperando_positivo"] = True
        return None, pnl
    if pos.get("stop") and precio_1m_cierre is not None and precio_1m_cierre <= pos["stop"]:
        return f"stop pre-compra: precio ejecutable {precio_1m_cierre:.6g} <= stop {pos['stop']:.6g}", pnl
    if pnl_pct <= -pos.get("stop_pct", SCALPING["stop_max_pct"]):
        return f"stop pre-compra -{pos.get('stop_pct', 0):.1%}: P&L neto {pnl_pct:+.2%}", pnl
    if pos.get("inval_px") and precio_1m_cierre is not None and precio_1m_cierre < pos["inval_px"]:
        return f"invalidación técnica: cierre 1m {precio_1m_cierre:.6g} < {pos['inval_px']:.6g}", pnl
    if liquidez_actual is not None and pos.get("liq_entrada"):
        caida = 1 - liquidez_actual / pos["liq_entrada"]
        if caida >= SCALPING["caida_liquidez_pct"] / 100:
            return f"RUG: liquidez cayó {caida:.0%} (${pos['liq_entrada']:,.0f} -> ${liquidez_actual:,.0f})", pnl
    if edad >= SCALPING["max_hold_min"]:
        return f"tiempo máximo {SCALPING['max_hold_min']} min ({edad:.1f} min desde la entrada): cierre", pnl
    return None, pnl
