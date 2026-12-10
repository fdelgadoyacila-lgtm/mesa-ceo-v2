"""El Ejecutor: NO decide. Verifica el ticket y los límites duros; si algo falta o cambió, lo DEVUELVE sin reintentar.
Nunca envía una orden nueva mientras la anterior no tenga estado on-chain confirmado."""
from ejecutor.ajustes import guardian_aprueba  # noqa: E402
import time
from datetime import datetime, timezone

from config import BASE_DECIMALES, BASE_MINT, LIMA, LIMITES
from . import jupiter, registro, rpc
from .ajustes import SOL_MINT, entrada_forzada_permitida, modo, pausa, perdida_diaria_aplica, wallet_pubkey

VIGENCIA_COTIZACION_S = 30
CAMPOS = ("id", "token", "mint", "lado", "slippage_max_bps", "stop", "objetivo", "guardian", "tesorero_ok")


def _hoy():
    return datetime.now(timezone.utc).astimezone(LIMA).date().isoformat()


def cuadre_del_dia(state):
    d = state.setdefault("ejecutor", {})
    if d.get("dia") != _hoy():
        d.update(dia=_hoy(), operaciones=0, realizado_usd=0.0, comisiones_usd=0.0, fallidas=0)
    return d


def _devolver(ticket, motivos):
    registro.evento("ticket_devuelto", ticket=ticket.get("id"), token=ticket.get("token"), lado=ticket.get("lado"), motivos=motivos)
    return {"estado": "DEVUELTO", "motivos": motivos}


def verificar_ticket(t):
    m = [f"falta campo '{k}'" for k in CAMPOS if t.get(k) in (None, "")]
    if t.get("lado") not in ("COMPRA", "VENTA"):
        m.append(f"lado inválido {t.get('lado')}")
    if (t.get("slippage_max_bps") or 0) > LIMITES["slippage_max_pct"] * 100 and t.get("lado") == "COMPRA":
        m.append(f"slippage {t.get('slippage_max_bps')} bps > máximo {LIMITES['slippage_max_pct']}%")
    if t.get("lado") == "COMPRA":
        forzada = bool(t.get("forzada")) and entrada_forzada_permitida()   # entrada forzada: SOLO papel
        if not forzada and not guardian_aprueba(t.get("guardian")):
            m.append(f"Guardián no aprobó (veredicto {t.get('guardian')})")
        if not t.get("tesorero_ok"):
            m.append("Tesorero no aprobó")
        if not t.get("monto_usd") or t["monto_usd"] <= 0:
            m.append("monto inválido")
        tope_op = float("inf") if modo() == "papel" else LIMITES["max_por_operacion_usd"]   # papel: interés compuesto
        if t["monto_usd"] > min(tope_op, t.get("monto_aprobado_usd") or 0) + 1e-9:
            m.append(f"monto ${t['monto_usd']:.2f} > aprobado/límite")
        if not forzada and (t.get("puntaje") or 0) < LIMITES["puntaje_min"]:
            m.append(f"puntaje {t.get('puntaje')} < {LIMITES['puntaje_min']}")
        if not t.get("precio_ref"):
            m.append("falta precio de referencia")
        elif t.get("stop") and t.get("objetivo") and not t["stop"] < t["precio_ref"] < t["objetivo"]:
            m.append("stop/objetivo incoherentes con el precio")
    elif not t.get("qty_raw"):
        m.append("venta sin cantidad")
    return m


