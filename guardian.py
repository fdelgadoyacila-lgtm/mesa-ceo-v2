"""El Guardián v2 (Escéptico) — veta SOLO riesgos críticos con evidencia concreta.
Críticos: honeypot, imposibilidad/restricción de venta, mint/freeze activo, permisos peligrosos del owner,
concentración extrema, wallets controladas (clúster), liquidez insuficiente, slippage excesivo.
Lo demás (LP sin bloquear, sin links, indicadores imperfectos) NO veta: baja a clase B.
Fuentes: RugCheck (Solana), GoPlus + honeypot.is (EVM), chequeo básico (monedas grandes).
Fail-closed solo en sentido de 'no entrar': sin datos de seguridad => SIN_DATOS (se salta, no se inventa)."""
import time

import datos
from config import CHAINS, GUARDIAN

CERO = {"", "0x0000000000000000000000000000000000000000", "0x000000000000000000000000000000000000dead"}


def _nuevo():
    return {"resultado": "PASA", "flags": [], "vetos": [], "fuentes": [], "notas": [],
            "riesgo_venta": False, "buy_tax": 0.0, "sell_tax": 0.0, "evidencia": {}}


def _veto(r, cod, txt):
    r["flags"].append({"cod": cod, "txt": txt, "sev": "veto"})
    r["vetos"].append(txt)


def _mod(r, cod, txt):
    r["flags"].append({"cod": cod, "txt": txt, "sev": "mod"})


def _comunes(c, P, r):
    liq = c.get("liquidity") or 0
    if liq < P["min_liq"]:
        _veto(r, "liquidez", f"liquidez insuficiente: ${liq:,.0f} < ${P['min_liq']:,} (fuente {c.get('source')})")
    size = P["capital"] * P["tam_max"]
    if liq > 0 and 2 * size / liq > 0.03:
        _veto(r, "slippage", f"impacto de precio {2*size/liq:.1%} > 3% con ${size:.2f}")
    b1, s1, b6, s6 = c["buys"].get("h1", 0), c["sells"].get("h1", 0), c["buys"].get("h6", 0), c["sells"].get("h6", 0)
    if (b1 >= 15 and s1 == 0) or (b6 >= 30 and s6 == 0):
        _veto(r, "sin_ventas", f"posible honeypot: compras h1={b1}/h6={b6} y 0 ventas (DEX {c.get('dex')})")


