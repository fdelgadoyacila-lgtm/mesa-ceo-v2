"""El Cazador v2 — explora 8 cadenas (GeckoTerminal + DexScreener) y el top 150 de CoinGecko.
Entrega hasta N candidatos prioritarios + reserva, rotando para no repetir siempre los mismos."""
import re
from datetime import datetime, timezone
import time

import datos
from config import CHAINS, CHAIN_ORDER, SOLO_SOLANA

_STABLES = {"usdt", "usdc", "dai", "usde", "fdusd", "tusd", "usdd", "pyusd", "usds", "usdg", "usd1", "gusd",
            "usdp", "frax", "lusd", "susd", "eurc", "eurs", "usdy", "usdtb", "buidl", "usdf", "rlusd", "bfusd",
            "usdt0", "paxg", "xaut", "usdx", "crvusd", "ustb", "usyc", "usdo", "usdh", "usdai", "reusd"}
_BAD_WORDS = ("wrapped", "staked", "wrap ", "bridged", "restaked", "liquid staking", "usd stablecoin",
              "stablecoin", "tokenized")
NARRATIVAS = {
    "perro": ("dog", "doge", "inu", "shib", "puppy", "wif", "bonk", "pup", "woof"),
    "rana": ("pepe", "frog", "kek", "pepi"),
    "gato": ("cat", "kitty", "meow", "mog", "popcat", "neko"),
    "politica": ("trump", "maga", "biden", "melania", "elon", "musk"),
    "ia": ("gpt", "agent", "neural", "grok", "openai", "deepseek"),
    "navidad": ("xmas", "santa", "christmas", "noel"),
}


def edad_min(created_iso, now=None):
    d = datos.parse_iso(created_iso)
    if not d:
        return None
    return ((now or datetime.now(timezone.utc)) - d).total_seconds() / 60.0


def narrativa(c):
    s = f"{c.get('token','')} {c.get('name','')}".lower()
    toks = re.findall(r"[a-z]+", s)
    for tag, kws in NARRATIVAS.items():
        for k in kws:
            if k in s and len(k) >= 3:
                return tag
        if tag == "ia" and "ai" in toks:
            return tag
    return None


CATEGORIAS = {
    "memecoin": ("meme", "pepe", "doge", "inu", "shib", "bonk", "wif", "cat", "dog", "frog", "pump"),
    "ia": (" ai ", "ai agent", "gpt", "agent", "neural", "grok", "openai", "deepseek", "intelligence"),
    "defi": ("defi", "swap", "lend", "stake", "liquid", "yield", "dex", "finance", "protocol"),
    "gaming": ("game", "gaming", "play", "arcade", "metaverse"),
    "infraestructura": ("oracle", "infra", "rpc", "bridge", "data", "storage", "network", "compute"),
}
CONSOLIDADO_MIN_LIQ = 1_000_000
CONSOLIDADO_MIN_DIAS = 30


def categoria(c, now=None):
    """Categoría del token SOLO si hay dato: etiquetas de DexScreener (info.tags / labels) o palabras del nombre/símbolo,
    o 'consolidado' si el pool tiene >30 días y >$1M de liquidez. Sin dato => 'desconocida' (no se inventa)."""
    info = c.get("info") or {}
    etq = []
    if isinstance(info, dict):
        etq = [str(x).lower() for x in (info.get("tags") or []) + (info.get("labels") or []) if isinstance(x, str)]
    texto = " " + " ".join([str(c.get("token") or ""), str(c.get("name") or "")] + etq).lower() + " "
    for cat in ("ia", "gaming", "defi", "infraestructura", "memecoin"):
        if any(k in texto for k in CATEGORIAS[cat]):
            return cat
    if (c.get("contract") or "").lower().endswith("pump"):
        return "memecoin"
    a = edad_min(c.get("created_at"), now)
    if a is not None and a >= CONSOLIDADO_MIN_DIAS * 1440 and float(c.get("liquidity") or 0) >= CONSOLIDADO_MIN_LIQ:
        return "consolidado"
    return "desconocida"


def sector_previo(c, now=None):
    if c.get("establecida"):
        return "establecida"
    if narrativa(c) and narrativa(c) != "ia":
        return "memecoin"
    if c["chain"] == "solana" and (c.get("contract") or "").lower().endswith("pump"):
        return "memecoin"
    if narrativa(c) == "ia":
        return "ai"
    a = edad_min(c.get("created_at"), now)
    if a is not None and a < 48 * 60:
        return "nuevo_lanzamiento"
    mc = c.get("mcap") or 0
    return "microcap" if mc and mc < 10_000_000 else "otros"


