"""Indicadores técnicos en Python puro. Velas: (ts, open, high, low, close, volume)."""


def ema(vals, n):
    if not vals:
        return []
    k = 2.0 / (n + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    g = l = 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        g += max(d, 0)
        l += max(-d, 0)
    ag, al = g / n, l / n
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        ag = (ag * (n - 1) + max(d, 0)) / n
        al = (al * (n - 1) + max(-d, 0)) / n
    if al == 0:
        return 100.0
    return 100 - 100 / (1 + ag / al)


def macd(closes, f=12, s=26, sg=9):
    if len(closes) < s + sg:
        return None
    line = [a - b for a, b in zip(ema(closes, f), ema(closes, s))]
    sig = ema(line, sg)
    hist = [a - b for a, b in zip(line, sig)]
    return line[-1], sig[-1], hist[-1], hist[-2]


def atr(c, n=14):
    trs = []
    for i in range(1, len(c)):
        _, o, h, l, cl, v = c[i]
        pc = c[i - 1][4]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    trs = trs[-n:]
    return sum(trs) / len(trs) if trs else None


def resumen(c):
    """Foto técnica de una serie de velas. None si hay menos de 12 velas."""
    n = len(c)
    if n < 12:
        return None
    closes = [x[4] for x in c]
    vols = [x[5] for x in c]
    last = c[-1]
    close = last[4]
    r = {"n": n, "close": close, "open": last[1], "high": last[2], "low": last[3]}
    r["ema9"] = ema(closes, 9)[-1]
    r["ema21"] = ema(closes, 21)[-1] if n >= 21 else None
    r["ema50"] = ema(closes, 50)[-1] if n >= 50 else None
    r["rsi"] = rsi(closes)
    m = macd(closes)
    r["macd"], r["macd_sig"], r["hist"], r["hist_prev"] = m if m else (None, None, None, None)
    a = atr(c)
    r["atr"] = a
    r["atr_pct"] = (a / close) if (a and close) else None
    w = c[-48:]
    pv = sum((x[2] + x[3] + x[4]) / 3 * x[5] for x in w)
    vv = sum(x[5] for x in w)
    r["vwap"] = pv / vv if vv > 0 else None
    prev = vols[-21:-1]
    avg = sum(prev) / len(prev) if prev else 0
    r["vol_ratio"] = vols[-1] / avg if avg > 0 else None
    r["vol_ratio3"] = (sum(vols[-3:]) / 3) / avg if avg > 0 else None
    base = c[-26:-2] if n >= 28 else c[:-2]
    r["resist"] = max(x[2] for x in base) if base else None
    r["piso_base"] = min(x[3] for x in base) if base else None
    r["rango_pct"] = ((r["resist"] - r["piso_base"]) / close) if base and close else None
    r["soporte"] = min(x[3] for x in c[-24:])
    r["ret_12"] = close / closes[-13] - 1 if n >= 13 else None
    r["ret_36"] = close / closes[-37] - 1 if n >= 37 else None
    if n >= 20:
        win = closes[-20:]
        mu = sum(win) / 20
        sd = (sum((x - mu) ** 2 for x in win) / 20) ** 0.5
        r["boll_low"], r["boll_mid"], r["boll_up"] = mu - 2 * sd, mu, mu + 2 * sd
    else:
        r["boll_low"] = r["boll_mid"] = r["boll_up"] = None
    seg = c[-48:]
    hi_i = max(range(len(seg)), key=lambda i: seg[i][2])
    lo_i = min(range(len(seg)), key=lambda i: seg[i][3])
    r["swing_hi"], r["swing_lo"], r["lo_antes_hi"] = seg[hi_i][2], seg[lo_i][3], lo_i < hi_i
    rng = last[2] - last[3]
    r["cierre_pos"] = (close - last[3]) / rng if rng > 0 else 0.5
    r["verde"] = close > last[1]
    r["primera_apertura"] = c[0][1]
    return r


def rellenar(c, paso=300, hasta_ts=None):
    """Rejilla regular. GeckoTerminal omite los periodos sin operaciones: se rellenan con velas planas
    (O=H=L=C=cierre previo, volumen 0) para que EMA/ATR/volumen medio reflejen el tiempo real.
    hasta_ts: inicio de la última vela cerrada; se extiende con velas planas hasta ahí."""
    if not c:
        return []
    out = [c[0]]
    for k in c[1:]:
        prev = out[-1]
        t = prev[0] + paso
        while t < k[0]:
            pc = prev[4]
            prev = (t, pc, pc, pc, pc, 0.0)
            out.append(prev)
            t += paso
        out.append(k)
    if hasta_ts is not None:
        t = out[-1][0] + paso
        while t <= hasta_ts:
            pc = out[-1][4]
            out.append((t, pc, pc, pc, pc, 0.0))
            t += paso
    return out
