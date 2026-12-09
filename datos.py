"""Capa de datos v2 (solo lectura, APIs públicas sin llaves). Nunca firma ni envía transacciones.
Fuentes: GeckoTerminal, DexScreener, CoinGecko, RugCheck (Solana), GoPlus y honeypot.is (EVM)."""
import json
import os
import time
from datetime import datetime, timezone

import requests

from config import CHAINS, GT2CAN, DS2CAN

GT = "https://api.geckoterminal.com/api/v2"
DS = "https://api.dexscreener.com"
CG = "https://api.coingecko.com/api/v3"
HEADERS = {"Accept": "application/json", "User-Agent": "mesa-ceo-v2-paper/1.0"}
INTERVALOS = {"gt": 2.2, "ds": 0.25, "cg": 3.0, "rc": 0.8, "gp": 0.8, "hp": 0.8}
_last = {}
STATS = {}   # host -> {"ok":n, "fallo":n, "429":n}
FALLOS = []  # registros de fallos HTTP agotados
DEADLINE = None  # epoch; get() no espera ni reintenta más allá
FALLOS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "http_fallos.jsonl")


def _log_fallo(url, host, motivo):
    rec = {"hora": datetime.now(timezone.utc).isoformat(), "host": host, "url": url, "motivo": motivo}
    FALLOS.append(rec)
    try:
        with open(FALLOS_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def set_deadline(ts):
    global DEADLINE
    DEADLINE = ts


MAJOR_SYMBOLS = {"SOL", "WSOL", "USDC", "USDT", "WETH", "ETH", "CBBTC", "WBTC", "BTC", "DAI", "WBNB", "BNB",
                 "WAVAX", "AVAX", "WMATIC", "MATIC", "POL", "WPOL", "JUPSOL", "JITOSOL", "MSOL", "BSOL", "USDS",
                 "PYUSD", "EURC", "CBETH", "WSTETH", "USD1", "FDUSD", "USDE", "BUSD", "USDC.E", "USDBC"}
WINDOWS = ("m5", "m15", "m30", "h1", "h6", "h24")


def _st(host, k):
    d = STATS.setdefault(host, {"ok": 0, "fallo": 0, "429": 0})
    d[k] += 1


def get(url, host, params=None, tries=3, timeout=15):
    delay = 3.0
    tries = max(1, min(int(tries), 3))  # máx 2 reintentos (3 intentos)
    for _ in range(tries):
        if DEADLINE is not None and time.time() >= DEADLINE:
            _st(host, "fallo")
            return None
        espera = INTERVALOS[host] - (time.time() - _last.get(host, 0))
        if DEADLINE is not None:
            queda = DEADLINE - time.time()
            if queda <= 0.2:
                _st(host, "fallo")
                return None
            espera = min(espera, queda - 0.2)
            timeout = min(timeout, max(2.0, queda - 0.2))
        if espera > 0:
            time.sleep(espera)
        _last[host] = time.time()
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
        except Exception:
            _st(host, "fallo")
            if DEADLINE is not None and time.time() + delay >= DEADLINE:
                return None
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code == 429 or r.status_code >= 500:
            _st(host, "429" if r.status_code == 429 else "fallo")
            if DEADLINE is not None and time.time() + delay >= DEADLINE:
                return None
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code != 200:
            _st(host, "fallo")
            _log_fallo(url, host, f"HTTP {r.status_code}")
            return None
        try:
            data = r.json()
        except ValueError:
            _st(host, "fallo")
            return None
        _st(host, "ok")
        return data
    _log_fallo(url, host, "reintentos agotados")
    return None


def fnum(x, default=None):
    try:
        if x is None or x == "":
            return default
        return float(x)
    except (TypeError, ValueError):
        return default


def parse_iso(s):
    if not s:
        return None
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


# ------------------------------------------------------------ GeckoTerminal
def _norm_gt_pool(net, p):
    a = p.get("attributes", {}) or {}
    rel = p.get("relationships", {}) or {}
    base_id = (rel.get("base_token", {}).get("data") or {}).get("id", "")
    base_addr = base_id.split("_", 1)[1] if "_" in base_id else base_id
    parts = [s.strip() for s in (a.get("name") or "").split(" / ")]
    sym = parts[0] if parts else ""
    if (sym or "").upper() in MAJOR_SYMBOLS or not base_addr:
        return None
    tx = a.get("transactions", {}) or {}
    vol = a.get("volume_usd", {}) or {}
    pc = a.get("price_change_percentage", {}) or {}
    t = lambda w, k: int(((tx.get(w) or {}).get(k)) or 0)
    created = parse_iso(a.get("pool_created_at"))
    return {
        "chain": GT2CAN.get(net, net), "pool": a.get("address"), "contract": base_addr, "token": sym,
        "name": sym, "inverted": False, "price": fnum(a.get("base_token_price_usd")),
        "liquidity": fnum(a.get("reserve_in_usd"), 0.0),
        "mcap": fnum(a.get("market_cap_usd")) or fnum(a.get("fdv_usd")),
        "fdv": fnum(a.get("fdv_usd")), "mcap_real": fnum(a.get("market_cap_usd")),
        "created_at": created.isoformat() if created else None,
        "vol": {w: fnum(vol.get(w), 0.0) for w in WINDOWS},
        "buys": {w: t(w, "buys") for w in WINDOWS}, "sells": {w: t(w, "sells") for w in WINDOWS},
        "pc": {w: fnum(pc.get(w)) for w in WINDOWS},
        "dex": ((rel.get("dex") or {}).get("data") or {}).get("id"),
        "source": "geckoterminal", "establecida": False, "info": None,
    }


def gt_pools(net, kind, pages=(1,)):
    out = []
    for page in pages:
        data = get(f"{GT}/networks/{net}/{kind}", "gt", params={"page": page})
        if not data or "data" not in data:
            break
        for p in data["data"]:
            c = _norm_gt_pool(net, p)
            if c:
                out.append(c)
    return out


def gt_pool(net, pool):
    data = get(f"{GT}/networks/{net}/pools/{pool}", "gt")
    if data and "data" in data:
        return _norm_gt_pool(net, data["data"])
    return None


def gt_ohlcv(net, pool, unidad="minute", aggregate=5, limit=100, before=None):
    """Velas cronológicas [(ts,o,h,l,c,v)]. unidad: 'minute' u 'hour'."""
    data = get(f"{GT}/networks/{net}/pools/{pool}/ohlcv/{unidad}", "gt",
               params=dict({"aggregate": aggregate, "limit": limit, "currency": "usd"}, **({"before_timestamp": before} if before else {})))
    if not data:
        return []
    lst = (((data.get("data") or {}).get("attributes") or {}).get("ohlcv_list")) or []
    out = []
    for r in lst:
        try:
            out.append((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5])))
        except (TypeError, ValueError, IndexError):
            continue
    out.sort(key=lambda r: r[0])
    return out