def limites(state, t, equity_usd):
    """Límites duros. Devuelve lista de bloqueos (vacía = permitido)."""
    b = []
    d = cuadre_del_dia(state)
    if pausa() and t["lado"] == "COMPRA":
        b.append("kill switch PAUSA activo: sin nuevas entradas")
    if state.get("orden_pendiente"):
        b.append(f"orden previa {state['orden_pendiente'].get('firma')} sin estado on-chain confirmado: no se envía otra")
    if t["lado"] == "VENTA":
        return b                                       # salir siempre está permitido (PAUSA y STOP TOTAL solo frenan entradas)
    if state.get("stop_total"):
        b.append(f"STOP TOTAL activo ({state['stop_total']}): requiere autorización de Fabian")
    if equity_usd <= LIMITES["capital_pausa_usd"]:
        state["stop_total"] = f"patrimonio ${equity_usd:.2f} <= ${LIMITES['capital_pausa_usd']:.0f}"
        b.append("STOP TOTAL: " + state["stop_total"])
    if state.get("reserva_error") or state.get("reserva_usd") is None:
        b.append(f"reserva de SOL no válida: {state.get('reserva_error') or 'no calculada'}")
    if perdida_diaria_aplica() and (d["realizado_usd"] <= -LIMITES["perdida_diaria_max_usd"] or state.get("perdida_dia_usd", 0) <= -LIMITES["perdida_diaria_max_usd"]):
        b.append(f"pérdida diaria >= ${LIMITES['perdida_diaria_max_usd']:.0f}: mesa bloqueada hasta mañana")
    if LIMITES.get("max_operaciones_dia") and d["operaciones"] >= LIMITES["max_operaciones_dia"]:
        b.append(f"máximo {LIMITES['max_operaciones_dia']} operaciones/día alcanzado")
    abiertas = [p for p in state.get("open_positions", []) if p.get("ejec")]
    if len(abiertas) >= LIMITES["max_posiciones"]:
        b.append(f"máximo {LIMITES['max_posiciones']} posiciones")
    if any((p.get("contract") or "").lower() == (t.get("mint") or "").lower() for p in state.get("open_positions", [])):
        b.append("ya hay una posición abierta en este activo (no se recompra)")
    expo = sum(p.get("cost_total", 0) for p in abiertas)
    res = state.get("reserva_usd") or 0.0
    if expo + t["monto_usd"] + res > LIMITES["capital_max_usd"] + 1e-9:
        b.append(f"capital: exposición ${expo:.2f} + ${t['monto_usd']:.2f} + reserva SOL ${res:.2f} > ${LIMITES['capital_max_usd']:.0f}")
    if t["monto_usd"] > state.get("cash", 0.0) + 1e-9:
        b.append(f"USDC disponible ${state.get('cash', 0.0):.2f} < monto ${t['monto_usd']:.2f}")
    if modo() == "real":
        b += _limites_wallet(t)
    return b


def _limites_wallet(t):
    """Modo real: saldo REAL de la wallet. Si vale > $15 (+10%) se niega: probablemente no es la wallet de la mesa."""
    pk = wallet_pubkey()
    if not pk:
        return ["modo real sin WALLET_PUBKEY"]
    try:
        sol = rpc.saldo_sol(pk)
        toks = rpc.tokens_de(pk)
        px = jupiter.precio_usd([SOL_MINT] + list(toks)[:40])
    except Exception as e:
        return [f"no se pudo leer el saldo real ({e}); NO TRADE"]
    total = sol * (px.get(SOL_MINT, {}).get("usd") or 0)
    for m, (raw, dec) in toks.items():
        total += raw / 10 ** dec * (px.get(m, {}).get("usd") or 0)
    usdc = toks.get(BASE_MINT, (0, BASE_DECIMALES))[0] / 10 ** BASE_DECIMALES
    b = []
    if total > LIMITES["capital_max_usd"] * 1.10:
        b.append(f"la wallet vale ${total:.2f} > ${LIMITES['capital_max_usd']:.0f}: ¿es la wallet principal? no se opera")
    if sol < LIMITES["reserva_sol"]:
        b.append(f"SOL {sol:.4f} < reserva {LIMITES['reserva_sol']} para comisiones")
    if usdc < t["monto_usd"]:
        b.append(f"USDC disponible ${usdc:.2f} < monto ${t['monto_usd']:.2f}")
    return b


def cotizar_compra(mint, monto_usd, slippage_bps):
    return jupiter.cotizar(BASE_MINT, mint, int(round(monto_usd * 10 ** BASE_DECIMALES)), slippage_bps)


def cotizar_venta(mint, qty_raw, slippage_bps):
    return jupiter.cotizar(mint, BASE_MINT, int(qty_raw), slippage_bps)


