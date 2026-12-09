"""El Escéptico — PUERTA OBLIGATORIA DE VENTAJA DEMOSTRABLE (orden de Fabian, 5-dic-2026 18:58 Lima).
Ninguna entrada se abre sin cumplir TODO (y la auditoría anti-parálisis NO puede relajar nada de esto):
 1) Confirmación técnica: tendencia/estructura favorable + volumen de la vela de señal (cerrada) > media;
    en retroceso/reversión, además giro confirmado (vela verde + MACD girando) con ese volumen.
 2) Liquidez: slippage de salida <= 3% (y salida estimada con la liquidez real del pool).
 3) R/R neto >= 1.5 después de comisiones, slippage y gas (calculado desde el precio de fill).
 4) Probabilidad p de tocar el objetivo antes que el stop estimada con DATOS REALES: backtest del mismo setup
    (misma estrategia + mismas confirmaciones + mismo filtro de R/R) sobre velas reales de muchos pools.
    Si hay menos de MIN_MUESTRAS señales comparables, o de MIN_POOLS pools distintos, o el pool propio tiene
    pocas velas: p = DESCONOCIDA y se RECHAZA (no se inventa).
 5) EV neto > 0 con margen: EV >= 0.15 R, EV - 1 error estándar > 0, y también positivo con las reglas reales de salida.
Modelo de barrera (volatilidad real, bootstrap de velas) se calcula como verificación y diagnóstico, no como sustituto.
Limitaciones honestas: el backtest usa la liquidez ACTUAL del pool para el slippage histórico; los pools de la
muestra se descubren por 'trending/new' (sesgo de selección favorable); solo se auditan estrategias que dependen
únicamente de velas (nuevo_lanzamiento y low_cap necesitan datos no históricos y quedan fuera)."""
import json
import math
import os
import random
import time

import costos
import estrategias
import indicadores

MIN_MUESTRAS = 30
MIN_POOLS = 8
MIN_VELAS_PROPIAS = 288        # 24 h de rejilla de 5 min
EV_R_MIN = 0.15
RR_NETO_MIN = 1.5
SLIP_SALIDA_MAX = 0.03
SIZE_BT = 0.85                 # tamaño de referencia (USD) para costos del backtest
VOL_MIN = 1.0                  # vela de señal > media de las 20 previas
BACKTEST_FIEL = ("scalping", "momentum", "ruptura", "tendencia", "reversion", "retroceso", "volumen_inusual")
FORWARD = ("seguimiento_wallets", "deteccion_temprana")   # sin backtest histórico posible: evidencia = seguimiento en sombra hacia adelante
ARCHIVO = "ventaja_muestras.json"
METODO = ("backtest del mismo setup sobre velas reales de 5m (rejilla regular, entrada en la apertura de la vela siguiente, "
          "stop primero si ambos se tocan en la misma vela) agrupado por estrategia en {pools} pools / {n} señales")


# ------------------------------------------------------------------ confirmación técnica
def confirmacion(nombre, s, l):
    """(ok, motivos_de_falla). s/l = resumen de velas cerradas 5m / 1h."""
    m = []
    vr = s.get("vol_ratio")
    if vr is None or vr <= VOL_MIN:
        m.append(f"volumen de la vela de señal {('%.2fx' % vr) if vr is not None else 's/d'} la media (exige > {VOL_MIN:.1f}x)")
    tend1h = bool(l and l.get("ema9") and l.get("ema21") and l["ema9"] > l["ema21"])
    tend5 = bool(s.get("ema21") and s["ema9"] > s["ema21"] and s["close"] > s["ema21"])
    if not (tend1h or tend5):
        m.append("sin tendencia/estructura favorable (1h EMA9<=EMA21 y 5m sin EMA9>EMA21 con precio>EMA21)")
    if nombre in ("retroceso", "reversion"):
        h, hp = s.get("hist"), s.get("hist_prev")
        giro = bool(s.get("verde")) and h is not None and hp is not None and h > hp
        if not giro:
            m.append("giro no confirmado (exige vela verde + MACD girando al alza, con volumen)")
    return (not m), m


# ------------------------------------------------------------------ costos netos
def neto(size, e0, t, st, cst):
    """Ganancia neta al objetivo (G) y pérdida neta al stop (L>0) en USD, desde el fill con slippage y gas."""
    fill = e0 * (1 + cst["slip_in"])
    qty = size * (1 - cst["buy_tax"]) / fill
    costo = size + cst["gas_in"]
    venta = lambda px: qty * px * (1 - cst["slip_out"]) * (1 - cst["sell_tax"]) - cst["gas_out"]
    G = venta(e0 * (1 + t)) - costo
    L = costo - venta(e0 * (1 - st))
    return G, L


