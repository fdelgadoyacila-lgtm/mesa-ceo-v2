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


def perdida_diaria_aplica():
    """El bloqueo de pérdida diaria ($2) solo rige en modo REAL. En papel (simulación) está desactivado por pedido de
    Fabian 2026-12-10 02:25. El stop de patrimonio ($10), el tope de $15, los $5 por operación y las 3 posiciones siguen siempre."""
    return modo() == "real"


def entrada_forzada_permitida():
    """Entradas forzadas (cada 5 min): SOLO en papel. En modo real rigen las reglas normales."""
    return modo() == "papel"


def guardian_aprueba(veredicto):
    """CLEARED siempre pasa. CHALLENGED (alertas moderadas, sin riesgo crítico) pasa SOLO en papel, por pedido de
    Fabian 2026-12-09 16:29 (MESA_PAPEL_CHALLENGED=0 lo apaga). REJECTED nunca pasa. En modo real solo CLEARED."""
    if veredicto == "CLEARED":
        return True
    if modo() != "papel" or os.environ.get("MESA_PAPEL_CHALLENGED", "1").strip() == "0":
        return False
    if veredicto == "CHALLENGED":
        return True
    # Papel: Guardián solo informativo (pedido de Fabian 2026-12-09 16:42). REJECTED también entra en papel,
    # el veto queda registrado. MESA_PAPEL_GUARDIAN=1 vuelve a bloquear REJECTED en papel. Real: solo CLEARED.
    return veredicto == "REJECTED" and os.environ.get("MESA_PAPEL_GUARDIAN", "0").strip() != "1"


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
