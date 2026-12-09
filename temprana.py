"""Estrategia «deteccion_temprana» (orden de Fabian 03:56, 6/12; SOLO SIMULACIÓN, fuentes gratis sin clave).
Detecta pools con < 30 min (GeckoTerminal new_pools en solana/ethereum/bsc/base/arbitrum), lee sus trades reales
(/pools/{pool}/trades: ~300 últimos), registra compras individuales >= $100 y mide aceleración de volumen (1 y 5 min) y
señales de actividad artificial. Pipeline: filtro BTC/SOL -> Guardián (veto solo crítico; moderado reduce tamaño) ->
Gráfico 1m/5m (entrada temprana, sin perseguir) -> puerta de ventaja con tasa base real (base_temprana.py) -> Tesorero
(40% del efectivo, stop -20%, máx 25 min, parcial+trailing, <=3% del mcap). Limitaciones: la API solo muestra los últimos ~300
trades; el 'hora exacta de detección' es la del escaneo (la de la compra se registra aparte); no hay forma gratis de ver mempool."""
import json
import math
import os
import time
from datetime import timezone

import datos
import guardian
import wallets
from config import CHAINS, LIMA

EST = "deteccion_temprana"
from config import CHAIN_ORDER as _CO
CADENAS = tuple(c for c in ("solana", "ethereum", "bsc", "base", "arbitrum") if c in _CO)   # etapa actual: solo Solana
EDAD_MAX_MIN = 30
MIN_COMPRA = 100.0
MAX_CAND = 5
MAX_POOLS_TRADES = 8
FRAC = 0.40
STOP = 0.20
TARGET = 0.60
MAX_MIN = 25
MAX_MCAP = 0.03
MAX_IMPACTO_LADO = 0.02
MIN_LIQ = 5000
BTC_CAIDA_24H = -2.5
SOL_CAIDA_24H = -4.0
VENTANA_MERCADO = "24h"
SIZE_REF = 2.0


def filtro_mercado(markets):
    """(bloquea, texto). BTC <= -2.5% o SOL <= -4% en ventana fija de 24 h (CoinGecko, gratis)."""
    def g(i):
        m = next((x for x in markets or [] if x.get("id") == i), None)
        return None if not m else m.get("price_change_percentage_24h_in_currency")
    b, s = g("bitcoin"), g("solana")
    if b is None or s is None:
        return False, "BTC/SOL 24h sin datos (CoinGecko): filtro no evaluable, se permite (limitación); ventana=24h"
    txt = f"BTC 24h {b:+.2f}% · SOL 24h {s:+.2f}% (ventana fija 24h, CoinGecko)"
    if b <= BTC_CAIDA_24H or s <= SOL_CAIDA_24H:
        return True, txt + " → SIN ENTRADAS NUEVAS (BTC<=-2.5% o SOL<=-4% en 24h)"
    return False, txt + " → mercado permite entradas"


def metricas(trs, ahora):
    comp = [t for t in trs if t["k"] == "b"]
    vend = [t for t in trs if t["k"] == "s"]
    grandes = [t for t in comp if t["usd"] >= MIN_COMPRA]
    v = lambda a, b: sum(t["usd"] for t in trs if ahora - a <= t["ts"] < ahora - b)
    v1, v5, p5 = v(60, 0), v(300, 0), v(600, 300)
    ws = {}
    for t in trs:
        d = ws.setdefault(t["w"], {"b": 0, "s": 0, "usd": 0.0})
        d["b" if t["k"] == "b" else "s"] += 1
        d["usd"] += t["usd"]
    tot = sum(d["usd"] for d in ws.values()) or 1.0
    top = max((d["usd"] for d in ws.values()), default=0) / tot
    ida_vuelta = sum(1 for d in ws.values() if d["b"] and d["s"]) / max(1, len(ws))
    rep = max((d["b"] for d in ws.values()), default=0)
    flags = []
    if len(trs) >= 8 and len(ws) < 4:
        flags.append(f"solo {len(ws)} wallets únicas en {len(trs)} trades")
    if top > 0.6 and len(trs) >= 6:
        flags.append(f"una wallet mueve {top:.0%} del volumen")
    if ida_vuelta > 0.3 and len(ws) >= 4:
        flags.append(f"{ida_vuelta:.0%} de wallets compran y venden (ida y vuelta)")
    if rep >= 6:
        flags.append(f"misma wallet con {rep} compras")
    return {"n_trades": len(trs), "compras": len(comp), "ventas": len(vend), "n_grandes": len(grandes),
            "max_compra": max((t["usd"] for t in grandes), default=0.0), "wallets": len(ws), "top_share": round(top, 2),
            "ida_vuelta": round(ida_vuelta, 2), "vol_1m": round(v1, 1), "vol_5m": round(v5, 1), "vol_5m_prev": round(p5, 1),
            "acel_5m": round(v5 / p5, 2) if p5 > 0 else None, "acel_1m": round(v1 / (v5 / 5), 2) if v5 > 0 else None,
            "artificial": flags}