# ------------------------------------------------------------------ simulación de una señal
def simular(grid, i, t, st, hor_min, cst, size=1.0):
    """Entrada en la apertura de la vela i+1. Devuelve dict(res, r_b, r_rules) en múltiplos de R (pérdida neta al stop)
    o None si la ventana futura está incompleta."""
    n = len(grid)
    H = max(2, int(hor_min / 5))
    if i + 2 * H >= n:
        return None
    e0 = grid[i][4]
    entry = grid[i + 1][1]
    if e0 <= 0 or entry <= 0:
        return None
    stop, obj, tp1 = e0 * (1 - st), e0 * (1 + t), e0 * (1 + 0.55 * t)
    fill = entry * (1 + cst["slip_in"])
    qty = size * (1 - cst["buy_tax"]) / fill
    costo = size + cst["gas_in"]
    venta = lambda q, px: q * px * (1 - cst["slip_out"]) * (1 - cst["sell_tax"]) - cst["gas_out"]
    _, R = neto(size, e0, t, st, cst)
    if R <= 0:
        return None
    # --- barrera: objetivo vs stop dentro del horizonte
    res, r_b = None, None
    for j in range(i + 1, i + H + 1):
        o, h, l, c = grid[j][1:5]
        if l <= stop:
            px = stop if o >= stop else o
            res, r_b = "loss", (venta(qty, px) - costo) / R
            break
        if h >= obj:
            res, r_b = "win", (venta(qty, obj) - costo) / R
            break
    if res is None:
        res, r_b = "timeout", (venta(qty, grid[i + H][4]) - costo) / R
    # --- reglas reales de salida (parcial 50% en 55% del objetivo, stop a break-even, trailing, time stops)
    trail = max(0.02, min(0.10, 0.5 * t))
    q, caja, parcial, stop_r, peak = qty, 0.0, False, stop, entry
    for j in range(i + 1, i + 2 * H + 1):
        o, h, l, c = grid[j][1:5]
        peak = max(peak, h)
        if not parcial:
            if l <= stop_r:
                caja += venta(q, stop_r if o >= stop_r else o); q = 0; break
            if h >= tp1:
                caja += venta(q * 0.5, tp1); q *= 0.5; parcial = True
                stop_r = max(stop_r, (costo - caja + cst["gas_out"]) / (q * (1 - cst["slip_out"]) * (1 - cst["sell_tax"])))
        else:
            tr = max(peak * (1 - trail), stop_r)
            if l <= tr:
                caja += venta(q, tr if o >= tr else o); q = 0; break
            if h >= obj:
                caja += venta(q, obj); q = 0; break
        edad = j - i
        if edad >= H and not parcial and c / e0 - 1 < 0.015:
            caja += venta(q, c); q = 0; break
        if edad >= 2 * H:
            caja += venta(q, c); q = 0; break
    if q > 0:
        caja += venta(q, grid[i + 2 * H][4])
    return {"res": res, "r_b": r_b, "r_rules": (caja - costo) / R}


# ------------------------------------------------------------------ muestras históricas del mismo setup
def cerradas_hasta(h1, ts_fin):
    return [k for k in h1 if k[0] + 3600 <= ts_fin]


def generar_muestras(grid, h1, meta, P, nombres=BACKTEST_FIEL, desde=60):
    """Señales históricas del mismo setup (misma estrategia + confirmaciones + filtro R/R neto + costo máximo).
    Devuelve {estrategia: [muestras]}. Una señal por estrategia y pool cada >= horizonte (sin traslape)."""
    out = {n: [] for n in nombres}
    libre = {n: 0 for n in nombres}
    n = len(grid)
    for i in range(max(desde, 40), n - 2):
        if all(i < libre[k] for k in nombres):
            continue
        w = grid[max(0, i - 99): i + 1]
        s = indicadores.resumen(w)
        if not s or not s.get("atr_pct"):
            continue
        hh = cerradas_hasta(h1, grid[i][0] + 300)[-48:]
        l = indicadores.resumen(hh) if len(hh) >= 12 else None
        x = {"c": meta, "s": s, "l": l, "P": P, "est": False, "edad": None}
        cst = costos.estimar(meta, SIZE_BT, s["atr_pct"])
        if cst["total_pct"] > P["max_costo"]:
            continue
        for nombre in nombres:
            if i < libre[nombre]:
                continue
            try:
                r = estrategias.FUNCS[nombre](x)
            except Exception:
                r = None
            if not r:
                continue
            ok, _ = confirmacion(nombre, s, l)
            if not ok:
                continue
            G, L = neto(SIZE_BT, grid[i][4], r["target_pct"], r["stop_pct"], cst)
            if L <= 0 or G / L < RR_NETO_MIN:
                continue
            sim = simular(grid, i, r["target_pct"], r["stop_pct"], r["horizonte_min"], cst, SIZE_BT)
            if sim:
                sim.update(ts=grid[i][0], est=nombre)
                out[nombre].append(sim)
            libre[nombre] = i + max(12, int(r["horizonte_min"] / 5))
    return out


