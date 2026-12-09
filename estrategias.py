"""Motor de 9 estrategias + régimen de mercado.
Cada estrategia devuelve None o un dict con score 0-10, objetivo/stop en %, invalidación y horizonte.
Aviso honesto: son reglas nuevas SIN backtest histórico; se validan en simulación en vivo y la mesa
reajusta su peso por rendimiento neto real (mínimo 6 operaciones por estrategia)."""
from cazador import edad_min

NOMBRES = ["scalping", "momentum", "ruptura", "tendencia", "reversion", "retroceso",
           "volumen_inusual", "nuevo_lanzamiento", "low_cap"]


def G(a, b):
    return a is not None and b is not None and a > b


def entre(x, lo, hi):
    return x is not None and lo <= x <= hi


def detectar_regimen(markets):
    """Régimen según BTC (tendencia 24h, rango 24h) y amplitud del top 150."""
    if not markets:
        return {"nombre": "desconocido", "detalle": "CoinGecko sin respuesta"}
    btc = next((m for m in markets if m.get("id") == "bitcoin"), None)
    if not btc:
        return {"nombre": "desconocido", "detalle": "sin BTC en la lista"}
    p = btc.get("current_price") or 0
    ch24 = btc.get("price_change_percentage_24h_in_currency") or btc.get("price_change_percentage_24h") or 0
    ch1 = btc.get("price_change_percentage_1h_in_currency") or 0
    rango = ((btc.get("high_24h") or p) - (btc.get("low_24h") or p)) / p * 100 if p else 0
    pos = sum(1 for m in markets if (m.get("price_change_percentage_24h_in_currency") or 0) > 0)
    amp = pos / len(markets)
    if ch24 > 2 and amp > 0.6:
        n = "tendencia_alcista"
    elif ch24 < -2 and amp < 0.4:
        n = "tendencia_bajista"
    elif rango >= 4:
        n = "alta_volatilidad"
    elif rango < 1.5 and abs(ch24) < 0.7:
        n = "apatico"
    else:
        n = "rango"
    return {"nombre": n, "detalle": f"BTC 24h {ch24:+.1f}%, 1h {ch1:+.1f}%, rango 24h {rango:.1f}%, amplitud {amp:.0%} suben"}


PESOS = {
    "tendencia_alcista": {"momentum": 1.2, "ruptura": 1.2, "tendencia": 1.2, "retroceso": 1.1, "nuevo_lanzamiento": 1.1,
                          "low_cap": 1.1, "reversion": 0.7},
    "tendencia_bajista": {"reversion": 1.1, "scalping": 1.0, "retroceso": 0.9, "volumen_inusual": 0.9, "momentum": 0.7,
                          "ruptura": 0.7, "tendencia": 0.6, "nuevo_lanzamiento": 0.8, "low_cap": 0.8},
    "alta_volatilidad": {"scalping": 1.2, "volumen_inusual": 1.2, "retroceso": 1.15, "reversion": 1.1},
    "rango": {"reversion": 1.2, "retroceso": 1.15, "scalping": 1.1, "ruptura": 0.9, "momentum": 0.8, "tendencia": 0.7},
    "apatico": {"ruptura": 1.1, "volumen_inusual": 1.1, "scalping": 0.8, "momentum": 0.8},
}
SESGO_AGRESIVO = {"scalping": 1.05, "momentum": 1.05, "ruptura": 1.05, "volumen_inusual": 1.05, "retroceso": 1.05,
                  "nuevo_lanzamiento": 1.05, "low_cap": 1.05, "tendencia": 0.95, "reversion": 0.95}


def _score(must, opt):
    if not all(ok for _, ok in must):
        return None, [n for n, ok in must if not ok]
    hits = [n for n, ok in opt if ok]
    return 5.0 + 5.0 * len(hits) / max(1, len(opt)), hits


def _stop(P, est, atr, mult, piso=None):
    lo, hi = (0.015, 0.05) if est else (P["stop_min"], P["stop_max"])
    if piso:
        lo = max(lo, piso)
    return max(lo, min(hi, mult * (atr or 0.03)))