def _excluido_cg(m):
    sym = (m.get("symbol") or "").lower()
    cid = (m.get("id") or "").lower()
    name = (m.get("name") or "").lower()
    if sym in _STABLES or (sym.startswith(("usd", "fd")) and len(sym) <= 6):
        return True
    if any(w in name for w in _BAD_WORDS) or any(w in cid for w in ("wrapped", "staked", "wsteth", "weth", "wbtc", "steth", "reth", "cbeth", "cbbtc")):
        return True
    px = m.get("current_price")
    if px and 0.90 <= px <= 1.20 and abs(m.get("price_change_percentage_24h_in_currency") or 0) < 2.0 \
            and (abs(m.get("price_change_percentage_7d_in_currency") or 0) < 5.0 or
                 any(w in (cid + name) for w in ("heloc", "figure", "lending", "yield", "interest"))):
        return True
    return False


def cg_candidatos(markets):
    out = []
    for m in markets or []:
        try:
            if _excluido_cg(m) or not m.get("current_price") or m.get("id") in ("bitcoin", "ethereum"):
                continue
            pc = {"h1": m.get("price_change_percentage_1h_in_currency"),
                  "h24": m.get("price_change_percentage_24h_in_currency"),
                  "h7d": m.get("price_change_percentage_7d_in_currency")}
            out.append({
                "chain": "cg", "contract": f"cg:{m['id']}", "token": (m.get("symbol") or "").upper(),
                "name": m.get("name"), "pool": f"cg:{m['id']}", "inverted": False,
                "price": float(m["current_price"]), "liquidity": float(m.get("total_volume") or 0),
                "mcap": m.get("market_cap"), "fdv": m.get("fully_diluted_valuation"), "mcap_real": m.get("market_cap"),
                "created_at": None, "vol": {"h24": float(m.get("total_volume") or 0)},
                "buys": {}, "sells": {}, "pc": pc, "dex": "coingecko", "source": "coingecko",
                "establecida": True, "info": None, "rank": m.get("market_cap_rank"),
            })
        except Exception:
            continue
    return out


def explorar(state, P, ronda, now, nuevas_cadenas=4, deadline=None):
    """Junta candidatos. Devuelve (cands, info) con info = cadenas exploradas, fuentes, markets de CG."""
    seen = {}
    por_cadena = {ch: 0 for ch in CHAIN_ORDER}
    fuentes = []

    def queda(margen=6):
        return deadline is None or time.time() < deadline - margen

    def add(c):
        if not c or not c.get("contract"):
            return False
        if c.get("chain") not in CHAIN_ORDER and c.get("chain") != "cg":   # etapa Solana: descarta otras cadenas
            return False
        key = (c["chain"], c["contract"].lower())
        if key in seen:
            return False
        c.setdefault("ts_datos", time.time())
        c["categoria"] = categoria(c, now)
        seen[key] = c
        por_cadena[c["chain"]] = por_cadena.get(c["chain"], 0) + 1
        return True

    pages = (1, 2) if state.get("relax", 0) >= 2 and queda(40) else (1,)
    n_gt = 0
    for ch in CHAIN_ORDER:
        if not queda(8):
            break
        lst = datos.gt_pools(CHAINS[ch][0], "trending_pools", pages=pages)
        n_gt += len(lst)
        for c in lst:
            add(c)
    for i in range(nuevas_cadenas):
        if not queda(8):
            break
        ch = CHAIN_ORDER[(ronda * nuevas_cadenas + i) % len(CHAIN_ORDER)]
        lst = datos.gt_pools(CHAINS[ch][0], "new_pools", pages=(1,))
        n_gt += len(lst)
        for c in lst:
            add(c)
    fuentes.append(f"GeckoTerminal:{n_gt} pools")
    if SOLO_SOLANA:
        # Cazador Solana, TODAS las categorías: top pools por VOLUMEN (páginas rotando cada ronda)
        pg = 1 + ronda % 3                       # rotación 1 -> 2 -> 3 -> 1
        vol = datos.gt_pools("solana", "pools", pages=(pg,)) if queda(10) else []
        n_v = 0
        for c in vol:
            c["origen"] = f"gt_top_volumen_p{pg}"
            n_v += add(c)
        fuentes.append(f"GeckoTerminal top volumen (pág {pg}): {len(vol)} pools, {n_v} nuevos")

    # DexScreener: boosts/perfiles. Prioriza tokens no vistos y cadenas con pocos candidatos.
    listas = datos.ds_listas() if queda(8) else []
    vistos = state.get("vistos", {})
    listas.sort(key=lambda t: (por_cadena.get(t[0], 0), (t[0], t[1].lower()) in {tuple(k.split("|", 1)) for k in vistos}))
    n_ds = 0
    for ch, addr in listas:
        if n_ds >= 10 or not queda(6):
            break
        if (ch, addr.lower()) in seen:
            continue
        pairs = datos.ds_token_pairs(ch, addr)
        if pairs and add(pairs[0]):
            n_ds += 1
    fuentes.append(f"DexScreener:{len(listas)} listados, {n_ds} nuevos")
    if SOLO_SOLANA:
        # DexScreener: búsqueda por categoría, rotando una categoría por ronda
        consultas = [("memecoin", "memecoin solana"), ("defi", "defi solana"), ("ia", "ai solana"),
                     ("gaming", "gaming solana"), ("infraestructura", "infrastructure solana"), ("consolidado", "solana usdc")]
        cat_q, q = consultas[ronda % len(consultas)]
        n_b = 0
        for c in (datos.ds_buscar(q) if queda(10) else []):
            c["origen"] = f"ds_busqueda:{cat_q}"
            n_b += add(c)
        fuentes.append(f"DexScreener búsqueda '{q}': {n_b} nuevos")

    markets = datos.cg_markets()
    cg = [] if SOLO_SOLANA else cg_candidatos(markets)   # etapa Solana: CoinGecko solo para el régimen de mercado
    for c in cg:
        add(c)
    fuentes.append(f"CoinGecko:{len(markets) if markets else 0} monedas ({len(cg)} elegibles)" if markets
                   else "CoinGecko: SIN RESPUESTA")
    por_cadena["cg"] = len(cg)
    return list(seen.values()), {"cadenas": por_cadena, "fuentes": fuentes, "markets": markets}


