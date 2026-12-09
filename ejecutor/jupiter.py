"""Jupiter (lite-api.jup.ag, gratis): cotizar, construir swap, simular, firmar (solo modo real), enviar, confirmar y leer resultado.
Solo existen dos operaciones de dinero: comprar (USDC->token) y vender (token->USDC). No hay función de transferencia."""
import base64
import os
import time

import requests

from . import rpc, seguridad
from .ajustes import JUP_BASE, SOL_MINT, modo

RENTA_ATA_SOL = 0.00203928          # renta de una cuenta de token (se recupera al cerrarla)
FEE_BASE_LAMPORTS = 5000            # comisión base por firma
PRIORIDAD_MAX_LAMPORTS = int(os.environ.get("PRIORIDAD_MAX_LAMPORTS", "200000"))   # 0.0002 SOL máx
REF_PUBKEY = os.environ.get("REF_PUBKEY", "5tzFkiKscXHK5ZXCGbXZxdw7gTjjD1mBwuoFbhUvuAi9")  # wallet pública solo para estimar fees en papel
_S = requests.Session()


class ErrorJupiter(Exception):
    pass


def _get(path, params, tries=3):
    err = None
    for i in range(tries):
        try:
            r = _S.get(JUP_BASE + path, params=params, timeout=20)
            if r.status_code == 429:
                err = "429"; time.sleep(2 + 2 * i); continue
            if r.status_code != 200:
                raise ErrorJupiter(f"{path} HTTP {r.status_code}: {r.text[:200]}")
            return r.json()
        except requests.RequestException as e:
            err = str(e); time.sleep(1 + i)
    raise ErrorJupiter(f"{path} sin respuesta: {err}")


def precio_usd(mints):
    """{mint: {'usd':..., 'decimales':..., 'liquidez':...}} desde Jupiter Price API v3."""
    mints = list(dict.fromkeys(mints))
    d = _get("/price/v3", {"ids": ",".join(mints)})
    return {m: {"usd": v.get("usdPrice"), "decimales": v.get("decimals"), "liquidez": v.get("liquidity")}
            for m, v in (d or {}).items() if v}


def cotizar(entrada, salida, monto_raw, slippage_bps):
    q = _get("/swap/v1/quote", {"inputMint": entrada, "outputMint": salida, "amount": str(int(monto_raw)),
                                "slippageBps": int(slippage_bps), "swapMode": "ExactIn"})
    if not q or "outAmount" not in q:
        raise ErrorJupiter(f"cotización sin outAmount: {str(q)[:200]}")
    if q.get("platformFee"):
        raise ErrorJupiter("cotización con platformFee (no permitido)")
    q["_ts"] = time.time()
    return q


def construir_swap(cotizacion, pubkey):
    body = {"quoteResponse": {k: v for k, v in cotizacion.items() if not k.startswith("_")}, "userPublicKey": pubkey,
            "wrapAndUnwrapSol": True, "dynamicComputeUnitLimit": True,
            "prioritizationFeeLamports": {"priorityLevelWithMaxLamports": {"maxLamports": PRIORIDAD_MAX_LAMPORTS,
                                                                           "priorityLevel": "high"}}}
    for i in range(3):
        try:
            r = _S.post(JUP_BASE + "/swap/v1/swap", json=body, timeout=25)
        except requests.RequestException as e:
            err = str(e); time.sleep(1 + i); continue
        if r.status_code == 200 and r.json().get("swapTransaction"):
            return r.json()
        err = f"HTTP {r.status_code}: {r.text[:200]}"
        if r.status_code != 429:
            break
        time.sleep(2 + i)
    raise ErrorJupiter(f"swap no construido: {err}")


def costos_red(swap_resp, crea_ata, sol_usd):
    """Costos de red en SOL/USD: base + prioridad (+ renta de la cuenta de token si se crea)."""
    prio = int(swap_resp.get("prioritizationFeeLamports") or 0)
    sol = (FEE_BASE_LAMPORTS + prio) / 1e9 + (RENTA_ATA_SOL if crea_ata else 0.0)
    return {"prioridad_lamports": prio, "base_lamports": FEE_BASE_LAMPORTS, "renta_ata_sol": RENTA_ATA_SOL if crea_ata else 0.0,
            "total_sol": sol, "total_usd": sol * (sol_usd or 0), "sol_usd": sol_usd or 0}


# ------------------------------------------------------------------ modo real (solo MODO=real + SOLANA_PRIVATE_KEY)
def _keypair():
    if modo() != "real":
        raise PermissionError("firma bloqueada: MODO no es 'real' o falta SOLANA_PRIVATE_KEY")
    from solders.keypair import Keypair
    return Keypair.from_base58_string(os.environ["SOLANA_PRIVATE_KEY"].strip())


