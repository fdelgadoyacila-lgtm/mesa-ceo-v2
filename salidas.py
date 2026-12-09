"""Módulo EXIT y RUG (cada ronda, cada posición abierta del ejecutor).
Valora la posición con una cotización REAL de venta de Jupiter (lo que de verdad recibirías), y vende si:
stop duro -15%, trailing 10% tras +30%, stop por tiempo (4 h con P&L entre -5% y +5%),
retiran liquidez (caída >=50% vs entrada) o el dev vende >=50% de sus tokens.
OJO: evaluado cada ~5 min; NO es un stop garantizado (gaps, rugs instantáneos, falta de liquidez)."""
from datetime import datetime, timezone

import datos
from config import BASE_DECIMALES, LIMITES, RUG
from ejecutor import jupiter, mesa, registro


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
    """Devuelve (motivo_de_venta|None, precio_ejecutable|None)."""
    valor, px = valorar(pos)
    rem = pos["cost_total"] * pos["qty"] / pos["qty_initial"]
    motivo = None
    if valor is not None:
        pnl = valor / rem - 1
        pos["valor_actual"], pos["pnl_pct"] = valor, pnl
        pos["valor_pico"] = max(pos.get("valor_pico", valor), valor)
        if pnl <= -LIMITES["stop_pct"] / 100:
            motivo = f"stop duro -{LIMITES['stop_pct']:.0f}% (valor ejecutable ${valor:.3f} vs costo ${rem:.3f})"
        if pnl >= LIMITES["objetivo_pct"] / 100 and not pos.get("trail_on"):
            pos["trail_on"] = True
            pos["parcial_pendiente"] = True     # cierre parcial 50% al llegar a +30%; el resto sigue con trailing
            registro.evento("salida_info", token=pos["token"], nota=f"objetivo +{LIMITES['objetivo_pct']:.0f}% alcanzado: trailing {LIMITES['trailing_pct']:.0f}% activo")
        if not motivo and pos.get("trail_on") and valor <= pos["valor_pico"] * (1 - LIMITES["trailing_pct"] / 100):
            motivo = f"trailing {LIMITES['trailing_pct']:.0f}% desde pico ${pos['valor_pico']:.3f} (tras +{LIMITES['objetivo_pct']:.0f}%)"
        edad_h = (now - datetime.fromisoformat(pos["opened_at"])).total_seconds() / 3600
        b = LIMITES["stop_tiempo_banda_pct"] / 100
        if not motivo and edad_h >= LIMITES["stop_tiempo_h"] and -b <= pnl <= b:
            motivo = f"stop por tiempo {LIMITES['stop_tiempo_h']:.0f} h con P&L {pnl:+.1%}"
    # ---- RUG: liquidez del pool y wallet del dev
    if not motivo:
        try:
            pares = datos.ds_token_pairs("solana", pos["contract"])
            liq = next((p["liquidity"] for p in pares if (p.get("pool") or "").lower() == (pos.get("pool") or "").lower()), None)
            if liq is not None and pos.get("liq_entrada"):
                pos["liq_actual"] = liq
                caida = 1 - liq / pos["liq_entrada"]
                if caida >= RUG["caida_liquidez_pct"] / 100:
                    motivo = f"RUG: retiraron liquidez ({caida:.0%}: ${pos['liq_entrada']:,.0f} -> ${liq:,.0f})"
        except Exception as e:
            registro.evento("error", donde="rug_liquidez", token=pos["token"], error=str(e))
    if not motivo and pos.get("dev") and pos.get("dev_balance_entrada"):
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
        registro.evento("rug" if motivo.startswith("RUG") else "exit", token=pos["token"], motivo=motivo, valor_usd=valor)
    return motivo, px
