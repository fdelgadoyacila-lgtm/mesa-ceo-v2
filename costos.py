"""Costos simulados: slippage según liquidez y volatilidad, gas por cadena, impuestos de token."""
from config import GAS_USD


def gas(chain):
    return GAS_USD.get(chain, 0.03)


def slip(liq, size, atr_pct, est):
    """Slippage por lado (fracción). DEX: comisión del pool 0.30% + impacto 2*size/liquidez
    + retraso de ejecución (0.25 x ATR de la vela corta, adverso). Monedas grandes (CoinGecko):
    0.25% fijo (comisión de exchange + deslizamiento simulados)."""
    if est:
        return 0.0025
    impacto = 2.0 * size / max(float(liq or 0), 1.0)
    retraso = 0.25 * (atr_pct if atr_pct else 0.02)
    return min(0.12, 0.003 + impacto + retraso)


def estimar(c, size, atr_pct, buy_tax=0.0, sell_tax=0.0):
    est = bool(c.get("establecida"))
    s = slip(c.get("liquidity"), size, atr_pct, est)
    g = gas(c["chain"])
    total = (2 * s + buy_tax + sell_tax) + (2 * g / size if size > 0 else 1.0)
    return {"slip_in": s, "slip_out": s, "buy_tax": buy_tax, "sell_tax": sell_tax,
            "gas_in": g, "gas_out": g, "total_pct": total}
