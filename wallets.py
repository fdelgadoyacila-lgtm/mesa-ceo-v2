"""Estrategia «seguimiento_wallets» (orden de Fabian 19:25, 6/12). SOLO fuentes gratis y SIMULACIÓN.
Fuente de wallets: GeckoTerminal /networks/{net}/pools/{pool}/trades (tx_from_address, kind, volume_in_usd). Funciona en las
8 cadenas, pero solo ve ~300 trades (~24 h) POR POOL: no hay historial global de wallets gratis. El 'historial verificable' se mide
con lo observado por la propia mesa (base wallets.json): una wallet es seguible solo con >=3 pools donde se observó compra Y venta,
PnL realizado observado > 0 y >=60% de round-trips ganadores. Una sola compra NUNCA basta.
Las 8 reglas: (1) compra >= $100 de wallet verificable; (2) esperar >=45 s y reconfirmar precio/liquidez/volumen (descartar si ya se
disparó); (3) seguridad Guardián (impuestos > 3% = descarte, venta posible, honeypot, concentración); (4) contrato exacto = base token
del pool; (5) tamaño 7% del capital, <= 3% del market cap, impacto <= 1%; (6) stop <= 20%; (7) parciales y trailing netos (motor del Tesorero);
(8) horizonte 25 min. Además la puerta de ventaja demostrable aplica: sin 30 señales/8 pools con EV >= 0.15R, NO opera.
Cada señal que pasa las reglas 2-4 se sigue en SOMBRA (resultado hipotético) para construir la evidencia que pide la puerta."""
import json
import os
import time

import datos
import grafico
import indicadores
import ventaja
from config import CHAINS

MIN_COMPRA = 100.0
ESPERA_S = 45
VENTANA_SENAL_S = 20 * 60
HORIZ_MIN = 25
STOP = 0.12
TARGET = 0.36
FRAC_TAM = 0.07
MAX_MCAP = 0.03
MAX_IMPACTO = 0.01
MAX_IMPUESTO = 0.03
SOMBRA_RESOLVER_S = 60 * 60
EST = "seguimiento_wallets"
EST_SV = "seguimiento_wallets_sin_verificar"


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def trades(net, pool):
    d = datos.get(f"{datos.GT}/networks/{net}/pools/{pool}/trades", "gt", params={"trade_volume_in_usd_greater_than": 1})
    out = []
    for t in ((d or {}).get("data") or []):
        a = t.get("attributes") or {}
        try:
            ts = datos.parse_iso(a["block_timestamp"]).timestamp()
        except Exception:
            continue
        compra = a.get("kind") == "buy"
        out.append({"tx": a.get("tx_hash"), "w": a.get("tx_from_address"), "k": "b" if compra else "s", "usd": _f(a.get("volume_in_usd")),
                    "tok": _f(a.get("to_token_amount") if compra else a.get("from_token_amount")), "ts": ts,
                    "token": a.get("to_token_address") if compra else a.get("from_token_address"),
                    "px": _f(a.get("price_to_in_usd") if compra else a.get("price_from_in_usd"))})
    return out


def cargar_db(D):
    try:
        return json.load(open(os.path.join(D, "wallets.json"), encoding="utf-8"))
    except Exception:
        return {"tx": {}, "pools_vistos": {}}


def guardar_db(D, db):
    p = os.path.join(D, "wallets.json")
    json.dump(db, open(p + ".tmp", "w"), separators=(",", ":"))
    os.replace(p + ".tmp", p)


def registrar(db, pool_key, trs, ahora):
    for t in trs:
        if t["w"] and t["tx"] and t["usd"] >= 1:
            db["tx"][t["tx"]] = [t["w"], pool_key, t["k"], round(t["usd"], 2), t["tok"], int(t["ts"])]
    for k in [k for k, v in db["tx"].items() if v[5] < ahora - 72 * 3600]:
        del db["tx"][k]
    db["pools_vistos"][pool_key] = int(ahora)


def historial(db, wallet):
    por = {}
    for w, pk, k, usd, tok, ts in db["tx"].values():
        if w != wallet:
            continue
        d = por.setdefault(pk, {"bu": 0.0, "bt": 0.0, "su": 0.0, "st": 0.0})
        if k == "b":
            d["bu"] += usd; d["bt"] += tok
        else:
            d["su"] += usd; d["st"] += tok
    rt = pnl = gan = 0
    for d in por.values():
        if d["bu"] > 0 and d["su"] > 0 and d["bt"] > 0:
            frac = min(1.0, d["st"] / d["bt"]) if d["bt"] else 0
            p = d["su"] - d["bu"] * frac
            rt += 1; pnl += p; gan += p > 0
    ok = rt >= 3 and pnl > 0 and gan / rt >= 0.6
    return {"pools": len(por), "round_trips": rt, "pnl_obs": round(pnl, 2), "ganadores": gan, "verificable": ok}