def _solana(c, P, r):
    d = datos.rugcheck(c["contract"])
    if d is None:
        info = datos.gt_token_info(CHAINS["solana"][0], c["contract"])
        if info is None:
            r["resultado"] = "SIN_DATOS"
            r["notas"].append("RugCheck y GeckoTerminal sin respuesta: se salta el candidato (no se inventa)")
            return
        r["fuentes"].append("GeckoTerminal (respaldo; RugCheck no respondió)")
        yes = lambda x: str(x).lower() in ("yes", "true", "1")
        if yes(info.get("is_honeypot")): _veto(r, "honeypot", "GeckoTerminal marca honeypot")
        if yes(info.get("mint_authority")): _veto(r, "mint", "mint authority activa (GeckoTerminal)")
        if yes(info.get("freeze_authority")): _veto(r, "freeze", "freeze authority activa (GeckoTerminal)")
        if info.get("top10_pct") is None:
            _mod(r, "top10_desconocido", "top10 desconocido (dato desconocido no es dato seguro)")
        elif info["top10_pct"] > GUARDIAN["top10_alto_pct"]: _veto(r, "top10", f"top10 holders {info['top10_pct']:.1f}% > {GUARDIAN['top10_alto_pct']:.0f}%")
        elif info["top10_pct"] > GUARDIAN["top10_bajo_pct"]: _mod(r, "top10_moderado", f"top10 holders {info['top10_pct']:.1f}% (moderado)")
        _mod(r, "rugcheck_sin_respuesta", "RugCheck no respondió: fuente de respaldo parcial; holders y clústeres sin verificar => nunca CLEARED")
        if (info.get("dev_pct") or 0) > 25: _veto(r, "concentracion", f"dev tiene {info['dev_pct']:.1f}% > 25%")
        r["evidencia"]["gt_info"] = {k: info.get(k) for k in ("top10_pct", "dev_pct", "mint_authority", "freeze_authority", "is_honeypot")}
        return
    r["fuentes"].append("RugCheck")
    ev = r["evidencia"]
    if d.get("rugged"):
        _veto(r, "rugged", "RugCheck marca el token como rugged")
    if d.get("mintAuthority"):
        _veto(r, "mint", f"mint authority activa ({str(d['mintAuthority'])[:8]}…): puede imprimir supply")
    if d.get("freezeAuthority"):
        _veto(r, "freeze", f"freeze authority activa ({str(d['freezeAuthority'])[:8]}…): puede congelar ventas")
    pools = set()
    for m in d.get("markets") or []:
        for k in ("pubkey", "liquidityA", "liquidityB"):
            pools.add(m.get(k))
    th = d.get("topHolders") or []
    no_lp = [h for h in th if not (h.get("owner") in pools or h.get("address") in pools)]
    if no_lp:
        mayor = max(no_lp, key=lambda h: h.get("pct") or 0)
        ev["mayor_wallet_no_lp_pct"] = round(mayor.get("pct") or 0, 2)
        if (mayor.get("pct") or 0) > 20:
            _veto(r, "concentracion", f"wallet no-LP con {mayor['pct']:.1f}% del supply (> 20%)")
        elif (mayor.get("pct") or 0) > 10:
            _mod(r, "concentracion_mod", f"wallet no-LP con {mayor['pct']:.1f}% del supply")
    ins = sum((h.get("pct") or 0) for h in th if h.get("insider"))
    ev["insiders_pct"] = round(ins, 2)
    if ins > GUARDIAN["max_insiders_pct"]:
        _veto(r, "insiders", f"insiders/clúster con {ins:.1f}% del supply (> {GUARDIAN['max_insiders_pct']:.0f}%)")
    elif ins > 10:
        _mod(r, "insiders_mod", f"insiders con {ins:.1f}% del supply")
    # clúster: >=3 wallets (no-LP, top10, >=0.5% c/u) con porcentaje dentro de una ventana de 0.012 puntos
    pcts = sorted((h.get("pct") or 0) for h in no_lp[:10] if (h.get("pct") or 0) >= 0.5)
    maxg, gmin, gmax = 1, None, None
    for i in range(len(pcts)):
        j = i
        while j + 1 < len(pcts) and pcts[j + 1] - pcts[i] <= 0.012:
            j += 1
        if j - i + 1 > maxg:
            maxg, gmin, gmax = j - i + 1, pcts[i], pcts[j]
    ev["cluster_wallets_iguales"] = maxg
    if maxg >= 3:
        _veto(r, "clusters", f"{maxg} wallets del top10 con {gmin:.3f}%-{gmax:.3f}% del supply (porcentaje casi idéntico: patrón de wallets controladas)")
    elif maxg == 2:
        _mod(r, "clusters_mod", "2 wallets del top10 con porcentaje casi igual")
    mk = d.get("markets") or []
    if mk:
        lp = max((m.get("lp") or {}).get("lpLockedPct") or 0 for m in mk)
        ev["lp_bloqueada_pct"] = round(lp, 1)
        if lp < 50:
            _mod(r, "lp_libre", f"liquidez LP bloqueada solo {lp:.0f}%")
    th_n = d.get("totalHolders")
    ev["holders"] = th_n
    if th_n is None:
        _mod(r, "holders_desconocidos", "número de holders desconocido (dato desconocido no es dato seguro)")
    elif th_n < GUARDIAN["min_holders"]:
        _veto(r, "pocos_holders", f"solo {th_n} holders (< {GUARDIAN['min_holders']})")
    if not th:
        _mod(r, "top10_desconocido", "top holders desconocidos (dato desconocido no es dato seguro)")
    else:
        top10 = sum((h.get("pct") or 0) for h in no_lp[:10])
        ev["top10_no_lp_pct"] = round(top10, 2)
        if top10 > GUARDIAN["top10_alto_pct"]:
            _veto(r, "top10", f"top 10 (sin LP) con {top10:.1f}% del supply (> {GUARDIAN['top10_alto_pct']:.0f}%: riesgo alto)")
        elif top10 > GUARDIAN["top10_bajo_pct"]:
            _mod(r, "top10_moderado", f"top 10 (sin LP) con {top10:.1f}% (> {GUARDIAN['top10_bajo_pct']:.0f}%: riesgo moderado, requiere análisis)")
    sc = d.get("score_normalised")
    ev["rugcheck_score"] = sc
    if sc is None:
        _mod(r, "rugcheck_score_desconocido", "RugCheck sin score (dato desconocido no es dato seguro)")
    elif sc > GUARDIAN["rc_score_max"]:
        _veto(r, "rugcheck_score", f"RugCheck score {sc} > {GUARDIAN['rc_score_max']}")
    elif sc > GUARDIAN["rc_score_cuestionar"]:
        _mod(r, "rugcheck_score_mod", f"RugCheck score {sc}")
    ev["dev"] = d.get("creator")
    ev["dev_balance"] = d.get("creatorBalance")
    ev["liquidez_total"] = d.get("totalMarketLiquidity")
    for rk in d.get("risks") or []:
        if rk.get("level") == "danger" and rk.get("name") not in ("Low Liquidity",):
            _mod(r, "rc_riesgo", f"RugCheck: {rk.get('name')} ({rk.get('value') or ''})")


