"""Puente Tesorero <-> Ejecutor para Solana. Arma el ticket con la aprobación de cada rol y contabiliza el resultado
con las cifras que devuelve Jupiter (papel: cotización real; real: transacción confirmada on-chain)."""
from ejecutor.ajustes import guardian_aprueba  # noqa: E402
import time

import gobierno
import benchmark
from config import BASE_DECIMALES, LIMITES, SCALPING
import scalping
from ejecutor import jupiter, mesa, registro
from ejecutor.ajustes import SOL_MINT, advertencia_guardian, entrada_forzada_permitida, modo

RONDA = {"guardian": [], "candidatos": [], "decisiones": [], "alertas": [], "conexion": []}

COSTO_KEYS = ("comision_red_usd", "priority_fee_usd", "slippage_usd", "price_impact_usd", "apertura_cuenta_token_usd", "renta_recuperada_usd")


def ultima_entrada_ts(state):
    """Epoch de la última apertura de posición (0.0 si nunca). Usa state['ultima_entrada_ts'] y las fechas de apertura."""
    from datetime import datetime
    ts = [float(state.get("ultima_entrada_ts") or 0.0)]
    for p in list(state.get("open_positions") or []) + list(state.get("closed_positions") or [])[-20:]:
        try:
            ts.append(datetime.fromisoformat(p["opened_at"]).timestamp())
        except (KeyError, TypeError, ValueError):
            pass
    return max(ts)


PELIGRO_DURO = ("honeypot", "mint", "freeze", "sin_ventas")   # códigos de veto del Guardián que NUNCA se saltan


def peligro_duro(g):
    """Motivo (str) si el Guardián marca un peligro duro (honeypot, mint/freeze authority, sin ventas) o no hay datos de
    seguridad; None si no. Las entradas forzadas jamás se saltan esto."""
    if (g or {}).get("resultado") == "SIN_DATOS" or not g:
        return "sin datos de seguridad del Guardián (desconocido no es seguro)"
    for f in g.get("flags") or []:
        if f.get("sev") == "veto" and f.get("cod") in PELIGRO_DURO:
            return f.get("txt") or f.get("cod")
    return None


def forzada_debida(state, now):
    """(bool, motivo). ¿Toca abrir una entrada forzada ahora? Solo PAPEL, con cupo, sin STOP TOTAL/PAUSA y con >= N min
    desde la última apertura. Las demás reglas duras (tope $15, $5, equity stop $10) las aplica el Ejecutor al abrir."""
    from ejecutor.ajustes import pausa
    if not entrada_forzada_permitida():
        return False, "modo real: sin entradas forzadas"
    if state.get("stop_total"):
        return False, f"STOP TOTAL activo: {state['stop_total']}"
    if pausa() or state.get("pausa"):
        return False, "entradas en pausa"
    if len(state.get("open_positions") or []) >= LIMITES["max_posiciones"]:
        return False, f"sin cupo ({LIMITES['max_posiciones']} posiciones)"
    ult = ultima_entrada_ts(state)
    espera = SCALPING["entrada_forzada_cada_min"] * 60
    if ult and now.timestamp() - ult < espera:
        return False, f"última entrada hace {(now.timestamp() - ult) / 60:.1f} min (< {SCALPING['entrada_forzada_cada_min']})"
    return True, ""


def acumular_costos(state, dg, lado):
    """Costos acumulados POR SEPARADO (y totales de entrada y salida). No mezcla importes cotizados con recibidos."""
    ac = state.setdefault("costos_detalle", {k: 0.0 for k in COSTO_KEYS} | {"total_entrada_usd": 0.0, "total_salida_usd": 0.0})
    for k in COSTO_KEYS:
        ac[k] += dg.get(k, 0.0)
    ac["total_entrada_usd" if lado == "COMPRA" else "total_salida_usd"] += dg["total_usd"] - dg.get("renta_recuperada_usd", 0.0)


def registrar_operada(state, token, mint, categoria, lado, usd):
    ops = state.setdefault("operadas", {})
    o = ops.setdefault(mint, {"token": token, "categoria": categoria or "desconocida", "compras": 0, "ventas": 0, "comprado_usd": 0.0, "vendido_usd": 0.0})
    if lado == "compra":
        o["compras"] += 1; o["comprado_usd"] += usd
    else:
        o["ventas"] += 1; o["vendido_usd"] += usd