def _log(D, rec):
    with open(os.path.join(D, "wallets_log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


def paso(state, D, P, pasaron, now, rnd, dry, cache_guardian):
    """Escanea trades de los candidatos, reconfirma señales pendientes y resuelve sombras. Devuelve (candidatos_listos, resumen_txt)."""
    import guardian
    ahora = now.timestamp()
    db = cargar_db(D)
    st = state.setdefault("wallets", {"pend": [], "sombra": [], "vistas": []})
    info = {"pools": 0, "trades": 0, "compras100": 0, "verificables": 0, "pend": 0, "descartes": {}, "sombra": 0, "listos": 0, "resueltas": 0}
    listos = []
    desc = info["descartes"]

    def rechazar(motivo, rec):
        desc[motivo] = desc.get(motivo, 0) + 1
        _log(D, dict(rec, hora=now.isoformat(), ronda=rnd, estado="descartada", motivo=motivo))

    # 1) escanear trades de candidatos (máx 4 pools por ronda)
    for c in pasaron[:4]:
        if c.get("establecida") or not c.get("pool") or c["chain"] not in CHAINS:
            continue
        if time.time() > (datos.DEADLINE or 1e18) - 8:
            break
        net = CHAINS[c["chain"]][0]
        trs = trades(net, c["pool"])
        info["pools"] += 1; info["trades"] += len(trs)
        registrar(db, f"{c['chain']}:{c['pool']}", trs, ahora)
        cand = []
        for t in trs:
            if t["k"] != "b" or t["usd"] < MIN_COMPRA or t["ts"] < ahora - VENTANA_SENAL_S or t["tx"] in st["vistas"]:
                continue
            info["compras100"] += 1
            st["vistas"].append(t["tx"]); del st["vistas"][:-400]
            h = historial(db, t["w"])
            base = {"token": c["token"], "cadena": c["chain"], "contrato": c["contract"], "pool": c["pool"], "wallet": t["w"],
                    "compra_usd": round(t["usd"], 2), "tx": t["tx"], "hist": h}
            if t["token"] and t["token"].lower() != c["contract"].lower():
                rechazar("contrato no coincide con el base token del pool", base); continue
            info["verificables"] += h["verificable"]
            cand.append((h["verificable"], t["usd"], base, t))
        # una señal por pool y ronda: la de wallet verificable, si no la más grande (las demás se registran como duplicadas)
        cand.sort(key=lambda x: (x[0], x[1]), reverse=True)
        for i, (ver, usd, base, t) in enumerate(cand):
            if i == 0:
                st["pend"].append(dict(base, t_sig=t["ts"], t_vista=ahora, px_sig=t["px"] or c["price"], liq_sig=c["liquidity"],
                                       vol5_sig=c["vol"].get("m5"), verificable=ver))
                _log(D, dict(base, hora=now.isoformat(), ronda=rnd, estado="señal", verificable=ver))
            else:
                desc["duplicada en el mismo pool (se evalúa 1 por pool/ronda)"] = desc.get("duplicada en el mismo pool (se evalúa 1 por pool/ronda)", 0) + 1
                _log(D, dict(base, hora=now.isoformat(), ronda=rnd, estado="duplicada", verificable=ver))
    # 2) reconfirmar pendientes (>=45 s desde que se vio)
    restantes, n_rec = [], 0
    for s in st["pend"]:
        if ahora - s["t_vista"] < ESPERA_S or n_rec >= 6:
            restantes.append(s); continue
        if ahora - s["t_sig"] > 40 * 60:
            rechazar("señal vieja (>40 min)", s); continue
        if time.time() > (datos.DEADLINE or 1e18) - 6:
            restantes.append(s); continue
        n_rec += 1
        c2 = datos.gt_pool(CHAINS[s["cadena"]][0], s["pool"])
        if not c2 or not (c2.get("price") or 0) > 0:
            rechazar("sin datos para reconfirmar (segunda consulta falló; no se finge confirmación)", s); continue
        if c2["contract"].lower() != s["contrato"].lower():
            rechazar("contrato distinto al reconfirmar", s); continue
        if c2["price"] > s["px_sig"] * 1.08:
            rechazar(f"ya se disparó (+{c2['price']/s['px_sig']-1:.0%} desde la compra de la wallet)", s); continue
        if c2["price"] < s["px_sig"] * 0.90:
            rechazar("precio cayó >10% tras la compra de la wallet", s); continue
        if c2["liquidity"] < 0.8 * s["liq_sig"] or c2["liquidity"] < P["min_liq"]:
            rechazar("liquidez cayó o es insuficiente", s); continue
        if (c2["vol"].get("h1") or 0) < 300:
            rechazar("volumen 1h insuficiente (<$300)", s); continue
        g = guardian.revisar(c2, P, cache_guardian, ahora)
        c2["guardian"] = g
        if g["resultado"] in ("VETO", "SIN_DATOS"):
            rechazar(f"seguridad: {g['resultado']} {g['resumen'][:80]}", s); continue
        if max(g.get("buy_tax") or 0, g.get("sell_tax") or 0) > MAX_IMPUESTO or g.get("riesgo_venta"):
            rechazar("impuesto > 3% o riesgo de venta", s); continue
        # pasó reglas 2-4: sombra siempre; operar solo si la wallet es verificable
        st["sombra"].append({"k": f"{s['cadena']}:{s['pool']}", "t": ahora, "px": c2["price"], "ver": s["verificable"],
                             "token": s["token"], "wallet": s["wallet"], "net": CHAINS[s["cadena"]][0], "pool": s["pool"],
                             "liq": c2["liquidity"], "cadena": s["cadena"]})
        info["sombra"] += 1
        _log(D, dict(s, hora=now.isoformat(), ronda=rnd, estado="reconfirmada", precio=c2["price"], verificable=s["verificable"]))
        if not s["verificable"]:
            rechazar("wallet sin historial verificable (regla 1): solo seguimiento en sombra", s); continue
        an = grafico.analizar(c2, ahora)
        if not an:
            rechazar("sin velas para fijar el stop", s); continue
        px = c2["price"]
        c2["plan"] = {"estrategia": EST, "entrada": px, "objetivo": px * (1 + TARGET), "stop": px * (1 - STOP), "target_pct": TARGET,
                      "stop_pct": STOP, "invalidacion_px": px * (1 - STOP * 0.9), "rr": TARGET / STOP, "horizonte_min": HORIZ_MIN,
                      "invalidacion": f"cierre bajo {px*(1-STOP*0.9):.6g} o la oportunidad desaparece (25 min)",
                      "temporalidad": f"seguimiento de wallet · mantener hasta {HORIZ_MIN} min", "score": 7.0,
                      "motivo": f"wallet {s['wallet'][:6]}… compró ${s['compra_usd']:.0f}; hist {s['hist']['round_trips']} rt, pnl obs ${s['hist']['pnl_obs']}",
                      "atr_pct": an["s"]["atr_pct"], "rsi": an["s"]["rsi"], "alternativas": []}
        c2["an"] = an
        c2["wallet_sig"] = s
        listos.append(c2); info["listos"] += 1
    st["pend"] = restantes
    info["pend"] = len(restantes)
    # 3) resolver sombras (>=60 min): resultado hipotético con las mismas reglas de salida netas
    quedan = []
    store = ventaja.cargar(D)
    for s in st["sombra"]:
        if ahora - s["t"] < SOMBRA_RESOLVER_S or time.time() > (datos.DEADLINE or 1e18) - 6:
            quedan.append(s); continue
        g5 = datos.gt_ohlcv(s["net"], s["pool"], "minute", 5, 100)
        ult = int(ahora // 300) * 300 - 300
        g5 = [k for k in g5 if k[0] <= ult]
        if len(g5) < 20:
            if ahora - s["t"] < 3 * 3600:
                quedan.append(s)
            continue
        grid = indicadores.rellenar(g5, 300, ult)
        idx = [i for i, k in enumerate(grid) if k[0] <= s["t"]]
        if not idx:
            continue
        i = idx[-1]
        meta = {"chain": s["cadena"], "liquidity": s["liq"]}
        import costos
        cst = costos.estimar(meta, ventaja.SIZE_BT, 0.03)
        sim = ventaja.simular(grid, i, TARGET, STOP, HORIZ_MIN, cst, ventaja.SIZE_BT)
        if sim:
            ventaja.agregar(store, s["k"], EST if s["ver"] else EST_SV, [dict(sim, ts=int(s["t"]))])
            info["resueltas"] += 1
            _log(D, {"hora": now.isoformat(), "estado": "sombra_resuelta", "wallet": s["wallet"], "token": s["token"], "verificable": s["ver"],
                     "res": sim["res"], "r_reglas": round(sim["r_rules"], 2)})
        elif ahora - s["t"] < 3 * 3600:
            quedan.append(s)
    st["sombra"] = quedan
    if info["resueltas"] and not dry:
        ventaja.guardar(D, store)
    if not dry:
        guardar_db(D, db)
    wl = len({v[0] for v in db["tx"].values()})
    ver = sum(1 for w in {v[0] for v in db["tx"].values()} if historial(db, w)["verificable"])
    txt = (f"Wallets: {info['pools']} pools, {info['trades']} trades, {info['compras100']} compras>=$100 nuevas, {info['pend']} pendientes, "
           f"{info['sombra']} en sombra, {info['listos']} listas; base {wl} wallets observadas, {ver} con historial verificable"
           + (" · descartes: " + ", ".join(f"{k} {v}" for k, v in desc.items()) if desc else ""))
    return listos, txt


def tamano(state, c, P, equity):
    """Regla 5: 7% del capital, <= 3% del mcap, impacto <= 1%. Devuelve (size, motivo_si_0)."""
    size = FRAC_TAM * equity
    if c.get("mcap"):
        size = min(size, MAX_MCAP * c["mcap"])
    size = min(size, 0.5 * MAX_IMPACTO * (c.get("liquidity") or 0), state["cash"] * 0.98)
    if size < 0.25:
        return 0.0, f"tamaño {size:.2f} < mínimo $0.25 (7% del capital {equity:.2f})"
    return size, ""