def gt_token_info(net, contract):
    data = get(f"{GT}/networks/{net}/tokens/{contract}/info", "gt")
    if not data or "data" not in data:
        return None
    a = data["data"].get("attributes", {}) or {}
    h = a.get("holders") or {}
    dist = h.get("distribution_percentage") or {}
    return {"top10_pct": fnum(dist.get("top_10")), "holders_count": h.get("count"),
            "dev_pct": fnum(a.get("developer_holding_percentage")),
            "mint_authority": a.get("mint_authority"), "freeze_authority": a.get("freeze_authority"),
            "is_honeypot": a.get("is_honeypot"), "gt_score": fnum(a.get("gt_score")),
            "categories": a.get("categories"), "websites": a.get("websites"),
            "twitter": a.get("twitter_handle"), "description": a.get("description")}


# ------------------------------------------------------------ DexScreener
def _norm_ds_pair(p):
    chain = DS2CAN.get(p.get("chainId"))
    if not chain:
        return None
    base = p.get("baseToken") or {}
    sym = base.get("symbol", "")
    if (sym or "").upper() in MAJOR_SYMBOLS:
        return None
    tx, vol, pc = p.get("txns") or {}, p.get("volume") or {}, p.get("priceChange") or {}
    cm = p.get("pairCreatedAt")
    created = datetime.fromtimestamp(cm / 1000, tz=timezone.utc).isoformat() if cm else None
    t = lambda w, k: int(((tx.get(w) or {}).get(k)) or 0)
    ws = ("m5", "h1", "h6", "h24")
    return {
        "chain": chain, "pool": p.get("pairAddress"), "contract": base.get("address"), "token": sym,
        "name": base.get("name") or sym, "inverted": False, "price": fnum(p.get("priceUsd")),
        "liquidity": fnum((p.get("liquidity") or {}).get("usd"), 0.0),
        "mcap": fnum(p.get("marketCap")) or fnum(p.get("fdv")), "fdv": fnum(p.get("fdv")),
        "mcap_real": fnum(p.get("marketCap")), "created_at": created,
        "vol": {w: fnum(vol.get(w), 0.0) for w in ws},
        "buys": {w: t(w, "buys") for w in ws}, "sells": {w: t(w, "sells") for w in ws},
        "pc": {w: fnum(pc.get(w)) for w in ws}, "dex": p.get("dexId"),
        "source": "dexscreener", "establecida": False, "info": p.get("info"),
    }