def _evm(c, P, r):
    ch = CHAINS[c["chain"]]
    cid, usa_hp = ch[2], ch[3]
    addr = c["contract"]
    gp = datos.goplus(cid, addr)
    hp = datos.honeypot_is(addr, cid) if usa_hp else None
    if gp is None and hp is None:
        info = datos.gt_token_info(ch[0], addr)
        if info is None:
            r["resultado"] = "SIN_DATOS"
            r["notas"].append("GoPlus, honeypot.is y GeckoTerminal sin datos: se salta el candidato")
            return
        r["fuentes"].append("GeckoTerminal (respaldo)")
        if str(info.get("is_honeypot")).lower() in ("yes", "true"):
            _veto(r, "honeypot", "GeckoTerminal marca honeypot")
        _mod(r, "sin_auditoria", "sin GoPlus/honeypot.is: auditoría parcial")
        return
    ev = r["evidencia"]
    if gp:
        r["fuentes"].append("GoPlus")
        one = lambda k: str(gp.get(k)) == "1"
        fl = lambda k: datos.fnum(gp.get(k))
        owner = (gp.get("owner_address") or "").lower()
        renunciado = owner in CERO
        ev["owner_renunciado"] = renunciado
        if one("is_honeypot"): _veto(r, "honeypot", "GoPlus: is_honeypot=1")
        if one("cannot_sell_all"): _veto(r, "no_vende", "GoPlus: cannot_sell_all=1 (no se puede vender todo)")
        if gp.get("is_in_dex") == "0": _veto(r, "sin_dex", "GoPlus: token sin pool en DEX")
        bt, st = fl("buy_tax") or 0.0, fl("sell_tax") or 0.0
        r["buy_tax"], r["sell_tax"] = max(r["buy_tax"], bt), max(r["sell_tax"], st)
        ev["buy_tax"], ev["sell_tax"] = bt, st
        if st > 0.30: _veto(r, "impuesto_venta", f"GoPlus: impuesto de venta {st:.0%} > 30% (restricción de venta)")
        elif st > 0.10: _mod(r, "impuesto_venta_mod", f"impuesto de venta {st:.0%}"); r["riesgo_venta"] = True
        if bt > 0.30: _veto(r, "impuesto_compra", f"GoPlus: impuesto de compra {bt:.0%} > 30%")
        elif bt > 0.10: _mod(r, "impuesto_compra_mod", f"impuesto de compra {bt:.0%}")
        peligro = [k for k in ("hidden_owner", "can_take_back_ownership", "owner_change_balance", "selfdestruct",
                               "is_blacklisted", "is_whitelisted", "transfer_pausable") if one(k)]
        if peligro and not renunciado:
            _veto(r, "permisos", f"permisos peligrosos del owner activo: {', '.join(peligro)}")
        elif peligro:
            _mod(r, "permisos_mod", f"funciones peligrosas presentes pero owner renunciado: {', '.join(peligro)}")
        if one("trading_cooldown"): _mod(r, "cooldown", "trading_cooldown activo"); r["riesgo_venta"] = True
        if gp.get("is_open_source") == "0": _mod(r, "no_verificado", "contrato no verificado (código cerrado)")
        if one("is_mintable") and not renunciado: _mod(r, "mint", "mintable con owner activo")
        for k in ("owner_percent", "creator_percent"):
            v = fl(k)
            if v is not None and v > 0.25 and not renunciado:
                _veto(r, "concentracion", f"GoPlus: {k}={v:.0%} > 25%")
        holders = gp.get("holders") or []
        ext = [h for h in holders if str(h.get("is_contract")) != "1" and str(h.get("is_locked")) != "1"
               and (h.get("address") or "").lower() not in CERO]
        pcts = [datos.fnum(h.get("percent"), 0.0) for h in ext]
        if pcts and max(pcts) > 0.20:
            _veto(r, "concentracion", f"wallet individual con {max(pcts):.0%} del supply (> 20%)")
        elif pcts and sum(sorted(pcts, reverse=True)[:5]) > 0.60:
            _mod(r, "concentracion_mod", f"top5 wallets individuales con {sum(sorted(pcts, reverse=True)[:5]):.0%}")
        lpl = gp.get("lp_holders") or []
        if lpl:
            bloq = sum(datos.fnum(h.get("percent"), 0.0) for h in lpl if str(h.get("is_locked")) == "1" or
                       (h.get("address") or "").lower() in CERO)
            ev["lp_bloqueada_pct"] = round(bloq * 100, 1)
            if bloq < 0.5:
                _mod(r, "lp_libre", f"LP bloqueada/quemada solo {bloq:.0%}")
    if hp and isinstance(hp, dict):
        r["fuentes"].append("honeypot.is")
        hr = hp.get("honeypotResult") or {}
        sim = hp.get("simulationResult") or {}
        if hp.get("simulationSuccess") is False:
            _mod(r, "sin_simulacion", "honeypot.is no pudo simular compra/venta")
        if hr.get("isHoneypot"):
            _veto(r, "honeypot", f"honeypot.is: isHoneypot=true ({hr.get('honeypotReason')})")
        bt, st = (datos.fnum(sim.get("buyTax"), 0.0) or 0.0) / 100, (datos.fnum(sim.get("sellTax"), 0.0) or 0.0) / 100
        r["buy_tax"], r["sell_tax"] = max(r["buy_tax"], bt), max(r["sell_tax"], st)
        ev["hp_sell_tax"] = st
        if st > 0.30: _veto(r, "impuesto_venta", f"honeypot.is: impuesto de venta {st:.0%} > 30%")
        elif st > 0.10: _mod(r, "impuesto_venta_mod", f"honeypot.is: impuesto de venta {st:.0%}"); r["riesgo_venta"] = True
        for f in hp.get("flags") or []:
            _mod(r, "hp_flag", f"honeypot.is flag: {f if isinstance(f, str) else f.get('flag') or f}")
    if gp is None:
        _mod(r, "sin_goplus", "GoPlus sin datos para este token")