def conexion(donde, error):
    RONDA["conexion"].append(f"{donde}: {error}")
    registro.evento("error", donde=donde, error=str(error), tipo_error="conexion")


def alerta(tipo, texto):
    RONDA["alertas"].append(f"**{tipo}** — {texto}")
    registro.evento("alerta", tipo_alerta=tipo, texto=texto)


def _no(lado, motivo, **extra):
    return None, dict({"lado": lado, "costos": 0.0, "pnl": 0.0, "motivo": motivo}, **extra)


def abrir(state, P, c, plan, clase, size, cst, now, ronda, guard, inv, sector, narr, nota_sent, equity, forzada=False):
    forzada = bool(forzada) and entrada_forzada_permitida()   # forzada: SOLO en papel
    mint = c["contract"]
    contra, inval = gobierno.evidencia_en_contra(c, plan)
    score, desglose = gobierno.puntaje(c, plan)
    ver = guard.get("veredicto") or "REJECTED"
    try:
        info = jupiter.precio_usd([mint, SOL_MINT])
        px_jup, dec = info.get(mint, {}).get("usd"), info.get(mint, {}).get("decimales")
    except jupiter.ErrorJupiter as e:
        px_jup, dec = None, None
        conexion("precio_jupiter", e)
    base = dict(ronda=ronda, token=c["token"], mint=mint, estrategia=plan.get("estrategia"), puntaje=score, desglose=desglose,
                guardian=ver, guardian_resumen=guard.get("resumen"), evidencia_en_contra=contra, invalidacion=inval,
                tam_propuesto_usd=round(size, 4), precio_dex=c.get("price"), precio_jupiter=px_jup)
    motivos = gobierno.no_trade(c, plan, contra, inval, px_jup, forzada=forzada)
    if dec is None and not motivos:
        motivos.append("API: Jupiter sin decimales del token")
    if motivos:
        registro.evento("decision", **base, decision="NO TRADE", motivos=motivos)
        RONDA["decisiones"].append((c["token"], "NO TRADE", motivos[0]))
        return _no("NO_TRADE", "NO TRADE: " + "; ".join(motivos))
    if not forzada and (score < LIMITES["puntaje_min"] or not guardian_aprueba(ver)):
        mot = f"puntaje {score} (<{LIMITES['puntaje_min']})" if score < LIMITES["puntaje_min"] else f"Guardián {ver}"
        registro.evento("decision", **base, decision="NO ENTRA", motivos=[mot])
        RONDA["decisiones"].append((c["token"], "NO ENTRA", mot))
        return _no("NO_TRADE", f"no entra: {mot}")
    monto, rech, notas = gobierno.tesorero_revisar(state, size, ver, forzada=forzada)
    if rech:
        registro.evento("decision", **base, decision="TESORERO RECHAZA", motivos=[rech], notas_tesorero=notas)
        RONDA["decisiones"].append((c["token"], "TESORERO RECHAZA", rech))
        return _no("NO_TRADE", "Tesorero: " + rech)
    try:
        q = mesa.cotizar_compra(mint, monto, int(LIMITES["slippage_max_pct"] * 100))
    except jupiter.ErrorJupiter as e:
        conexion("cotizar_compra", e)
        registro.evento("decision", **base, decision="NO TRADE", motivos=[f"API: cotización falló: {e}"])
        return _no("NO_TRADE", f"NO TRADE: cotización Jupiter falló ({e})")
    # stop definido ANTES de comprar (estructura de velas de 1 min), aplicado sobre el precio de referencia de Jupiter
    stop = px_jup * (1 - plan["stop_pct"]) if plan.get("stop_pct") else plan["stop"]
    if forzada and plan.get("objetivo") and not plan["objetivo"] > px_jup:   # objetivo del plan sobre precio DEX; el Ejecutor exige stop < ref Jupiter < objetivo
        plan["objetivo"] = px_jup * (1 + max(plan.get("target_pct") or 0.0, SCALPING["margen_neto_min_pct"]))
    ticket = {"id": f"C-R{ronda}-{mint[:10]}", "token": c["token"], "mint": mint, "lado": "COMPRA", "monto_usd": monto,
              "monto_aprobado_usd": monto, "slippage_max_bps": int(LIMITES["slippage_max_pct"] * 100), "stop": stop,
              "objetivo": plan["objetivo"], "precio_ref": px_jup, "guardian": ver, "tesorero_ok": True, "puntaje": score, "forzada": forzada,
              "cotizacion": q}
    registro.evento("ticket", **{k: v for k, v in ticket.items() if k != "cotizacion"}, notas_tesorero=notas,
                    cotizacion={k: q.get(k) for k in ("inAmount", "outAmount", "otherAmountThreshold", "priceImpactPct", "slippageBps")})
    r = mesa.ejecutar(state, ticket, equity)
    if r["estado"] != "EJECUTADA":
        registro.evento("decision", **base, decision="EJECUTOR " + r["estado"], motivos=r.get("motivos"))
        RONDA["decisiones"].append((c["token"], r["estado"], (r.get("motivos") or ["?"])[0]))
        if r["estado"] in ("FALLIDA", "PENDIENTE"):
            alerta("ERROR DE EJECUCIÓN", f"compra {c['token']}: {r.get('motivos')}")
        return _no("NO_TRADE" if r["estado"] == "DEVUELTO" else "FALLO_ENTRADA", f"Ejecutor {r['estado']}: {r.get('motivos')}")
    acumular_costos(state, r["desglose"], "COMPRA")
    qty_raw = int(r["out_raw"])
    qty = qty_raw / 10 ** dec
    usd_in = r["in_raw"] / 10 ** BASE_DECIMALES
    fee_usd = r["costos_red"]["total_usd"]
    fill = usd_in / qty
    slip_out = min(0.10, r["price_impact_pct"] / 100 + 0.005)
    gas_out = (jupiter.FEE_BASE_LAMPORTS + r["costos_red"]["prioridad_lamports"]) / 1e9 * r["costos_red"]["sol_usd"]
    ev = guard.get("evidencia") or {}
    pos = {
        "id": f"solana:{mint}:{int(now.timestamp())}", "token": c["token"], "contract": mint, "chain": "solana", "pool": c["pool"],
        "sector": sector, "narrativa": narr, "estrategia": plan["estrategia"], "clase": clase, "establecida": False,
        "opened_at": now.isoformat(), "ronda_apertura": ronda, "entry_price": fill, "entry_fill": fill, "size_usd": usd_in,
        "cost_total": usd_in + fee_usd, "qty": qty, "qty_initial": qty, "stop": stop, "stop_pct": 1 - stop / px_jup,
        "objetivo": plan["objetivo"], "tp1": px_jup * (1 + 0.55 * plan["target_pct"]),
        "horizonte_min": plan["horizonte_min"], "peak": fill, "parcial": False,
        "riesgo_usd": usd_in * (1 - stop / px_jup) + fee_usd,
        "slip_in": r["price_impact_pct"] / 100, "slip_out": slip_out, "buy_tax": 0.0, "sell_tax": 0.0, "gas_in": fee_usd,
        "gas_out": gas_out, "riesgo_venta": bool(guard.get("riesgo_venta")), "realized_pnl": 0.0, "last_price": fill,
        "motivo": plan["motivo"], "temporalidad": plan["temporalidad"], "invalidacion": inval, "rr_plan": plan["rr"],
        "guardian": guard.get("resumen"), "investigador": inv.get("resumen"), "sentimiento": nota_sent,
        "last_check_ts": now.timestamp(), "fallos_venta": 0, "costos_pagados": fee_usd,
        # ---- ejecutor
        "ejec": True, "categoria": c.get("categoria") or "desconocida", "modo": r["modo"], "firma_compra": r.get("firma"), "qty_raw": qty_raw, "decimales": dec,
        "renta_ata_usd": r["costos_red"]["renta_ata_sol"] * r["costos_red"]["sol_usd"],
        "puntaje": score, "desglose": desglose, "veredicto": ver, "contra": contra,
        "guardian_flags": [f["cod"] for f in guard.get("flags") or []],
        # ---- scalping
        "scalping": True, "entrada_ref": px_jup, "max_hold_min": SCALPING["max_hold_min"], "inval_px": stop,
        "costos_previos": c.get("costos_scalp"),
        "objetivo_neto_pct": plan.get("objetivo_neto_pct"),
        "objetivo_neto_usd": round((usd_in + fee_usd) * (plan.get("objetivo_neto_pct") or 0.0), 6),
        "movimiento_esperado_pct": plan.get("esperado_pct"), "senales": c.get("senales_scalp"),
        "liq_entrada": c.get("liquidity"), "dev": ev.get("dev"), "dev_balance_entrada": ev.get("dev_balance"),
        "valor_pico": usd_in, "trail_on": False,
    }
    pos["advertencia_guardian"] = advertencia_guardian(guard)
    if forzada:
        pos["entrada_forzada"] = True
        pos["motivo"] = "entrada forzada (cada 5 min) — " + str(pos.get("motivo") or "")
    state["ultima_entrada_ts"] = now.timestamp()
    state["cash"] -= usd_in + fee_usd
    ac = state.setdefault("costos", {"gas": 0.0, "slippage": 0.0, "impuestos": 0.0})
    ac["gas"] += fee_usd
    state["open_positions"].append(pos)
    registro.evento("decision", **base, decision="COMPRA" + (" (entrada forzada cada 5 min)" if forzada else ""), monto_usd=usd_in, qty_raw=qty_raw, fill_usd=fill, costos_usd=fee_usd,
                    modo=r["modo"], firma=r.get("firma"), monto_cotizado_out_raw=r["cotizado_out_raw"],
                    monto_recibido_out_raw=r["recibido_out_raw"], desglose_costos=r["desglose"])
    RONDA["decisiones"].append((c["token"], f"COMPRA ${usd_in:.2f} ({r['modo']})" + (" · entrada forzada (cada 5 min)" if forzada else ""), f"puntaje {score}"))
    registrar_operada(state, c["token"], mint, c.get("categoria"), "compra", usd_in)
    RONDA["alertas"].append(f"**COMPRA EJECUTADA ({r['modo']}){' · ENTRADA FORZADA (cada 5 min)' if forzada else ''}** — {c['token']} `{mint}` · ${usd_in:.2f} USDC · "
                            f"{qty:.6f} tokens · costos ${fee_usd:.4f} · puntaje {score} · Guardián {ver} · categoría {c.get('categoria', 'desconocida')}")
    try:
        benchmark.abrir_aleatoria(pos, RONDA["candidatos"], usd_in)
    except Exception as e:
        registro.evento("error", donde="benchmark", error=f"{type(e).__name__}: {e}")
    return pos, None


