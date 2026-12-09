"""El Gráfico v2 — analista técnico. RSI, MACD, EMA, VWAP, volumen, soportes/resistencias, multi-temporalidad.
DEX: velas GeckoTerminal 5m (100) y 1h (48). Monedas grandes: velas 30m de CoinGecko (+2h agregadas), sin volumen.
Entrega por candidato un plan: entrada, objetivo, stop, invalidación, R/R, temporalidad y estrategia."""
import datos
import estrategias
import indicadores
from config import CHAINS


def _agregar(velas, k):
    out = []
    for i in range(0, len(velas) - k + 1, k):
        g = velas[i:i + k]
        out.append((g[0][0], g[0][1], max(x[2] for x in g), min(x[3] for x in g), g[-1][4], sum(x[5] for x in g)))
    return out


def velas(c, ahora_ts=None):
    """(velas_cortas, velas_largas, etiqueta_tf). Solo velas CERRADAS (la vela en curso tiene volumen parcial
    y falsearía el volumen de confirmación) y rejilla regular de 5 min (huecos = velas planas con volumen 0)."""
    import time
    ahora_ts = ahora_ts or time.time()
    if c.get("establecida"):
        cid = c["contract"][3:]
        v = datos.cg_ohlc(cid, 1)
        return v, _agregar(v, 4), "30m/2h"
    net = CHAINS[c["chain"]][0]
    corto = datos.gt_ohlcv(net, c["pool"], "minute", 5, 100)
    largo = datos.gt_ohlcv(net, c["pool"], "hour", 1, 48)
    ult5 = int(ahora_ts // 300) * 300 - 300          # inicio de la última vela de 5 min ya cerrada
    corto = [k for k in corto if k[0] <= ult5]
    if corto:
        corto = indicadores.rellenar(corto, 300, ult5)[-100:]
    largo = [k for k in largo if k[0] + 3600 <= ahora_ts]
    return corto, largo, "5m/1h"


def analizar(c, ahora_ts=None):
    corto, largo, tf = velas(c, ahora_ts)
    s = indicadores.resumen(corto)
    if not s:
        return None
    l = indicadores.resumen(largo) if len(largo) >= 12 else None
    return {"s": s, "l": l, "tf": tf, "n_corto": len(corto), "n_largo": len(largo)}


def proponer(c, an, P, regimen, perfil_nombre, pesos, now):
    """Plan del mejor candidato de estrategia. None si ninguna aplica."""
    opciones = estrategias.evaluar(c, an["s"], an["l"], P, regimen, perfil_nombre, pesos, now)
    if not opciones:
        return None, []
    m = opciones[0]
    px = c["price"]
    stop = px * (1 - m["stop_pct"])
    inv = m["inval_px"] if m["inval_px"] else stop
    inv = min(max(inv, stop * 1.002), px * 0.997)
    plan = {
        "estrategia": m["estrategia"], "entrada": px, "objetivo": px * (1 + m["target_pct"]), "stop": stop,
        "target_pct": m["target_pct"], "stop_pct": m["stop_pct"], "invalidacion_px": inv,
        "invalidacion": f"cierre bajo {inv:.6g} anula la tesis ({m['motivo'].split(':')[0]})",
        "rr": m["target_pct"] / m["stop_pct"], "horizonte_min": m["horizonte_min"],
        "temporalidad": f"{m['temporalidad']} · mantener hasta {m['horizonte_min']} min",
        "score": m["score_pond"], "motivo": m["motivo"], "atr_pct": an["s"]["atr_pct"],
        "rsi": an["s"]["rsi"], "alternativas": [(o["estrategia"], o["score_pond"]) for o in opciones[1:3]],
    }
    return plan, opciones