def _res(nombre, score, t, s, inval_px, hor, motivo, tf):
    return {"estrategia": nombre, "score": round(score, 2), "target_pct": t, "stop_pct": s,
            "inval_px": inval_px, "horizonte_min": hor, "motivo": motivo, "temporalidad": tf}


def scalping(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    px = s["vwap"] or s["ema21"]
    must = [("ATR corto 0.3-6%", entre(s["atr_pct"], 0.003, 0.06)), ("precio sobre VWAP/EMA21", G(s["close"], px)),
            ("EMA9>EMA21", G(s["ema9"], s["ema21"])), ("RSI 45-70", entre(s["rsi"], 45, 70))]
    opt = [("volumen x1.3", G(s["vol_ratio"], 1.3)), ("MACD>0", G(s["hist"], 0)),
           ("MACD creciente", G(s["hist"], s["hist_prev"]))]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    t = min(0.08, max(0.02 if not est else 0.012, 2.0 * s["atr_pct"]))
    st = _stop(P, est, s["atr_pct"], 1.2)
    return _res("scalping", sc, t, st, s["ema21"], 180 if est else 60, "scalp sobre VWAP: " + ", ".join(h), "5m")


def momentum(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    k = 0.35 if est else 1.0
    must = [("ret 1h >= %.1f%%" % (3 * k), (s["ret_12"] or 0) >= 0.03 * k), ("EMA9>EMA21", G(s["ema9"], s["ema21"])),
            ("RSI 55-78", entre(s["rsi"], 55, 78)), ("precio>EMA21", G(s["close"], s["ema21"]))]
    opt = [("EMA21>EMA50", G(s["ema21"], s["ema50"])), ("MACD>0 creciente", G(s["hist"], 0) and G(s["hist"], s["hist_prev"])),
           ("volumen3 x1.3", G(s["vol_ratio3"], 1.3)), ("1h alcista", bool(l and G(l["ema9"], l["ema21"]))),
           ("sobre VWAP", G(s["close"], s["vwap"]))]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    t = max(0.03 if est else 0.08, 3.0 * s["atr_pct"])
    st = _stop(P, est, s["atr_pct"], 2.0)
    return _res("momentum", sc, min(t, 0.30), st, s["ema21"], 180, f"momentum +{(s['ret_12'] or 0):.1%} 1h: " + ", ".join(h), "5m/1h")


def ruptura(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    if s["resist"] is None:
        return None
    vol_ok = G(s["vol_ratio"], 1.8) if s["vol_ratio"] is not None else est
    must = [("cierre sobre resistencia", G(s["close"], (s["resist"] or 0) * 1.001)), ("volumen x1.8", vol_ok),
            ("consolidación previa", (s["rango_pct"] or 1) <= (0.05 if est else 0.12)), ("RSI<80", (s["rsi"] or 0) < 80)]
    opt = [("MACD>0", G(s["hist"], 0)), ("sobre VWAP", G(s["close"], s["vwap"])),
           ("1h alcista", bool(l and G(l["ema9"], l["ema21"]))), ("vela verde", s["verde"])]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    t = max(1.5 * (s["rango_pct"] or 0.04), 0.03 if est else 0.06)
    st = _stop(P, est, s["atr_pct"], 1.5, piso=(s["close"] - s["resist"]) / s["close"] + 0.5 * s["atr_pct"])
    return _res("ruptura", sc, min(t, 0.30), st, s["resist"], 120, f"ruptura de {s['resist']:.6g} con volumen: " + ", ".join(h), "5m")


def tendencia(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    if not l:
        return None
    must = [("1h EMA9>EMA21", G(l["ema9"], l["ema21"])), ("1h cierre>EMA21", G(l["close"], l["ema21"])),
            ("5m EMA9>EMA21", G(s["ema9"], s["ema21"])), ("RSI 50-72", entre(s["rsi"], 50, 72))]
    opt = [("5m EMA21>EMA50", G(s["ema21"], s["ema50"])), ("MACD>0", G(s["hist"], 0)), ("sobre VWAP", G(s["close"], s["vwap"])),
           ("1h RSI<75", (l["rsi"] or 100) < 75), ("volumen >= media", (s["vol_ratio"] or 0) >= 1.0)]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    la = l["atr_pct"] or s["atr_pct"]
    t = max(0.04 if est else 0.10, 2.5 * la)
    st = _stop(P, est, la, 1.5)
    return _res("tendencia", sc, min(t, 0.35), st, l["ema21"], 360, "tendencia 1h/5m alineada: " + ", ".join(h), "1h/5m")


def reversion(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    if s["boll_low"] is None:
        return None
    must = [("RSI<30", (s["rsi"] or 100) < 30), ("cierre en banda baja", s["close"] <= s["boll_low"] * 1.01),
            ("vela de rebote", s["verde"])]
    opt = [("cierra en mitad alta", s["cierre_pos"] > 0.5), ("MACD girando", G(s["hist"], s["hist_prev"])),
           ("volumen >= media", (s["vol_ratio"] or 0) >= 1.0), ("1h RSI>35", (l and (l["rsi"] or 0) > 35) or False)]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    t = max(0.025 if est else 0.03, min(0.12, (s["boll_mid"] - s["close"]) / s["close"]))
    st = _stop(P, est, s["atr_pct"], 1.5)
    return _res("reversion", sc, t, st, s["low"] * 0.998, 120, f"sobreventa RSI {s['rsi']:.0f} con rebote: " + ", ".join(h), "5m")


def retroceso(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    hi, lo = s["swing_hi"], s["swing_lo"]
    if not (hi and lo and hi > lo and s["lo_antes_hi"]):
        return None
    imp = hi / lo - 1
    retr = (hi - s["close"]) / (hi - lo)
    must = [("impulso previo >= %.0f%%" % (100 * (0.04 if est else 0.12)), imp >= (0.04 if est else 0.12)),
            ("retroceso 30-65%", 0.30 <= retr <= 0.65), ("RSI 33-58", entre(s["rsi"], 33, 58)),
            ("giro (MACD sube o vela verde)", G(s["hist"], s["hist_prev"]) or s["verde"])]
    opt = [("cerca de EMA21", G(s["close"], (s["ema21"] or 1e18) * 0.985)), ("cerca de VWAP", G(s["close"], (s["vwap"] or 1e18) * 0.97)),
           ("volumen no explosivo", (s["vol_ratio"] or 0) < 1.5), ("1h alcista", bool(l and G(l["ema9"], l["ema21"])))]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    stop_px = hi - 0.75 * (hi - lo)
    st = _stop(P, est, s["atr_pct"], 1.8, piso=max(0.0, (s["close"] - stop_px) / s["close"]))
    t = max(0.04 if est else 0.05, min(0.30, (hi - s["close"]) / s["close"]))
    return _res("retroceso", sc, t, st, hi - 0.68 * (hi - lo), 180,
                f"impulso +{imp:.0%}, retroceso {retr:.0%} con giro: " + ", ".join(h), "5m/1h")


def volumen_inusual(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    cand = (G(s["vol_ratio"], 3.0) or G(s["vol_ratio3"], 2.5))
    must = [("volumen x3 vs media", cand), ("vela fuerte >=1%", (s["close"] / s["open"] - 1) >= 0.01 if s["open"] else False),
            ("cierra en parte alta", s["cierre_pos"] >= 0.6), ("RSI<80", (s["rsi"] or 100) < 80)]
    opt = [("sobre VWAP", G(s["close"], s["vwap"])), ("MACD>0", G(s["hist"], 0)), ("EMA9>EMA21", G(s["ema9"], s["ema21"]))]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    t = max(0.04, 2.5 * s["atr_pct"])
    st = _stop(P, est, s["atr_pct"], 1.5)
    return _res("volumen_inusual", sc, min(t, 0.25), st, s["open"], 90, f"volumen inusual x{(s['vol_ratio'] or 0):.1f}: " + ", ".join(h), "5m")


def nuevo_lanzamiento(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    a = x["edad"]
    if est or a is None:
        return None
    buys, sells = c["buys"].get("h1", 0), c["sells"].get("h1", 0)
    must = [("pool de 20 min a 48 h", 20 <= a <= 2880), ("velas suficientes", s["n"] >= 8),
            ("sube desde el lanzamiento", s["close"] > s["primera_apertura"]), ("precio>EMA9", G(s["close"], s["ema9"])),
            ("compras>ventas 1h", buys > sells), ("RSI<80", (s["rsi"] or 100) < 80)]
    opt = [("volumen >= media", (s["vol_ratio"] or 0) >= 1.0), ("MACD>0", G(s["hist"], 0)), ("sobre VWAP", G(s["close"], s["vwap"])),
           ("liquidez >= 2x mínimo", (c["liquidity"] or 0) >= 2 * P["min_liq"])]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    st = _stop(P, est, s["atr_pct"], 2.5, piso=0.08)
    return _res("nuevo_lanzamiento", sc, 0.20, st, s["ema21"] or s["ema9"] * 0.96, 240,
                f"lanzamiento de {a/60:.1f} h ya auditado: " + ", ".join(h), "5m")


def low_cap(x):
    s, l, c, P, est = x["s"], x["l"], x["c"], x["P"], x["est"]
    mc = c.get("mcap") or 0
    if est:
        return None
    vl = (c["vol"].get("h24") or 0) / max(c["liquidity"] or 1, 1)
    must = [("mcap < $10M", 0 < mc < 10_000_000), ("liquidez >= 2x mínimo", (c["liquidity"] or 0) >= 2 * P["min_liq"]),
            ("vol24h/liquidez >= 0.8", vl >= 0.8), ("1h sube", (c["pc"].get("h1") or 0) > 0),
            ("precio>EMA21", G(s["close"], s["ema21"])), ("RSI 48-75", entre(s["rsi"], 48, 75))]
    opt = [("volumen >= 1.2x", (s["vol_ratio"] or 0) >= 1.2), ("MACD>0", G(s["hist"], 0)), ("sobre VWAP", G(s["close"], s["vwap"])),
           ("1h alcista", bool(l and G(l["ema9"], l["ema21"]))), ("compras>ventas", c["buys"].get("h1", 0) > c["sells"].get("h1", 0))]
    sc, h = _score(must, opt)
    if sc is None:
        return None
    st = _stop(P, est, s["atr_pct"], 2.0, piso=0.07)
    return _res("low_cap", sc, 0.15, st, s["ema21"], 240, f"microcap ${mc/1e6:.2f}M con volumen/liquidez {vl:.1f}: " + ", ".join(h), "5m/1h")


FUNCS = {"scalping": scalping, "momentum": momentum, "ruptura": ruptura, "tendencia": tendencia, "reversion": reversion,
         "retroceso": retroceso, "volumen_inusual": volumen_inusual, "nuevo_lanzamiento": nuevo_lanzamiento, "low_cap": low_cap}


def evaluar(c, s, l, P, regimen, perfil_nombre, pesos_aprendidos, now):
    """Evalúa las 9 estrategias. Devuelve lista ordenada por score ponderado (mejor primero)."""
    x = {"c": c, "s": s, "l": l, "P": P, "est": bool(c.get("establecida")), "edad": edad_min(c.get("created_at"), now)}
    pesos_reg = PESOS.get(regimen["nombre"], {})
    out = []
    for n, f in FUNCS.items():
        try:
            r = f(x) if s.get("atr_pct") else None
        except Exception:
            r = None
        if not r:
            continue
        w = pesos_reg.get(n, 1.0) * (SESGO_AGRESIVO.get(n, 1.0) if perfil_nombre == "agresivo" else 1.0) * pesos_aprendidos.get(n, 1.0)
        r["peso"] = round(w, 3)
        r["score_pond"] = round(min(10.0, r["score"] * w), 2)
        out.append(r)
    out.sort(key=lambda r: r["score_pond"], reverse=True)
    return out
