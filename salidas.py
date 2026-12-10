"""Módulo EXIT y RUG (cada ronda, cada posición abierta del ejecutor).
SCALPING (especificación de Fabian 2026-12-09): valora la posición con una cotización REAL de venta de Jupiter y vende si:
objetivo NETO tras costos, stop definido antes de comprar, invalidación técnica, caída fuerte de liquidez / riesgo de seguridad,
o tiempo máximo de 5 min desde la entrada.
OJO: evaluado cada ~5 min; NO es un stop garantizado (gaps, rugs instantáneos, falta de liquidez)."""
from datetime import datetime, timezone

import datos
from config import BASE_DECIMALES, LIMITES, RUG, SCALPING
from ejecutor import jupiter, mesa, registro
from ejecutor.ajustes import solo_ganancia


def valorar(pos):
    """(valor_usd_neto_de_impacto, precio_ejecutable) o (None, None) si Jupiter no cotiza."""
    try:
        q = mesa.cotizar_venta(pos["contract"], pos["qty_raw"], int(LIMITES["slippage_max_pct"] * 100))
    except jupiter.ErrorJupiter as e:
        import operativa
        operativa.conexion("valorar_posicion", e)
        return None, None
    v = int(q["outAmount"]) / 10 ** BASE_DECIMALES
    return v, v / pos["qty"] if pos["qty"] else None


def revisar(state, pos, now):
    """SCALPING: decide si cerrar una posición del ejecutor con la cotización REAL de venta de Jupiter.
    Cierra si: objetivo NETO tras costos alcanzado; stop definido antes de comprar; invalidación técnica;
    caída fuerte de liquidez / riesgo de seguridad; tiempo máximo 5 min desde la entrada.
    Devuelve (motivo_de_venta|None, precio_ejecutable|None)."""
    import scalping
    valor, px = valorar(pos)
    motivo, pnl = None, None
    fee_salida = pos.get("gas_out", 0.0)
    cierre_1m = None
    if valor is not None and px and pos.get("entrada_ref"):
        cierre_1m = px          # precio ejecutable de venta (cotización Jupiter / tokens)
    liq = None
    try:
        pares = datos.ds_token_pairs("solana", pos["contract"])
        liq = next((p["liquidity"] for p in pares if (p.get("pool") or "").lower() == (pos.get("pool") or "").lower()), None)
        if liq is not None:
            pos["liq_actual"] = liq
    except Exception as e:
        registro.evento("error", donde="rug_liquidez", token=pos["token"], error=str(e))
    motivo, pnl = scalping.revisar_salida(pos, now, valor, fee_salida, cierre_1m, liq)
    if valor is None and scalping.edad_min(pos, now) >= SCALPING["max_hold_min"] and not solo_ganancia():
        pos["sin_ruta_salida"] = pos.get("sin_ruta_salida", 0) + 1
        motivo = f"tiempo máximo {SCALPING['max_hold_min']} min: se intenta cerrar (Jupiter no cotizó la venta en la valoración)"
    if not motivo and not solo_ganancia() and pos.get("dev") and pos.get("dev_balance_entrada"):
        try:
            d = datos.rugcheck(pos["contract"]) or {}
            bal = d.get("creatorBalance")
            if bal is not None:
                pos["dev_balance_actual"] = bal
                if bal < pos["dev_balance_entrada"] * (1 - RUG["dev_vende_pct"] / 100):
                    motivo = f"RUG: el dev {pos['dev'][:8]}… vendió {1 - bal / pos['dev_balance_entrada']:.0%} de sus tokens"
        except Exception as e:
            registro.evento("error", donde="rug_dev", token=pos["token"], error=str(e))
    if motivo:
        registro.evento("rug" if motivo.startswith("RUG") else "exit", token=pos["token"], motivo=motivo, valor_usd=valor,
                        pnl_neto_usd=pnl, edad_min=round(scalping.edad_min(pos, now), 2))
    return motivo, px