def ds_token_pairs(chain, contract):
    ds_id = CHAINS[chain][1]
    data = get(f"{DS}/token-pairs/v1/{ds_id}/{contract}", "ds")
    if not isinstance(data, list):
        return []
    out = []
    for p in data:
        if ((p.get("baseToken") or {}).get("address") or "").lower() != (contract or "").lower():
            continue
        c = _norm_ds_pair(p)
        if c:
            out.append(c)
    out.sort(key=lambda c: c["liquidity"] or 0, reverse=True)
    return out


def ds_buscar(q):
    """Búsqueda de pares en DexScreener (una consulta por categoría). Solo pares de Solana y con el token como base."""
    data = get(f"{DS}/latest/dex/search", "ds", params={"q": q})
    out = []
    for p in ((data or {}).get("pairs") or []) if isinstance(data, dict) else []:
        if p.get("chainId") != "solana":
            continue
        c = _norm_ds_pair(p)
        if c and c.get("contract"):
            out.append(c)
    return out


def ds_listas():
    """Tokens destacados de DexScreener (boosts y perfiles) en nuestras 8 cadenas: [(cadena, token)]."""
    out, vistos = [], set()
    for path in ("/token-boosts/top/v1", "/token-boosts/latest/v1", "/token-profiles/latest/v1"):
        data = get(DS + path, "ds")
        if isinstance(data, list):
            for t in data:
                ch = DS2CAN.get(t.get("chainId"))
                addr = t.get("tokenAddress")
                if ch and addr and (ch, addr.lower()) not in vistos:
                    vistos.add((ch, addr.lower()))
                    out.append((ch, addr))
    return out


# ------------------------------------------------------------ CoinGecko
def cg_markets():
    d = get(f"{CG}/coins/markets", "cg", params={
        "vs_currency": "usd", "order": "market_cap_desc", "per_page": 150, "page": 1,
        "price_change_percentage": "1h,24h,7d"})
    return d if isinstance(d, list) else None


def cg_coin(cid):
    return get(f"{CG}/coins/{cid}", "cg", params={
        "localization": "false", "tickers": "false", "community_data": "false",
        "developer_data": "false", "sparkline": "false"})


def cg_ohlc(cid, days=1):
    """Velas de 30 min (days=1). CoinGecko no trae volumen: se devuelve 0."""
    d = get(f"{CG}/coins/{cid}/ohlc", "cg", params={"vs_currency": "usd", "days": days})
    out = []
    for r in d or []:
        try:
            out.append((int(r[0] // 1000), float(r[1]), float(r[2]), float(r[3]), float(r[4]), 0.0))
        except (TypeError, ValueError, IndexError):
            continue
    out.sort(key=lambda r: r[0])
    return out


def cg_prices(ids):
    if not ids:
        return {}
    d = get(f"{CG}/simple/price", "cg", params={"vs_currencies": "usd", "ids": ",".join(ids)})
    return {k: v.get("usd") for k, v in (d or {}).items() if isinstance(v, dict)}


# ------------------------------------------------------------ Seguridad
def rugcheck(mint):
    return get(f"https://api.rugcheck.xyz/v1/tokens/{mint}/report", "rc", tries=2, timeout=25)


def goplus(chain_id, addr):
    d = get(f"https://api.gopluslabs.io/api/v1/token_security/{chain_id}", "gp",
            params={"contract_addresses": addr}, tries=2)
    if isinstance(d, dict) and d.get("code") == 1:
        res = (d.get("result") or {}).get(addr.lower())
        return res or None
    return None


def honeypot_is(addr, chain_id):
    return get("https://api.honeypot.is/v2/IsHoneypot", "hp",
               params={"address": addr, "chainID": chain_id}, tries=2)


# ------------------------------------------------------------ Precio actual
def precio_actual(pos):
    """Precio actual de una posición abierta. DexScreener primero; respaldo GeckoTerminal."""
    if pos["chain"] == "cg":
        cid = pos["contract"][3:]
        return cg_prices([cid]).get(cid)
    pairs = ds_token_pairs(pos["chain"], pos["contract"])
    for d in pairs:
        if (d.get("pool") or "").lower() == (pos.get("pool") or "").lower() and d.get("price"):
            return d["price"]
    if pairs and pairs[0].get("price"):
        return pairs[0]["price"]
    c = gt_pool(CHAINS[pos["chain"]][0], pos["pool"])
    return (c or {}).get("price")