def filtro_barato(c, P, relax=0):
    """(pasa, categoria, motivo). Solo criterios de ejecución/calidad mínima; nada de seguridad."""
    if not c.get("price"):
        return False, "sin_precio", "sin precio"
    if c.get("establecida"):
        pc = c["pc"]
        if (pc.get("h1") or 0) <= 0 or (pc.get("h24") or 0) <= 0:
            return False, "cg_sin_momentum", "1h/24h no suben"
        if pc.get("h7d") is None or pc["h7d"] < -15:
            return False, "cg_sin_momentum", f"7d {pc.get('h7d')} < -15%"
        return True, "", ""
    f = 0.7 ** relax   # relajación solo de criterios de actividad (nunca liquidez ni seguridad)
    if (c.get("liquidity") or 0) < P["min_liq"]:
        return False, "liquidez", f"liquidez ${c.get('liquidity') or 0:,.0f} < ${P['min_liq']:,}"
    mc = c.get("mcap")
    if mc and (mc < P["mcap_min"] or mc > P["mcap_max"]):
        return False, "mcap", f"mcap ${mc:,.0f} fuera de rango"
    if (c["vol"].get("h24") or 0) < P["min_vol24"] * f:
        return False, "volumen", f"vol24h ${c['vol'].get('h24') or 0:,.0f} bajo"
    tx = (c["buys"].get("h1", 0) + c["sells"].get("h1", 0))
    if tx < P["min_tx_h1"] * f:
        return False, "actividad", f"solo {tx} operaciones en 1h"
    return True, "", ""


