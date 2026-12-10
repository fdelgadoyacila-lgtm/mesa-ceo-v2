"""Gobierno de la mesa (reglas aprobadas por Fabian el 2026-12-09). Nadie aprueba su propio trabajo:
Cazador propone -> Investigador aporta evidencia EN CONTRA e invalidación -> Gráfico/Termómetro puntúan ->
Guardián CHALLENGED/REJECTED/CLEARED -> Tesorero solo reduce o rechaza -> Ejecutor verifica el ticket y ejecuta.
Reglas NO TRADE: sin evidencia, datos en conflicto, campos faltantes, evidencia vencida o API caída => no se opera."""
from ejecutor.ajustes import guardian_aprueba  # noqa: E402
import math
import os
import time

from config import BASE_DECIMALES, LIMITES, PESOS_PUNTAJE
from ejecutor.ajustes import entrada_forzada_permitida, perdida_diaria_aplica

TOL_CONFLICTO_FORZADA = 0.15   # entradas forzadas (papel): el fill usa la cotización REAL de Jupiter; el DEX solo es referencia
TOL_CONFLICTO = 0.08          # DexScreener/GeckoTerminal vs Jupiter: >8% de diferencia = datos en conflicto
VIGENCIA_DATOS_S = 900        # evidencia de mercado de más de 15 min = vencida


def activo(chain):
    return chain == "solana" and os.environ.get("EJECUTOR", "1") != "0"


# ---------------------------------------------------------------- Investigador: evidencia en contra
def evidencia_en_contra(c, plan):
    inv, g = c.get("inv") or {}, c.get("guardian") or {}
    contra = list(inv.get("flags") or []) + list(inv.get("rumores") or [])
    contra += [f["txt"] for f in g.get("flags") or [] if f.get("sev") == "mod"]
    b1, s1 = (c.get("buys") or {}).get("h1", 0), (c.get("sells") or {}).get("h1", 0)
    if s1 > b1:
        contra.append(f"más ventas que compras en 1h ({s1} vs {b1})")
    pc = c.get("pc") or {}
    if isinstance(pc, dict) and (pc.get("h24") or 0) > 300:
        contra.append(f"ya subió {pc['h24']:.0f}% en 24h (riesgo de comprar el techo)")
    inval = (plan or {}).get("invalidacion") or (f"precio <= {plan['invalidacion_px']:.6g}" if plan and plan.get("invalidacion_px") else None)
    return contra, inval


# ---------------------------------------------------------------- puntaje 0-100
def puntaje(c, plan):
    inv = c.get("inv") or {}
    hechos, flags = len(inv.get("hechos") or []), len(inv.get("flags") or [])
    p_inv = max(0.0, (1.0 if hechos >= 2 else 0.6 if hechos == 1 else 0.0) * PESOS_PUNTAJE["investigador"] - 6 * flags)
    p_graf = max(0.0, min(10.0, float((plan or {}).get("score") or 0))) / 10 * PESOS_PUNTAJE["grafico"]
    ns = c.get("nota_sent")
    p_term = (PESOS_PUNTAJE["termometro"] / 2) if ns is None else max(0.0, min(10.0, float(ns))) / 10 * PESOS_PUNTAJE["termometro"]
    liq, vol = float(c.get("liquidity") or 0), float((c.get("vol") or {}).get("h24") or 0)
    if liq < LIMITES["liquidez_min_usd"]:
        p_liq = 0.0
    else:
        f_liq = min(1.0, math.log10(liq / LIMITES["liquidez_min_usd"]) / math.log10(25) + 0.2)
        f_vol = min(1.0, (vol / liq) / 2) if liq else 0.0
        p_liq = (0.5 * f_liq + 0.5 * f_vol) * PESOS_PUNTAJE["liquidez_volumen"]
    des = {"investigador": round(p_inv, 1), "grafico": round(p_graf, 1),
           "termometro": round(p_term, 1), "termometro_neutro": ns is None, "liquidez_volumen": round(p_liq, 1)}
    return round(p_inv + p_graf + p_term + p_liq, 1), des


# ---------------------------------------------------------------- NO TRADE
def no_trade(c, plan, contra, inval, px_jup, forzada=False):
    m = []
    for k in ("contract", "pool", "price", "liquidity"):
        if not c.get(k):
            m.append(f"campo faltante: {k}")
    if not plan or not all(plan.get(k) for k in ("stop", "objetivo", "stop_pct")):
        m.append("campo faltante: stop/objetivo del plan")
    inv = c.get("inv") or {}
    if not (inv.get("hechos") or []) and not forzada:
        m.append("sin evidencia del Investigador")
    if not inval:
        m.append("el Investigador no entregó condición de invalidación")
    if px_jup is None:
        m.append("API caída: Jupiter no dio precio")
    elif c.get("price"):
        dif = abs(px_jup / float(c["price"]) - 1)
        if dif > (TOL_CONFLICTO_FORZADA if forzada else TOL_CONFLICTO):
            m.append(f"datos en conflicto: Jupiter ${px_jup:.6g} vs DEX ${float(c['price']):.6g} ({dif:.0%})")
    ts = c.get("ts_datos")
    if ts and time.time() - ts > VIGENCIA_DATOS_S:
        m.append(f"evidencia vencida ({(time.time() - ts) / 60:.0f} min)")
    return m


def compuesto_aplica():
    from ejecutor.ajustes import modo
    return modo() == "papel"