# ------------------------------------------------------------------ almacén de muestras
def cargar(D):
    try:
        return json.load(open(os.path.join(D, ARCHIVO), encoding="utf-8"))
    except Exception:
        return {"muestras": {}, "pools": {}}


def guardar(D, store):
    """Guarda fusionando con lo que haya en disco (varios procesos escriben muestras: ronda y calibradores)."""
    p = os.path.join(D, ARCHIVO)
    try:
        disk = json.load(open(p, encoding="utf-8"))
    except Exception:
        disk = {"muestras": {}, "pools": {}}
    disk.setdefault("muestras", {}).update(store.get("muestras", {}))
    store["muestras"] = disk["muestras"]
    json.dump(disk, open(p + ".tmp", "w"), separators=(",", ":"))
    os.replace(p + ".tmp", p)


def agregar(store, pool_key, nombre, muestras):
    nuevos = 0
    for m in muestras:
        k = f"{pool_key}|{nombre}|{m['ts']}"
        if k not in store["muestras"]:
            store["muestras"][k] = [nombre, pool_key, m["res"], round(m["r_b"], 4), round(m["r_rules"], 4), m["ts"]]
            nuevos += 1
    return nuevos


def _media_se(xs):
    n = len(xs)
    if n == 0:
        return 0.0, 0.0
    mu = sum(xs) / n
    if n < 2:
        return mu, float("inf")
    var = sum((x - mu) ** 2 for x in xs) / (n - 1)
    return mu, math.sqrt(var / n)


def estadisticas(store, nombre):
    ms = [v for v in store["muestras"].values() if v[0] == nombre]
    n = len(ms)
    pools = len({v[1] for v in ms})
    if n == 0:
        return {"n": 0, "pools": 0}
    w = sum(1 for v in ms if v[2] == "win")
    lo = sum(1 for v in ms if v[2] == "loss")
    to = n - w - lo
    evb, seb = _media_se([v[3] for v in ms])
    evr, ser = _media_se([v[4] for v in ms])
    return {"n": n, "pools": pools, "p": w / n, "q": lo / n, "t": to / n, "ev_R": evb, "se": seb,
            "ev_reglas_R": evr, "se_reglas": ser}


def demostrada(st, evr_min=EV_R_MIN):
    """(ok, motivos) — ventaja demostrada con datos reales para la estrategia."""
    m = []
    if st["n"] < MIN_MUESTRAS:
        m.append(f"p desconocida: solo {st['n']} señales comparables (mín {MIN_MUESTRAS})")
    elif st["pools"] < MIN_POOLS:
        m.append(f"p desconocida: señales de solo {st['pools']} pools (mín {MIN_POOLS})")
    else:
        if st["ev_R"] < evr_min or (evr_min == 0 and st["ev_R"] <= 0):
            m.append(f"EV neto {st['ev_R']:+.2f}R < {evr_min:.2f}R exigido (p={st['p']:.0%} en {st['n']} señales)")
        elif st["ev_R"] - st["se"] <= 0:
            m.append(f"EV {st['ev_R']:+.2f}R no es estadísticamente > 0 (error estándar {st['se']:.2f}R)")
        if st["ev_reglas_R"] <= 0:
            m.append(f"con las reglas reales de salida el EV es {st['ev_reglas_R']:+.2f}R (<= 0)")
    return (not m), m


# ------------------------------------------------------------------ modelo de barrera (verificación)
def barrera(grid, t, st, hor_min, n_paths=3000, semilla=7):
    """Bootstrap de velas reales (extremos intravela incluidos). Devuelve p objetivo-antes-que-stop
    con deriva cero y con la deriva medida, y volatilidad por vela de 5 min."""
    base = grid[-576:] if len(grid) > 576 else grid
    rel = [(k[2] / k[1] - 1, k[3] / k[1] - 1, k[4] / k[1] - 1) for k in base if k[1] > 0]
    if len(rel) < 50:
        return None
    mu = sum(r[2] for r in rel) / len(rel)
    sig = math.sqrt(sum((r[2] - mu) ** 2 for r in rel) / len(rel))
    H = max(2, int(hor_min / 5))
    rng = random.Random(semilla)
    out = {"sigma_5m": sig, "deriva_5m": mu}
    for etiqueta, d in (("p0", mu), ("pmu", 0.0)):
        w = 0
        l_ = 0
        for _ in range(n_paths):
            px = 1.0
            for _ in range(H):
                h, l, c = rel[rng.randrange(len(rel))]
                h, l, c = h - d, l - d, c - d
                if px * (1 + l) <= 1 - st:
                    l_ += 1; break
                if px * (1 + h) >= 1 + t:
                    w += 1; break
                px *= 1 + c
        out[etiqueta] = w / n_paths
        out[etiqueta + "_stop"] = l_ / n_paths
    return out