def _log(D, rec):
    with open(os.path.join(D, "temprana_log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


def grafico_1m5m(c, ahora):
    """Velas cerradas de 1 y 5 min. Entrada temprana: no perseguir subidas ya agotadas."""
    net = CHAINS[c["chain"]][0]
    m1 = [k for k in datos.gt_ohlcv(net, c["pool"], "minute", 1, 60) if k[0] + 60 <= ahora]
    m5 = [k for k in datos.gt_ohlcv(net, c["pool"], "minute", 5, 12) if k[0] + 300 <= ahora]
    if len(m1) < 3:
        return None, ["menos de 3 velas de 1 min (pool demasiado nuevo o sin datos)"]
    mot = []
    low = min(k[3] for k in m1)
    ult = m1[-1][4]
    ext = ult / low - 1 if low > 0 else 0
    r5 = ult / m1[-6][4] - 1 if len(m1) >= 6 else ult / m1[0][1] - 1
    if ext > 0.60:
        mot.append(f"ya subió {ext:.0%} desde el mínimo del pool (perseguiría una subida agotada)")
    if r5 > 0.30:
        mot.append(f"+{r5:.0%} en 5 min: entrada tardía")
    if m1[-1][4] < m1[-1][1] and m1[-1][4] / m1[-1][1] - 1 < -0.10:
        mot.append("última vela de 1 min con caída >10%")
    rng = [(k[2] - k[3]) / k[4] for k in m1[-10:] if k[4] > 0]
    atr5 = (sum(rng) / len(rng) if rng else 0.05) * math.sqrt(5)
    return {"ult": ult, "ext": ext, "r5": r5, "atr_pct": min(max(atr5, 0.01), 0.5), "n1": len(m1), "n5": len(m5),
            "vol_ult_1m": m1[-1][5]}, mot


def tamano(state, c, factor):
    cash = state["cash"] * 0.98
    size = FRAC * cash * factor
    lim = []
    if c.get("mcap"):
        lim.append(MAX_MCAP * c["mcap"])
    else:
        return 0.0, "sin market cap/FDV conocido: no se puede aplicar el tope del 3%"
    lim.append(MAX_IMPACTO_LADO / 2.0 * (c.get("liquidity") or 0))
    size = min([size] + lim)
    if size < 0.25:
        return 0.0, f"tamaño ${size:.2f} < $0.25 (40% del efectivo ${cash:.2f} x{factor:.2f}; tope 3% mcap ${MAX_MCAP*(c.get('mcap') or 0):.2f}; impacto liquidez)"
    return size, ""


def paso(state, D, P, now, rnd, markets, cache_guardian, dry):
    """Devuelve (listos, texto). Cada 'listo' es un candidato con plan y guardián listo para la puerta y el Tesorero."""
    ahora = now.timestamp()
    info = {"pools_nuevos": 0, "escaneados": 0, "con_compra100": 0, "descartes": {}, "guardian_veto": 0, "listos": 0}
    desc = info["descartes"]
    bloquea, txt_m = filtro_mercado(markets)
    nuevos = []
    for ch in CADENAS:
        if time.time() > (datos.DEADLINE or 1e18) - 25:
            break
        for c in datos.gt_pools(CHAINS[ch][0], "new_pools", pages=(1,)):
            cr = datos.parse_iso(c.get("created_at"))
            if not cr:
                continue
            edad = (now - cr).total_seconds() / 60
            if 0 <= edad <= EDAD_MAX_MIN:
                c["edad_min"] = round(edad, 1)
                nuevos.append(c)
    info["pools_nuevos"] = len(nuevos)
    nuevos.sort(key=lambda c: -(c.get("vol", {}).get("m5") or 0) - (c.get("buys", {}).get("m5") or 0) * 10)
    listos = []

    def rech(c, motivo, mt=None, extra=None):
        desc[motivo.split(":")[0][:60]] = desc.get(motivo.split(":")[0][:60], 0) + 1
        _log(D, dict({"hora_lima": now.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S"), "ronda": rnd, "token": c["token"], "cadena": c["chain"],
                      "contrato": c["contract"], "edad_min": c.get("edad_min"), "estado": "descartada", "motivo": motivo, "metricas": mt}, **(extra or {})))

    for c in nuevos[:MAX_POOLS_TRADES]:
        if time.time() > (datos.DEADLINE or 1e18) - 15 or len(listos) >= MAX_CAND:
            break
        if (c.get("liquidity") or 0) < MIN_LIQ:
            rech(c, f"liquidez ${c.get('liquidity') or 0:,.0f} < ${MIN_LIQ:,}"); continue
        trs = wallets.trades(CHAINS[c["chain"]][0], c["pool"])
        info["escaneados"] += 1
        mt = metricas(trs, ahora)
        recientes = [t for t in trs if t["k"] == "b" and t["usd"] >= MIN_COMPRA and t["ts"] >= ahora - 15 * 60]
        base = {"compras100": [{"usd": round(t["usd"], 2), "wallet": t["w"], "hora_lima": datetime_lima(t["ts"])} for t in recientes[:6]]}
        if not recientes:
            rech(c, "sin compra individual >= $100 en los últimos 15 min", mt, base); continue
        info["con_compra100"] += 1
        if bloquea:
            rech(c, "filtro de mercado: " + txt_m, mt, base); continue
        if mt["artificial"] and len(mt["artificial"]) >= 2:
            rech(c, "actividad artificial probable: " + "; ".join(mt["artificial"]), mt, base); continue
        if (c.get("contract") or "").lower() != (recientes[0]["token"] or c["contract"]).lower():
            rech(c, "contrato del trade no coincide con el del pool", mt, base); continue
        g = guardian.revisar(c, dict(P, min_liq=MIN_LIQ), cache_guardian, ahora)   # liquidez crítica: $5k (tamaño ~$2, impacto <0.1%)
        c["guardian"] = g
        if g["resultado"] == "VETO":
            info["guardian_veto"] += 1
            rech(c, "veto crítico del Guardián: " + g["resumen"][:150], mt, base); continue
        if g["resultado"] == "SIN_DATOS":
            rech(c, "Guardián sin datos: venta no verificable (token demasiado nuevo para las fuentes)", mt, base); continue
        if max(g.get("buy_tax") or 0, g.get("sell_tax") or 0) > 0.03 or g.get("riesgo_venta"):
            rech(c, "impuesto > 3% o riesgo de venta", mt, base); continue
        gf, mot = grafico_1m5m(c, ahora)
        if mot:
            rech(c, "Gráfico: " + "; ".join(mot), mt, base); continue
        mod = [f for f in g["flags"] if f.get("sev") == "mod"]
        factor = max(0.4, 1.0 - 0.15 * len(mod) - (0.3 if mt["artificial"] else 0.0))
        px = gf["ult"]
        c["price"] = px
        c["plan"] = {"estrategia": EST, "entrada": px, "objetivo": px * (1 + TARGET), "stop": px * (1 - STOP), "target_pct": TARGET,
                     "stop_pct": STOP, "invalidacion_px": px * (1 - STOP), "rr": TARGET / STOP, "horizonte_min": MAX_MIN,
                     "invalidacion": f"stop -{STOP:.0%} o {MAX_MIN} min (lo primero)", "temporalidad": "1m/5m · máx 25 min",
                     "score": 8.0, "motivo": f"pool de {c['edad_min']:.0f} min, compra ${mt['max_compra']:.0f}, vol 5m x{mt['acel_5m']}, {mt['wallets']} wallets",
                     "atr_pct": gf["atr_pct"], "rsi": None, "alternativas": []}
        c["an"] = {"s": {}, "l": {}}
        c["tam_factor"] = factor
        c["temprana"] = {"metricas": mt, "grafico": gf, "moderados": [f["txt"] for f in mod], "factor_tamano": factor}
        listos.append(c); info["listos"] += 1
        _log(D, {"hora_lima": now.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S"), "ronda": rnd, "token": c["token"], "cadena": c["chain"],
                 "contrato": c["contract"], "edad_min": c["edad_min"], "estado": "candidata", "metricas": mt, "grafico": gf,
                 "guardian": g["resumen"][:150], "factor_tamano": factor, **base})
    txt = (f"Detección temprana: {txt_m} · {info['pools_nuevos']} pools <30 min ({', '.join(CADENAS)}), {info['escaneados']} con trades leídos, "
           f"{info['con_compra100']} con compra ≥$100, {info['guardian_veto']} vetos críticos, {info['listos']} candidatas"
           + (" · descartes: " + ", ".join(f"{k} {v}" for k, v in desc.items()) if desc else ""))
    return listos, txt


def datetime_lima(ts):
    from datetime import datetime
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(LIMA).strftime("%H:%M:%S")


# ------------------------------------------------------------------ tasa base (backtest sobre pools nuevos recientes)
def simular_1m(grid, i, cst, size):
    """Entrada en la apertura de la vela i+1 (1 min). Reglas del Tesorero: stop -20%, parcial 50% en +33% (0.55*60%),
    trailing 10% sobre el pico, objetivo +60%, cierre a mercado a los 25 min. Devuelve dict o None (ventana incompleta).
    res: win si toca +33% antes que -20% (stop primero si ambos en la misma vela); r en múltiplos de R (pérdida neta al stop)."""
    import ventaja
    n = len(grid)
    if i + 1 + MAX_MIN >= n:
        return None
    e0 = grid[i + 1][1]
    if e0 <= 0:
        return None
    fill = e0 * (1 + cst["slip_in"])
    qty = size * (1 - cst["buy_tax"]) / fill
    costo = size + cst["gas_in"]
    venta = lambda q, px: q * px * (1 - cst["slip_out"]) * (1 - cst["sell_tax"]) - cst["gas_out"]
    _, R = ventaja.neto(size, e0, TARGET, STOP, cst)
    if R <= 0:
        return None
    stop, tp1, obj = e0 * (1 - STOP), e0 * (1 + 0.55 * TARGET), e0 * (1 + TARGET)
    res = None
    q, caja, parcial, peak, stop_r = qty, 0.0, False, e0, stop
    for j in range(i + 1, i + 2 + MAX_MIN):
        o, h, l, c = grid[j][1:5]
        peak = max(peak, h)
        if res is None:
            if l <= stop:
                res = "loss"
            elif h >= tp1:
                res = "win"
        if not parcial:
            if l <= stop_r:
                caja += venta(q, stop_r if o >= stop_r else o); q = 0; break
            if h >= tp1:
                caja += venta(q * 0.5, tp1); q *= 0.5; parcial = True
                stop_r = max(stop_r, (costo - caja + cst["gas_out"]) / (q * (1 - cst["slip_out"]) * (1 - cst["sell_tax"])))
        else:
            tr = max(peak * 0.90, stop_r)
            if l <= tr:
                caja += venta(q, tr if o >= tr else o); q = 0; break
            if h >= obj:
                caja += venta(q, obj); q = 0; break
        if j - i >= MAX_MIN:
            caja += venta(q, c); q = 0; break
    if q > 0:
        caja += venta(q, grid[i + 1 + MAX_MIN][4])
    r = (caja - costo) / R
    return {"res": res or "timeout", "r_b": r, "r_rules": r}
