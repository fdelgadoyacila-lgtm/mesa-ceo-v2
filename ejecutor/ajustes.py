"""Ajustes del ejecutor. Todo por variables de entorno; valores por defecto = seguros (papel)."""
import os

SOL_MINT = "So11111111111111111111111111111111111111112"
USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
JUP_PROGRAM = "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4"

JUP_BASE = os.environ.get("JUP_BASE", "https://lite-api.jup.ag")       # gratis, sin API key
# RPC públicos y gratuitos (principal + respaldo). Nada pagado. Verificados el 2026-12-09.
RPC_URLS = [u for u in os.environ.get("SOLANA_RPC_URLS", "https://api.mainnet-beta.solana.com,https://solana-rpc.publicnode.com").split(",") if u]
RPC_URL = RPC_URLS[0]


def modo():
    """'real' solo si MODO=real Y existe SOLANA_PRIVATE_KEY. Cualquier otra cosa => 'papel'."""
    if os.environ.get("MODO", "papel").strip().lower() == "real" and os.environ.get("SOLANA_PRIVATE_KEY"):
        return "real"
    return "papel"


def guardian_aprueba(veredicto):
    """CLEARED siempre pasa. CHALLENGED (alertas moderadas, sin riesgo crítico) pasa SOLO en papel, por pedido de
    Fabian 2026-12-09 16:29 (MESA_PAPEL_CHALLENGED=0 lo apaga). REJECTED nunca pasa. En modo real solo CLEARED."""
    if veredicto == "CLEARED":
        return True
    return (veredicto == "CHALLENGED" and modo() == "papel"
            and os.environ.get("MESA_PAPEL_CHALLENGED", "1").strip() != "0")


def wallet_pubkey():
    """Pubkey pública de la wallet de la mesa (variable WALLET_PUBKEY, opcional en papel)."""
    return os.environ.get("WALLET_PUBKEY", "").strip() or None


def pausa():
    """PAUSA (kill switch): impide NUEVAS ENTRADAS. Las salidas de posiciones abiertas siguen permitidas.
    Variable PAUSA=1 o archivo PAUSA en la raíz del repo. Es un mecanismo SEPARADO de STOP TOTAL
    (STOP TOTAL vive en el estado, es permanente y solo Fabian lo reactiva)."""
    v = os.environ.get("PAUSA", "").strip().lower()
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(raiz, "PAUSA")):
        v = v or "1"
    return None if v in ("", "0", "no", "false") else "entradas"