def vender(state, pos, frac, px, now, motivo, equity):
    if pos.get("atascada") and pos.get("ultimo_intento_ts", 0) > time.time() - 1800:
        return {"lado": "FALLO_VENTA", "pos": pos, "precio": px, "size": 0.0, "pnl": 0.0, "costos": 0.0,
                "motivo": f"posición ATASCADA (último intento hace <30 min). Intención: {motivo}"}, False
    qty_raw = pos["qty_raw"] if frac >= 0.999 else int(pos["qty_raw"] * frac)
    t = {"id": f"V-R{state.get('rounds', 0)}-{pos['id'].split(':')[-1]}-{pos['contract'][:10]}-{int(frac * 100)}", "token": pos["token"], "mint": pos["contract"], "lado": "VENTA",
         "qty_raw": qty_raw, "slippage_max_bps": int(LIMITES["slippage_max_pct"] * 100), "stop": pos["stop"],
         "objetivo": pos["objetivo"], "guardian": pos.get("veredicto"), "tesorero_ok": True, "motivo": motivo}
    r = mesa.vender_con_reintentos(state, t, equity)
    pos["ultimo_intento_ts"] = time.time()
    if r["estado"] != "EJECUTADA":
        pos["fallos_venta"] = pos.get("fallos_venta", 0) + 1
        if r["estado"] == "ATASCADA":
            pos["atascada"] = True
            alerta("POSICIÓN ATASCADA", f"{pos['token']} ({pos['contract']}): no se pudo vender tras 3 intentos (3%/6%/10%). {r.get('motivos')}")
        elif r["estado"] in ("FALLIDA", "PENDIENTE"):
            alerta("ERROR DE VENTA", f"{pos['token']}: {r.get('motivos')}")
        return {"lado": "FALLO_VENTA", "pos": pos, "precio": px, "size": 0.0, "pnl": 0.0, "costos": 0.0,
                "motivo": f"venta {r['estado']}: {r.get('motivos')}. Intención: {motivo}"}, False
    pos.pop("atascada", None)
    dg = r["desglose"]
    bruto = r["out_raw"] / 10 ** BASE_DECIMALES
    fee = r["costos_red"]["total_usd"]
    q = r["in_raw"] / 10 ** pos["decimales"]
    cerrada = qty_raw >= pos["qty_raw"]
    reembolso = 0.0
    if cerrada:
        reembolso = pos.get("renta_ata_usd", 0.0)     # closeAccount (destino = misma wallet) recupera la renta
        if pos.get("modo") == "real":
            try:
                firma, ub = jupiter.cerrar_cuenta_vacia(mesa.wallet_pubkey(), pos["contract"])
                est, _ = jupiter.confirmar(firma, ub)
                registro.evento("cierre_cuenta", token=pos["token"], firma=firma, estado=est)
                if est != "confirmada":
                    reembolso = 0.0
            except Exception as e:
                reembolso = 0.0
                registro.evento("error", donde="cerrar_cuenta_vacia", token=pos["token"], error=str(e))
        extra = jupiter.FEE_BASE_LAMPORTS / 1e9 * r["costos_red"]["sol_usd"]     # comisión de la tx closeAccount
        fee += extra
        dg["comision_red_usd"] += extra
        dg["total_usd"] += extra
    dg["renta_recuperada_usd"] = reembolso
    acumular_costos(state, dg, "VENTA")
    ingreso = bruto - fee + reembolso
    frac_real = qty_raw / pos["qty_raw"]
    parte = pos["cost_total"] * (pos["qty"] * frac_real) / pos["qty_initial"]
    pnl = ingreso - parte
    state["cash"] += ingreso
    pos["qty"] -= pos["qty"] * frac_real
    pos["qty_raw"] -= qty_raw
    pos["realized_pnl"] += pnl
    pos["costos_pagados"] += fee
    state.setdefault("costos", {"gas": 0.0, "slippage": 0.0, "impuestos": 0.0})["gas"] += fee
    d = mesa.cuadre_del_dia(state)
    d["realizado_usd"] += pnl
    pxv = bruto / q if q else px
    registro.evento("salida", token=pos["token"], motivo=motivo, modo=r["modo"], firma=r.get("firma"), intento=r.get("intento"),
                    slippage_bps=r.get("slippage_bps"), usdc_recibido=bruto, monto_cotizado_out_raw=r.get("cotizado_out_raw"),
                    monto_recibido_out_raw=r.get("recibido_out_raw"), desglose_costos=dg, costos_usd=fee, renta_recuperada_usd=reembolso,
                    pnl_neto_usd=pnl, cerrada=cerrada)
    registrar_operada(state, pos["token"], pos["contract"], pos.get("categoria"), "venta", bruto)
    RONDA["alertas"].append(f"**{'VENTA EJECUTADA' if cerrada else 'VENTA PARCIAL EJECUTADA'} ({r['modo']})** — {pos['token']} `{pos['contract']}` · "
                            f"recibido neto ${ingreso:.4f} · P&L neto ${pnl:+.4f} · motivo: {motivo}")
    if cerrada:
        pos["qty"] = 0.0
        pos["ingreso_neto_usd"] = round(ingreso, 6)
        state["ultimo_ingreso_neto_usd"] = round(ingreso, 6)   # interés compuesto: tamaño de la próxima entrada (papel)
        if pos["realized_pnl"] < 0:
            registro.leccion(pos, motivo, pos["realized_pnl"])
        if "stop" in motivo.lower() or "rug" in motivo.lower():
            alerta("STOP", f"{pos['token']}: {motivo} · P&L neto ${pos['realized_pnl']:+.3f}")
        try:
            benchmark.cerrar_aleatoria(pos)
        except Exception as e:
            registro.evento("error", donde="benchmark", error=f"{type(e).__name__}: {e}")
    return {"lado": "VENTA" if cerrada else "VENTA PARCIAL", "pos": pos, "precio": pxv, "size": ingreso, "pnl": pnl,
            "costos": fee, "motivo": motivo}, cerrada