def firmar_y_enviar(tx_b64, owner, mints, mint_salida):
    """Verifica (anti-transferencias) -> firma -> envía. Devuelve la firma. Nunca firma sin verificar."""
    seguridad.verificar(tx_b64, owner, mints, mint_salida)
    from solders.transaction import VersionedTransaction
    kp = _keypair()
    if str(kp.pubkey()) != owner:
        raise PermissionError("la clave no corresponde a WALLET_PUBKEY")
    tx = VersionedTransaction.from_bytes(base64.b64decode(tx_b64))
    firmada = VersionedTransaction(tx.message, [kp])
    raw = base64.b64encode(bytes(firmada)).decode()
    return rpc.llamar("sendTransaction", [raw, {"encoding": "base64", "skipPreflight": False, "maxRetries": 3,
                                                "preflightCommitment": "confirmed"}], tries=1)


def estado_firma(firma):
    """'confirmada' | 'fallida' | 'pendiente' | 'desconocida' (consulta on-chain)."""
    st = rpc.llamar("getSignatureStatuses", [[firma], {"searchTransactionHistory": True}])["value"][0]
    if st is None:
        return "desconocida", None
    if st.get("err"):
        return "fallida", st["err"]
    if st.get("confirmationStatus") in ("confirmed", "finalized"):
        return "confirmada", None
    return "pendiente", None


def confirmar(firma, ultimo_bloque_valido, max_s=90):
    """Espera confirmación. Si el blockhash expiró sin aparecer => 'expirada' (es seguro reintentar)."""
    t0 = time.time()
    while time.time() - t0 < max_s:
        est, err = estado_firma(firma)
        if est in ("confirmada", "fallida"):
            return est, err
        if ultimo_bloque_valido and rpc.llamar("getBlockHeight", [{"commitment": "confirmed"}]) > ultimo_bloque_valido:
            est, err = estado_firma(firma)
            return (est, err) if est in ("confirmada", "fallida") else ("expirada", None)
        time.sleep(3)
    return "desconocida", None


def resultado_real(firma, owner, mints):
    """Cantidades efectivas leídas de la transacción confirmada (no de la cotización)."""
    tx = rpc.llamar("getTransaction", [firma, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0,
                                               "commitment": "confirmed"}])
    meta = tx["meta"]
    keys = [k["pubkey"] if isinstance(k, dict) else k for k in tx["transaction"]["message"]["accountKeys"]]
    i = keys.index(owner)
    delta_sol = (meta["postBalances"][i] - meta["preBalances"][i]) / 1e9

    def bal(lst):
        out = {}
        for b in lst or []:
            if b.get("owner") == owner and b["mint"] in mints:
                out[b["mint"]] = out.get(b["mint"], 0) + int(b["uiTokenAmount"]["amount"])
        return out
    pre, post = bal(meta.get("preTokenBalances")), bal(meta.get("postTokenBalances"))
    deltas = {m: post.get(m, 0) - pre.get(m, 0) for m in mints}
    return {"fee_lamports": meta["fee"], "delta_sol": delta_sol, "delta_tokens_raw": deltas, "slot": tx["slot"]}


def transaccion_cierre_sin_firmar(msg):
    from solders.signature import Signature
    from solders.transaction import VersionedTransaction
    return base64.b64encode(bytes(VersionedTransaction.populate(msg, [Signature.default()]))).decode()


def cerrar_cuenta_vacia(owner, mint, token_prog=seguridad.TOKEN):
    """closeAccount de la cuenta de token propia ya vacía; destino = la MISMA wallet (recupera ~0.002 SOL de renta).
    Solo modo real. Pasa por la verificación anti-transferencias como cualquier otra transacción."""
    from solders.instruction import AccountMeta, Instruction
    from solders.message import MessageV0
    from solders.hash import Hash
    from solders.pubkey import Pubkey
    from solders.transaction import VersionedTransaction
    w = Pubkey.from_string(owner)
    cta = Pubkey.from_string(seguridad.ata(owner, mint, token_prog))
    ix = Instruction(Pubkey.from_string(token_prog), bytes([9]),
                     [AccountMeta(cta, False, True), AccountMeta(w, False, True), AccountMeta(w, True, False)])
    bh = rpc.llamar("getLatestBlockhash", [{"commitment": "confirmed"}])["value"]
    msg = MessageV0.try_compile(w, [ix], [], Hash.from_string(bh["blockhash"]))
    tx_b64 = transaccion_cierre_sin_firmar(msg)
    firma = firmar_y_enviar(tx_b64, owner, [mint], None)
    return firma, bh["lastValidBlockHeight"]