def _cg(c, P, r):
    r["fuentes"].append("chequeo básico (CoinGecko)")
    vol = c["vol"].get("h24") or 0
    r["evidencia"]["vol24h"], r["evidencia"]["rank"] = vol, c.get("rank")
    if vol < P["cg_min_vol"]:
        _veto(r, "liquidez", f"volumen 24h ${vol:,.0f} < ${P['cg_min_vol']:,} (liquidez insuficiente)")
    r["notas"].append("moneda grande: sin contrato on-chain verificado; chequeo básico de volumen y tipo")


def revisar(c, P, cache, now_ts):
    key = f"{c['chain']}:{c['contract'].lower()}"
    ent = cache.get(key)
    if ent and now_ts - ent["ts"] < 10800 and ent["res"]["resultado"] != "SIN_DATOS":
        res = dict(ent["res"]); res["cache"] = True
        res.setdefault("veredicto", "REJECTED" if res["resultado"] == "VETO" else
                       "CHALLENGED" if any(f.get("sev") == "mod" for f in res["flags"]) else "CLEARED")
        return res
    r = _nuevo()
    try:
        if c["chain"] == "cg":
            _cg(c, P, r)
        else:
            _comunes(c, P, r)
            if not r["vetos"]:   # si ya hay veto por liquidez/ventas no gastamos llamadas
                if c["chain"] == "solana":
                    _solana(c, P, r)
                else:
                    _evm(c, P, r)
    except Exception as e:  # una fuente rota no tumba la ronda
        r["resultado"] = "SIN_DATOS"
        r["notas"].append(f"error al revisar: {type(e).__name__}: {e}")
    if r["resultado"] != "SIN_DATOS":
        r["resultado"] = "VETO" if r["vetos"] else "PASA"
        r["resumen"] = "; ".join(r["vetos"]) if r["vetos"] else (
            "sin riesgos críticos" + (f" (alertas: {', '.join(f['cod'] for f in r['flags'])})" if r["flags"] else ""))
    # Veredicto (nadie aprueba su propio trabajo): REJECTED / CHALLENGED / CLEARED
    if r["resultado"] in ("VETO", "SIN_DATOS"):
        r["veredicto"] = "REJECTED"   # sin datos = no aprobado (desconocido no es seguro)
    elif any(f.get("sev") == "mod" for f in r["flags"]):
        r["veredicto"] = "CHALLENGED"
    else:
        r["veredicto"] = "CLEARED"
    r["cache"] = False
    cache[key] = {"ts": now_ts, "res": {k: v for k, v in r.items() if k != "cache"}}
    for k in [k for k, v in cache.items() if now_ts - v["ts"] > 43200]:
        del cache[k]
    return r
