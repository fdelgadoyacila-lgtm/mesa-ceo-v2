"""Cliente mínimo del RPC de Solana (solo lectura + simulate + send). Sin claves aquí."""
import time
import requests

from .ajustes import RPC_URLS


def llamar(metodo, params, tries=4, timeout=25):
    """Rota entre el RPC principal y los de respaldo ante error o rate limit."""
    err = None
    for i in range(tries):
        url = RPC_URLS[i % len(RPC_URLS)]
        try:
            r = requests.post(url, json={"jsonrpc": "2.0", "id": 1, "method": metodo, "params": params}, timeout=timeout)
            if r.status_code == 429:
                err = "429 rate limit"; time.sleep(2 + 3 * i); continue
            d = r.json()
            if "error" in d:
                if metodo in ("sendTransaction",):
                    raise RuntimeError(f"RPC {metodo}: {d['error']}")
                err = f"{url}: {d['error']}"; continue
            return d["result"]
        except (requests.RequestException, ValueError) as e:
            err = f"{type(e).__name__}: {e}"; time.sleep(1 + 2 * i)
    raise RuntimeError(f"RPC {metodo} falló: {err}")


def saldo_sol(pubkey):
    return llamar("getBalance", [pubkey, {"commitment": "confirmed"}])["value"] / 1e9


def tokens_de(pubkey):
    """{mint: (cantidad_raw, decimales)} de la wallet (SPL Token y Token-2022)."""
    out = {}
    for prog in ("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA", "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"):
        res = llamar("getTokenAccountsByOwner", [pubkey, {"programId": prog}, {"encoding": "jsonParsed", "commitment": "confirmed"}])
        for a in res["value"]:
            inf = a["account"]["data"]["parsed"]["info"]
            ta = inf["tokenAmount"]
            m = inf["mint"]
            prev = out.get(m, (0, ta["decimals"]))[0]
            out[m] = (prev + int(ta["amount"]), ta["decimals"])
    return out


def simular(tx_b64):
    return llamar("simulateTransaction", [tx_b64, {"encoding": "base64", "sigVerify": False,
                                                   "replaceRecentBlockhash": True, "commitment": "confirmed",
                                                   "innerInstructions": True}])["value"]


def cuenta(pubkey):
    return llamar("getAccountInfo", [pubkey, {"encoding": "base64", "commitment": "confirmed"}])["value"]