# ------------------------------------------------------------------ evaluación en vivo
def evaluar(c, plan, an, cst, size, P, store, historia, now_ts):
    """Puerta del Escéptico. historia = (grid5, h1) velas largas del pool (o None si no se pudieron bajar).
    Devuelve dict con ok, p, ev_R, ev_usd, rr_neto, metodo, motivos."""
    est = plan["estrategia"]
    r = {"ok": False, "estrategia": est, "p": None, "ev_R": None, "ev_usd": None, "rr_neto": None,
         "metodo": "", "motivos": [], "n": 0, "pools": 0}
    mot = r["motivos"]
    if est not in BACKTEST_FIEL and est not in FORWARD:
        mot.append(f"estrategia {est} sin backtest fiel (depende de datos no históricos): p desconocida")
    if est not in FORWARD:
        ok_c, mc = confirmacion(est, an["s"], an["l"])
        mot += mc
    if cst["slip_out"] > SLIP_SALIDA_MAX:
        mot.append(f"slippage de salida {cst['slip_out']:.1%} > {SLIP_SALIDA_MAX:.0%} (liquidez ${c.get('liquidity') or 0:,.0f})")
    G, L = neto(size, plan["entrada"], plan["target_pct"], plan["stop_pct"], cst)
    rr = G / L if L > 0 else 0.0
    r["rr_neto"], r["riesgo_usd"], r["ganancia_usd"] = rr, L, G
    if rr < RR_NETO_MIN:
        mot.append(f"R/R neto {rr:.2f} < {RR_NETO_MIN} (ganancia neta ${G:.3f} vs pérdida neta ${L:.3f})")
    grid5, h1 = historia if (historia and est not in FORWARD) else (None, None)
    if est in FORWARD:
        pass
    elif not grid5 or len(grid5) < MIN_VELAS_PROPIAS:
        mot.append(f"p desconocida: el pool tiene solo {len(grid5) if grid5 else 0} velas de 5m de historia (mín {MIN_VELAS_PROPIAS})")
    else:
        meta = {"chain": c["chain"], "liquidity": c.get("liquidity")}
        try:
            if est in BACKTEST_FIEL:
                mm = generar_muestras(grid5, h1 or [], meta, P, (est,))
                agregar(store, f"{c['chain']}:{c['pool']}", est, mm[est])
        except Exception as e:
            mot.append(f"backtest falló ({type(e).__name__})")
        r["barrera"] = barrera(grid5, plan["target_pct"], plan["stop_pct"], plan["horizonte_min"])
    if est in BACKTEST_FIEL or est in FORWARD:
        st = estadisticas(store, est)
        r["n"], r["pools"] = st["n"], st.get("pools", 0)
        ok_d, md = demostrada(st, 0.0 if est == "deteccion_temprana" else EV_R_MIN)
        mot += md
        if st["n"]:
            r["p"], r["ev_R"] = st.get("p"), st.get("ev_R")
            r["ev_usd"] = st["ev_R"] * L if L > 0 else None
            r["metodo"] = (METODO if est in BACKTEST_FIEL else ("tasa base real: 1ª vela de 1m con volumen>=$100 en pools nuevos <30 min, reglas de salida del Tesorero, velas reales de GT ({n} señales/{pools} pools)" if est == "deteccion_temprana" else "seguimiento en sombra de señales reconfirmadas de wallets verificables ({n} señales/{pools} pools)")).format(pools=st["pools"], n=st["n"])
    b = r.get("barrera")
    if b:
        r["metodo"] += f" | barrera (σ5m {b['sigma_5m']:.2%}): p deriva 0 {b['p0']:.0%}, con deriva medida {b['pmu']:.0%}"
    r["ok"] = not mot
    return r


def historia(c, ahora_ts):
    """Velas largas reales del pool (5m x1000, 1h x500), cerradas y en rejilla. None si no es un pool DEX."""
    import datos
    from config import CHAINS
    if c.get("establecida") or not c.get("pool") or c["chain"] not in CHAINS:
        return None
    net = CHAINS[c["chain"]][0]
    g5 = datos.gt_ohlcv(net, c["pool"], "minute", 5, 1000)
    h1 = datos.gt_ohlcv(net, c["pool"], "hour", 1, 500)
    ult5 = int(ahora_ts // 300) * 300 - 300
    g5 = [k for k in g5 if k[0] <= ult5]
    if not g5:
        return None
    return indicadores.rellenar(g5, 300, ult5), [k for k in h1 if k[0] + 3600 <= ahora_ts]