def base_compuesto(state):
    """(ingreso neto de la última operación cerrada | None, texto)."""
    base = state.get("ultimo_ingreso_neto_usd")
    tok = None
    if base is None:
        cerr = [p for p in state.get("closed_positions") or [] if p.get("ejec")]
        if cerr:
            u = cerr[-1]
            tok = u.get("token")
            base = u.get("ingreso_neto_usd")
            if base is None:
                base = (u.get("cost_total") or 0.0) + (u.get("realized_pnl") or 0.0)
    if base and base > 0:
        return float(base), f"ingreso neto de la última cerrada{' ' + tok if tok else ''} ${float(base):.2f}"
    return None, "sin cierre previo: $5"


def tamano_compuesto(state):
    """PAPEL (Fabian 2026-12-10 08:37): tamaño de la próxima entrada = ingreso neto de la última operación cerrada
    (costo + P&L neto). Sin operación cerrada previa: $5. Topes: USDC disponible y capital libre bajo el tope de $15."""
    base, _ = base_compuesto(state)
    monto = base if base else LIMITES["max_por_operacion_usd"]
    expo = sum(p.get("cost_total", 0) for p in state.get("open_positions", []) if p.get("ejec"))
    libre = LIMITES["capital_max_usd"] - (state.get("reserva_usd") or 0.0) - expo
    return max(0.0, min(monto, libre, (state.get("cash") or 0.0) - 0.05))


# ---------------------------------------------------------------- Tesorero: solo reduce o rechaza
def tesorero_revisar(state, size_propuesto, veredicto, forzada=False):
    """Nunca aumenta el tamaño propuesto. Devuelve (monto, motivo_rechazo|None, notas)."""
    notas = []
    monto = size_propuesto
    tope_op = float("inf") if compuesto_aplica() else LIMITES["max_por_operacion_usd"]   # papel: compuesto, sin tope fijo de $5
    if monto > tope_op:
        notas.append(f"reducido de ${monto:.2f} a ${LIMITES['max_por_operacion_usd']:.2f} (máx por operación)")
        monto = LIMITES["max_por_operacion_usd"]
    expo = sum(p.get("cost_total", 0) for p in state["open_positions"] if p.get("ejec"))
    libre = LIMITES["capital_max_usd"] - state.get("reserva_usd", 0.0) - expo
    if monto > libre:
        notas.append(f"reducido a ${max(libre, 0):.2f} (capital libre bajo el tope de ${LIMITES['capital_max_usd']:.0f})")
        monto = libre
    monto = min(monto, state.get("cash", 0) - 0.05)
    if not (forzada and entrada_forzada_permitida()) and not guardian_aprueba(veredicto):   # el Tesorero no puede autorizar nada que el Guardián no aprobó; un puntaje alto no lo anula
        return 0.0, f"Guardián {veredicto}: el Tesorero rechaza", notas
    if state.get("reserva_error") or "reserva_usd" not in state:
        return 0.0, f"reserva de SOL no válida: {state.get('reserva_error') or 'no calculada'}", notas
    if state.get("stop_total"):
        return 0.0, f"STOP TOTAL activo: {state['stop_total']}", notas
    perd = state.get("ejecutor", {}).get("realizado_usd", 0.0)
    if perdida_diaria_aplica() and perd <= -LIMITES["perdida_diaria_max_usd"]:
        return 0.0, f"pérdida diaria ${-perd:.2f} >= ${LIMITES['perdida_diaria_max_usd']:.0f}: mesa bloqueada", notas
    if monto < 1.0:
        return 0.0, f"monto ${monto:.2f} < $1 tras reducciones", notas
    return round(monto, 2), None, notas


def preparar_capital(state, sol_usd):
    """El tope de $15 INCLUYE la reserva de SOL. Fija la reserva (0.03 SOL a precio actual) y, solo la primera vez y sin
    posiciones, descuenta la reserva del USDC operativo. Nunca aumenta el capital. Si la reserva no cabe, no se opera."""
    if not sol_usd:
        state["reserva_error"] = "precio de SOL desconocido: no se puede fijar la reserva"
        return
    state.pop("reserva_error", None)
    reserva = LIMITES["reserva_sol"] * sol_usd
    state["reserva_usd"] = reserva
    state["reserva_sol"] = LIMITES["reserva_sol"]
    if not state.get("capital_incluye_reserva"):
        if not state["open_positions"]:
            state["cash"] = min(state["cash"], LIMITES["capital_max_usd"] - reserva)
        state["capital_incluye_reserva"] = True
    if reserva >= LIMITES["capital_max_usd"]:
        state["reserva_error"] = f"la reserva de SOL (${reserva:.2f}) no cabe en el presupuesto de ${LIMITES['capital_max_usd']:.0f}"


def chequear_paros(state, equity_usd):
    """STOP TOTAL (sticky: solo Fabian lo reactiva) por capital mínimo o por interruptor externo."""
    if not state.get("stop_total"):
        if equity_usd <= LIMITES["capital_pausa_usd"]:
            state["stop_total"] = f"patrimonio ${equity_usd:.2f} <= ${LIMITES['capital_pausa_usd']:.0f}"
        elif os.environ.get("STOP_TOTAL", "").strip().lower() in ("1", "true", "si", "sí") or os.path.exists(
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "STOP_TOTAL")):
            state["stop_total"] = "interruptor STOP_TOTAL activado manualmente"


def base_raw(usd):
    return int(round(usd * 10 ** BASE_DECIMALES))
