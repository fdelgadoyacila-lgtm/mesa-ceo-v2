"""El Investigador v2 — hechos (verificables en APIs) vs rumores. Datos: CoinGecko (monedas grandes),
DexScreener y GeckoTerminal (DEX): capitalización, FDV, antigüedad, links/redes, desbloqueos si hay datos.
No tiene veto: sus alertas bajan la clase A->B; nunca inventa un dato que la API no entregó."""
import datos
from cazador import edad_min, narrativa
from config import CHAINS

CAT_SECTOR = (("meme", "memecoin"), ("artificial", "ai"), ("ai ", "ai"), ("defi", "defi"), ("decentralized finance", "defi"),
              ("gaming", "gaming"), ("metaverse", "gaming"), ("layer 1", "infra"), ("layer 2", "infra"),
              ("infrastructure", "infra"), ("oracle", "infra"), ("interoperability", "infra"), ("rollup", "infra"))


def _sector_por_categorias(cats):
    for cat in cats or []:
        lc = (cat or "").lower()
        for k, s in CAT_SECTOR:
            if k in lc:
                return s
    return None


def investigar(c, P, cache, now, now_ts):
    r = {"hechos": [], "rumores": [], "flags": [], "links": {}, "unlock": None, "fuentes": [],
         "sector": c.get("sector"), "narrativa": c.get("narrativa")}
    try:
        if c.get("establecida"):
            _cg(c, r, cache, now_ts)
        else:
            _dex(c, r, cache, now_ts, now)
    except Exception as e:
        r["rumores"].append(f"investigación incompleta ({type(e).__name__})")
    mc, fdv = c.get("mcap_real") or c.get("mcap"), c.get("fdv")
    if mc and fdv and mc > 0:
        ratio = fdv / mc
        r["hechos"].append(f"mcap ${mc:,.0f}, FDV ${fdv:,.0f} (FDV/mcap {ratio:.1f}x)")
        if ratio > 5:
            r["flags"].append(f"FDV {ratio:.1f}x el mcap: mucha oferta aún no circulante (riesgo de dilución)")
    elif mc:
        r["hechos"].append(f"mcap/FDV ${mc:,.0f}")
    r["resumen"] = ("; ".join(r["hechos"][:3]) or "sin hechos") + (f" | alertas: {len(r['flags'])}" if r["flags"] else "")
    return r


def _dex(c, r, cache, now_ts, now):
    a = edad_min(c.get("created_at"), now)
    if a is not None:
        r["hechos"].append(f"pool creado hace {a/60:.1f} h en {c['dex']} ({c['chain']})")
        if a < 120:
            r["flags"].append(f"pool de solo {a:.0f} min: historial muy corto")
    key = f"{c['chain']}:{c['contract'].lower()}"
    ent = cache.get(key)
    info = None
    if ent and now_ts - ent["ts"] < 21600:
        info = ent["info"]
    else:
        info = c.get("info")
        if info is None:
            pairs = datos.ds_token_pairs(c["chain"], c["contract"])
            if pairs:
                info = pairs[0].get("info") or {}
                r["fuentes"].append("DexScreener")
        if info is None or not (info.get("websites") or info.get("socials")):
            g = datos.gt_token_info(CHAINS[c["chain"]][0], c["contract"])
            if g:
                r["fuentes"].append("GeckoTerminal")
                info = info or {}
                if g.get("websites"):
                    info["websites"] = [{"url": u} for u in g["websites"]]
                if g.get("twitter"):
                    info.setdefault("socials", []).append({"type": "twitter", "url": g["twitter"]})
                info["categories"] = g.get("categories")
        cache[key] = {"ts": now_ts, "info": info}
    info = info or {}
    webs = [w.get("url") for w in info.get("websites") or [] if w.get("url")]
    socs = [s.get("type") for s in info.get("socials") or []]
    r["links"] = {"web": webs[:1], "redes": socs}
    if webs or socs:
        r["hechos"].append(f"links: web={'sí' if webs else 'no'}, redes={','.join(socs) or 'no'} (declarados en DexScreener, no auditados)")
    else:
        r["flags"].append("sin sitio web ni redes declaradas")
    sec = _sector_por_categorias(info.get("categories"))
    if sec:
        r["sector"] = sec
    r["rumores"].append("figura en listas de DexScreener (boosts/trending): atención pagada o de mercado, no es un hecho sobre el proyecto")
    r["unlock"] = "sin datos de desbloqueos para tokens DEX"


def _cg(c, r, cache, now_ts):
    cid = c["contract"][3:]
    ent = cache.get(c["contract"])
    d = ent["d"] if ent and now_ts - ent["ts"] < 43200 else None
    if d is None:
        d = datos.cg_coin(cid)
        if d:
            cache[c["contract"]] = {"ts": now_ts, "d": {
                "categories": d.get("categories"), "genesis_date": d.get("genesis_date"),
                "links": {"web": (d.get("links") or {}).get("homepage"), "tw": (d.get("links") or {}).get("twitter_screen_name")},
                "md": {k: (d.get("market_data") or {}).get(k) for k in ("circulating_supply", "total_supply", "max_supply")},
            }}
            d = cache[c["contract"]]["d"]
            r["fuentes"].append("CoinGecko")
    if not d:
        r["rumores"].append("CoinGecko no devolvió ficha; sin datos de proyecto")
        return
    cats = d.get("categories") or []
    sec = _sector_por_categorias(cats)
    r["sector"] = sec or "establecida"
    if cats:
        r["hechos"].append("categorías: " + ", ".join(cats[:3]))
    if d.get("genesis_date"):
        r["hechos"].append(f"génesis {d['genesis_date']}")
    lk = d.get("links") or {}
    r["links"] = {"web": [w for w in (lk.get("web") or []) if w][:1], "twitter": lk.get("tw")}
    md = d.get("md") or {}
    circ, tot, mx = md.get("circulating_supply"), md.get("total_supply"), md.get("max_supply")
    ref = mx or tot
    if circ and ref:
        pct = circ / ref
        r["unlock"] = f"circulante {pct:.0%} del {'máximo' if mx else 'total'} (CoinGecko; sin calendario de desbloqueos)"
        r["hechos"].append(r["unlock"])
        if pct < 0.4:
            r["flags"].append(f"solo {pct:.0%} de la oferta circula: posibles desbloqueos futuros")
    else:
        r["unlock"] = "sin datos de oferta máxima"