def _cotizacion_ok(t):
    q = t.get("cotizacion")
    if not q:
        return ["sin cotización"]
    m = []
    if time.time() - q["_ts"] > VIGENCIA_COTIZACION_S:
        m.append(f"cotización vencida ({time.time() - q['_ts']:.0f}s > {VIGENCIA_COTIZACION_S}s)")
    ent, sal = (BASE_MINT, t["mint"]) if t["lado"] == "COMPRA" else (t["mint"], BASE_MINT)
    if q["inputMint"] != ent or q["outputMint"] != sal:
        m.append("la cotización no corresponde al token/lado del ticket")
    esperado = int(round(t["monto_usd"] * 10 ** BASE_DECIMALES)) if t["lado"] == "COMPRA" else int(t["qty_raw"])
    if int(q["inAmount"]) != esperado:
        m.append("el monto de la cotización cambió")
    if float(q.get("priceImpactPct") or 0) * 100 > LIMITES["slippage_max_pct"] and t["lado"] == "COMPRA":
        m.append(f"price impact {float(q['priceImpactPct'])*100:.2f}% > {LIMITES['slippage_max_pct']}%")
    if int(q["slippageBps"]) > int(t["slippage_max_bps"]):
        m.append("slippage de la cotización > máximo del ticket")
    return m


PERSISTIR = [None]      # ronda.py registra aquí una función que guarda el estado (escritura atómica) tras enviar/confirmar órdenes


def _persistir():
    if PERSISTIR[0]:
        PERSISTIR[0]()


def _ordenes(state):
    return state.setdefault("ordenes", {})


def desglose(q, sw, lado, crea_ata, sol_usd, notional_usd, fee_real_lamports=None, recibido_raw=None):
    """Costos por separado. Los importes de la cotización NO son lo recibido: 'recibido' solo existe en modo real."""
    sol = sol_usd or 0.0
    base_l = jupiter.FEE_BASE_LAMPORTS
    prio_l = int(sw.get("prioritizationFeeLamports") or 0)
    if fee_real_lamports is not None:
        prio_l = max(0, fee_real_lamports - base_l)
    impacto = float(q.get("priceImpactPct") or 0) * notional_usd
    slip = 0.0
    if recibido_raw is not None and int(q["outAmount"]) > 0:
        slip = max(0.0, 1 - recibido_raw / int(q["outAmount"])) * notional_usd
    d = {"comision_red_usd": base_l / 1e9 * sol, "priority_fee_usd": prio_l / 1e9 * sol, "slippage_usd": slip,
         "price_impact_usd": impacto, "apertura_cuenta_token_usd": jupiter.RENTA_ATA_SOL * sol if crea_ata else 0.0,
         "renta_recuperada_usd": 0.0, "slippage_real_medido": recibido_raw is not None}
    d["total_usd"] = sum(d[k] for k in ("comision_red_usd", "priority_fee_usd", "slippage_usd", "price_impact_usd", "apertura_cuenta_token_usd"))
    d["lado"] = lado
    return d


def recuperar(state):
    """Recuperación tras un fallo: reconcilia la orden pendiente con el estado on-chain. Devuelve texto o None."""
    op = state.get("orden_pendiente")
    if not op:
        return None
    try:
        est, err = jupiter.estado_firma(op["firma"])
    except Exception as e:
        registro.evento("error", donde="recuperar", error=str(e))
        return f"orden pendiente {op['firma']}: no se pudo consultar ({e}); se mantiene el bloqueo"
    o = _ordenes(state).setdefault(op["ticket"], {})
    if est == "confirmada":
        o["estado"] = "EJECUTADA"; state["orden_pendiente"] = None
        state.setdefault("requiere_conciliar", []).append(op)
    elif est == "fallida":
        o["estado"] = "FALLIDA"; state["orden_pendiente"] = None
    elif est == "desconocida":
        ub = op.get("ultimo_bloque")
        try:
            vencida = ub and rpc.llamar("getBlockHeight", [{"commitment": "confirmed"}]) > ub
        except Exception:
            vencida = False
        if vencida:
            o["estado"] = "EXPIRADA"; state["orden_pendiente"] = None
    registro.evento("recuperacion", orden=op, estado_onchain=est)
    return f"orden pendiente {op['firma']} reconciliada: {est}"


def estado_posicion_onchain(pos, qty_raw):
    """Consulta on-chain si la posición sigue abierta. ('abierta'|'cerrada'|'simulada'|'desconocida', saldo_raw)."""
    if modo() != "real":
        return "simulada", None        # papel: la posición vive solo en el estado; no hay saldo on-chain
    pk = wallet_pubkey()
    try:
        bal = rpc.tokens_de(pk).get(pos["contract"], (0, 0))[0]
    except Exception as e:
        registro.evento("error", donde="estado_posicion_onchain", token=pos.get("token"), error=str(e))
        return "desconocida", None
    return ("abierta" if bal >= qty_raw * 0.999 else "cerrada" if bal == 0 else "parcial"), bal


