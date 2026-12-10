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


def solo_ganancia():
    """PAPEL (Fabian 2026-12-10 08:37): las posiciones solo se cierran en ganancia neta tras costos. Sin stop-loss ni salida por
    tiempo en pérdida: a los 15 min solo se cierra si el P&L neto es positivo; si no, sigue abierta ('esperando positivo').
    REAL: sin cambios (stop y tiempo máximo normales)."""
    return modo() == "papel"


def guardian_aprueba(veredicto):
    """PAPEL: el Guardián es SOLO informativo (Fabian 2026-12-10 08:35): CLEARED, CHALLENGED y REJECTED pasan siempre; su
    veredicto se muestra como advertencia en cada entrada. REAL: solo CLEARED (sin cambios)."""
    if modo() == "papel":
        return True
    return veredicto == "CLEARED"


def advertencia_guardian(g):
    """Texto 'advertencia del Guardián: ...' con el veredicto y sus motivos (solo informativo)."""
    g = g or {}
    ver = g.get("veredicto") or "REJECTED"
    motivos = [f.get("txt") for f in g.get("flags") or [] if f.get("txt")] or list(g.get("vetos") or []) or list(g.get("notas") or [])
    if not motivos and g.get("resumen"):
        motivos = [g["resumen"]]
    return f"advertencia del Guardián: {ver}" + (f" — {'; '.join(str(m) for m in motivos)[:300]}" if motivos else "")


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