def nota(c, now=None):
    """Nota 1-10 (momentum, presión compradora, volumen inusual, novedad). Sesgo agresivo."""
    pc = c["pc"]
    if c.get("establecida"):
        s = 5.0 + sum(0.5 for k in ("h1", "h24", "h7d") if (pc.get(k) or 0) > 0)
        s += 0.5 if (pc.get("h24") or 0) > 5 else 0
        return round(min(10.0, s), 2), f"CG: 1h {pc.get('h1') or 0:+.1f}% 24h {pc.get('h24') or 0:+.1f}% 7d {pc.get('h7d') or 0:+.1f}%"
    s, why = 4.0, []
    b5, s5, b1, s1 = c["buys"].get("m5", 0), c["sells"].get("m5", 0), c["buys"].get("h1", 0), c["sells"].get("h1", 0)
    h1v, m5v = c["vol"].get("h1") or 0, c["vol"].get("m5") or 0
    spike = (m5v / (h1v / 12.0)) if h1v > 0 else 0
    if spike >= 3: s += 1.5; why.append(f"pico vol 5m x{spike:.1f}")
    elif spike >= 1.5: s += 0.75; why.append(f"vol 5m x{spike:.1f}")
    if b5 + s5 > 0:
        if b5 > s5: s += 1.0; why.append(f"compras>ventas 5m ({b5}/{s5})")
        else: s -= 0.5
    if b1 + s1 > 0:
        r = b1 / (b1 + s1)
        if r >= 0.55: s += 0.75; why.append(f"compras 1h {r:.0%}")
        elif r < 0.45: s -= 0.75
    for k, lo, hi, dl in (("m5", 0, 5, 0.5), ("h1", 0, 15, 0.5)):
        v = pc.get(k)
        if v is not None:
            if v >= hi: s += 1.25; why.append(f"{k} +{v:.1f}%")
            elif v > lo: s += dl
            elif v <= -hi: s -= 1.0
    if (pc.get("h6") or 0) >= 30: s += 0.5; why.append(f"6h +{pc['h6']:.0f}%")
    if (c.get("liquidity") or 0) >= 50_000: s += 0.5
    a = edad_min(c.get("created_at"), now)
    if a is not None and 30 <= a <= 720: s += 0.5; why.append(f"pool joven {a/60:.1f}h")
    return round(max(1.0, min(10.0, s)), 2), "; ".join(why) or "sin señales fuertes"


def seleccionar(cands, state, P, ronda, now, tenidos, cooldowns, vetados):
    """Aplica filtros baratos y rota. Devuelve (prioritarios, reserva, rechazos, razones)."""
    relax = state.get("relax", 0)
    razones, rechazos, prelim = {}, [], []
    vistos = state.setdefault("vistos", {})

    def rech(c, cat, motivo):
        razones[cat] = razones.get(cat, 0) + 1
        if cat in ("vetado", "cooldown", "en_cartera"):
            return
        rechazos.append((c, "cazador", cat, motivo))

    for c in cands:
        c["sector"] = sector_previo(c, now)
        c["narrativa"] = narrativa(c)
        key = c["contract"].lower()
        if key in vetados:
            rech(c, "vetado", "en lista negra"); continue
        if key in tenidos:
            rech(c, "en_cartera", "ya en cartera"); continue
        if key in cooldowns:
            rech(c, "cooldown", "cooldown tras cierre"); continue
        ok, cat, why = filtro_barato(c, P, relax)
        if not ok:
            rech(c, cat, why); continue
        sc, why_sc = nota(c, now)
        # rotación: penaliza lo ya mostrado en las últimas 6 rondas sin operarse
        k = f"{c['chain']}|{key}"
        v = vistos.get(k)
        pen = 0.0
        if v and ronda - v["ult"] <= 6:
            pen = min(2.0, 0.5 * v["veces"])
        c["score_cazador"], c["motivo_cazador"], c["penal_rotacion"] = sc, why_sc, pen
        c["ajustada"] = sc - pen
        prelim.append(c)
    prelim.sort(key=lambda c: c["ajustada"], reverse=True)

    prio, reserva = [], []
    cnt, cg_n = {}, 0
    for c in prelim:
        if len(prio) >= P["n_candidatos"]:
            break
        if c["chain"] == "cg":
            if cg_n >= P["max_cg"]:
                continue
        elif cnt.get(c["chain"], 0) >= 2:
            continue
        prio.append(c)
        cnt[c["chain"]] = cnt.get(c["chain"], 0) + 1
        cg_n += 1 if c["chain"] == "cg" else 0
    ids = {id(c) for c in prio}
    for c in prelim:
        if id(c) not in ids and len(reserva) < P["n_reserva"]:
            reserva.append(c)
    for c in prio:
        k = f"{c['chain']}|{c['contract'].lower()}"
        v = vistos.get(k)
        if v and ronda - v["ult"] <= 6:
            v["veces"] += 1
        else:
            v = {"veces": 1}
        v["ult"] = ronda
        vistos[k] = v
    for k in [k for k, v in vistos.items() if ronda - v["ult"] > 24]:
        del vistos[k]
    return prio, reserva, rechazos, razones, len(prelim)