def ejecutar(state, t, equity_usd):
    """Ejecuta UN ticket. Devuelve dict con estado EJECUTADA (papel/real) | DEVUELTO | FALLIDA | PENDIENTE."""
    prev = _ordenes(state).get(t.get("id"))
    if prev and prev.get("estado") in ("EJECUTADA", "ENVIADA", "PENDIENTE"):
        return _devolver(t, [f"orden duplicada: el ticket {t['id']} ya figura {prev['estado']} (idempotencia)"])
    m = verificar_ticket(t)
    if not m:
        m = _cotizacion_ok(t)
    if m:
        return _devolver(t, m)
    b = limites(state, t, equity_usd)
    if b:
        return _devolver(t, b)
    r = _enviar(state, t, t["cotizacion"])
    _ordenes(state)[t["id"]] = {"estado": r["estado"], "lado": t["lado"], "token": t["token"], "firma": r.get("firma"),
                                "ts": time.time()}
    return r


def _precio_sol():
    try:
        return jupiter.precio_usd([SOL_MINT]).get(SOL_MINT, {}).get("usd")
    except Exception:
        return None


def _enviar(state, t, q):
    d = cuadre_del_dia(state)
    md = modo()
    pk = wallet_pubkey() if md == "real" else (wallet_pubkey() or jupiter.REF_PUBKEY)
    sol_usd = _precio_sol()
    try:
        sw = jupiter.construir_swap(q, pk)
    except jupiter.ErrorJupiter as e:
        d["fallidas"] += 1
        registro.evento("error", donde="construir_swap", ticket=t["id"], error=str(e))
        return {"estado": "FALLIDA", "motivos": [str(e)]}
    crea_ata = t["lado"] == "COMPRA" and not t.get("ata_existe")
    cr = jupiter.costos_red(sw, crea_ata, sol_usd)
    notional = t["monto_usd"] if t["lado"] == "COMPRA" else int(q["outAmount"]) / 10 ** BASE_DECIMALES
    dg = desglose(q, sw, t["lado"], crea_ata, sol_usd, notional)
    base_reg = dict(ticket=t["id"], token=t["token"], mint=t["mint"], lado=t["lado"], modo=md, in_raw=q["inAmount"],
                    monto_cotizado_out_raw=q["outAmount"], out_min_raw=q["otherAmountThreshold"],
                    price_impact_pct=float(q.get("priceImpactPct") or 0) * 100, slippage_bps=q["slippageBps"],
                    ruta=[r["swapInfo"].get("label") for r in q.get("routePlan", [])], costos_red=cr, desglose_costos=dg, sol_usd=sol_usd)
    if md != "real":
        d["operaciones"] += 1
        d["comisiones_usd"] += cr["total_usd"]
        registro.evento("operacion", **base_reg, monto_recibido_out_raw=None, estado="EJECUTADA_PAPEL",
                        nota="PAPEL: las cifras son la cotización real de Jupiter; NO hay monto recibido real; nada enviado a la red")
        return {"estado": "EJECUTADA", "modo": "papel", "in_raw": int(q["inAmount"]), "out_raw": int(q["outAmount"]),
                "cotizado_out_raw": int(q["outAmount"]), "recibido_out_raw": None, "costos_red": cr, "desglose": dg,
                "price_impact_pct": base_reg["price_impact_pct"], "firma": None}
    # ---- real
    mints = [BASE_MINT, t["mint"]]
    sal = t["mint"] if t["lado"] == "COMPRA" else BASE_MINT
    try:
        firma = jupiter.firmar_y_enviar(sw["swapTransaction"], pk, mints, sal)
    except Exception as e:
        d["fallidas"] += 1
        registro.evento("error", donde="firmar_y_enviar", ticket=t["id"], error=f"{type(e).__name__}: {e}")
        return {"estado": "FALLIDA", "motivos": [f"{type(e).__name__}: {e}"], "confirmado_no_enviado": True}
    state["orden_pendiente"] = {"firma": firma, "ticket": t["id"], "ultimo_bloque": sw.get("lastValidBlockHeight")}
    _ordenes(state)[t["id"]] = {"estado": "ENVIADA", "lado": t["lado"], "token": t["token"], "firma": firma, "ts": time.time()}
    _persistir()          # la orden enviada se guarda ANTES de esperar la confirmación (recuperación tras un fallo)
    est, err = jupiter.confirmar(firma, sw.get("lastValidBlockHeight"))
    if est in ("confirmada", "fallida", "expirada"):
        state["orden_pendiente"] = None
    if est != "confirmada":
        d["fallidas"] += 1
        registro.evento("operacion", **base_reg, estado=est.upper(), firma=firma, error=err)
        _persistir()
        return {"estado": "FALLIDA" if est != "desconocida" else "PENDIENTE", "motivos": [f"orden {est}: {err}"], "firma": firma,
                "confirmado_no_ejecutado": est in ("fallida", "expirada")}
    res = jupiter.resultado_real(firma, pk, mints)
    d["operaciones"] += 1
    inn = -res["delta_tokens_raw"][BASE_MINT] if t["lado"] == "COMPRA" else -res["delta_tokens_raw"][t["mint"]]
    out = res["delta_tokens_raw"][t["mint"]] if t["lado"] == "COMPRA" else res["delta_tokens_raw"][BASE_MINT]
    dg = desglose(q, sw, t["lado"], crea_ata, sol_usd, notional, fee_real_lamports=res["fee_lamports"], recibido_raw=out)
    fee_usd = res["fee_lamports"] / 1e9 * (sol_usd or 0) + dg["apertura_cuenta_token_usd"]
    d["comisiones_usd"] += fee_usd
    registro.evento("operacion", **base_reg, monto_recibido_out_raw=out, desglose_real=dg, estado="EJECUTADA_REAL", firma=firma, resultado_real=res)
    _persistir()
    return {"estado": "EJECUTADA", "modo": "real", "in_raw": inn, "out_raw": out, "cotizado_out_raw": int(q["outAmount"]),
            "recibido_out_raw": out, "firma": firma, "desglose": dg,
            "costos_red": dict(cr, total_usd=fee_usd, fee_real_lamports=res["fee_lamports"]),
            "price_impact_pct": base_reg["price_impact_pct"]}


def vender_con_reintentos(state, t, equity_usd):
    """Solo salidas: hasta 3 intentos con slippage 3%, 6% y 10%. ANTES de cada intento: (1) estado on-chain de la orden previa,
    (2) la posición sigue abierta on-chain, (3) cotización nueva. Si no se puede vender => ATASCADA (alerta)."""
    ultimo = None
    for i, bps in enumerate(LIMITES["reintentos_venta_slippage_bps"]):
        if ultimo and ultimo.get("firma") and not ultimo.get("confirmado_no_ejecutado"):
            est, _ = jupiter.estado_firma(ultimo["firma"])
            if est == "confirmada":
                return dict(ultimo, estado="EJECUTADA", nota="la orden previa sí se confirmó on-chain")
            if est != "fallida":
                return {"estado": "PENDIENTE", "motivos": [f"orden previa en estado '{est}': no se reintenta"]}
        pos_est, bal = estado_posicion_onchain({"contract": t["mint"], "token": t["token"]}, int(t["qty_raw"]))
        if pos_est == "cerrada":
            registro.evento("alerta", tipo_alerta="VENTA_YA_EJECUTADA", ticket=t["id"], token=t["token"], saldo_raw=bal)
            return {"estado": "PENDIENTE", "motivos": ["on-chain ya no hay saldo del token: la posición no sigue abierta; conciliar manualmente"]}
        if pos_est == "desconocida":
            return {"estado": "PENDIENTE", "motivos": ["no se pudo consultar el estado on-chain: no se reintenta"]}
        try:
            q = cotizar_venta(t["mint"], t["qty_raw"], bps)      # cotización NUEVA en cada intento
        except jupiter.ErrorJupiter as e:
            registro.evento("error", donde="cotizar_venta", ticket=t["id"], intento=i + 1, slippage_bps=bps, error=str(e))
            ultimo = {"estado": "FALLIDA", "motivos": [str(e)]}
            continue
        tt = dict(t, id=f"{t['id']}-i{i + 1}", slippage_max_bps=bps, cotizacion=q)
        r = ejecutar(state, tt, equity_usd)
        r["intento"], r["slippage_bps"] = i + 1, bps
        if r["estado"] in ("EJECUTADA", "DEVUELTO", "PENDIENTE"):
            return r
        ultimo = r
    registro.evento("alerta", tipo_alerta="POSICION_ATASCADA", ticket=t["id"], token=t["token"], ultimo=ultimo)
    return {"estado": "ATASCADA", "motivos": (ultimo or {}).get("motivos", ["sin ruta de venta"])}
