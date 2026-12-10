"""Mesa CEO v2 — configuración. Por defecto MODO=papel. El ejecutor (ejecutor/) solo firma si MODO=real y existe SOLANA_PRIVATE_KEY."""
import os
from zoneinfo import ZoneInfo

LIMA = ZoneInfo("America/Lima")
BASE = os.path.dirname(os.path.abspath(__file__))

# canónico: (id GeckoTerminal, id DexScreener, chainId GoPlus, ¿honeypot.is?)
CHAINS = {
    "solana":    ("solana",      "solana",    None,  False),
    "ethereum":  ("eth",         "ethereum",  1,     True),
    "bsc":       ("bsc",         "bsc",       56,    True),
    "base":      ("base",        "base",      8453,  True),
    "arbitrum":  ("arbitrum",    "arbitrum",  42161, False),
    "optimism":  ("optimism",    "optimism",  10,    False),
    "avalanche": ("avax",        "avalanche", 43114, False),
    "polygon":   ("polygon_pos", "polygon",   137,   False),
}
# Etapa actual: SOLO Solana (MESA_CADENAS=solana por defecto). Para volver a multicadena: MESA_CADENAS=todas
_CAD = os.environ.get("MESA_CADENAS", "solana")
CHAIN_ORDER = list(CHAINS) if _CAD == "todas" else [c for c in _CAD.split(",") if c in CHAINS]
SOLO_SOLANA = CHAIN_ORDER == ["solana"]
GT2CAN = {v[0]: k for k, v in CHAINS.items()}
DS2CAN = {v[1]: k for k, v in CHAINS.items()}

# Gas por swap en USD: ESTIMACIONES FIJAS (no se consultan en vivo). Ajustables.
GAS_USD = {"solana": 0.006, "ethereum": 0.60, "bsc": 0.05, "base": 0.02, "arbitrum": 0.03,
           "optimism": 0.02, "avalanche": 0.03, "polygon": 0.02, "cg": 0.0}
FALLO_ENTRADA_P = 0.03   # probabilidad simulada de que una orden no se llene (paga gas)
FALLO_VENTA_P = 0.25     # probabilidad de fallo de venta si el Guardián marcó riesgo de venta

DIRS = {"agresivo": os.environ.get("MESA_DIR", os.path.join(BASE, "estado")), "normal": os.path.join(BASE, "normal")}

_comun = dict(
    capital=5.0, max_pos=5, max_nuevas=2, tam_min=0.60, cooldown_min=45,
    max_por_cadena=3, max_por_sector=2, max_por_narr=1, max_cg=2,
    n_candidatos=5, n_reserva=6, max_guardian=9, cg_min_vol=2_000_000,
    stop_min=0.04, stop_max=0.15, metas=[20.0, 25.0, 35.0], tiempo_max_ronda=230,
)
PERFILES = {
    "agresivo": dict(_comun, capital=15.0, metas=[40.0, 45.0, 55.0], riesgo_A=0.05, tam_max=0.30, perdida_diaria=0.20, dd_max=0.35, dd_pausa_min=120,
                     riesgo_abierto_max=0.30, min_liq=10_000, min_vol24=20_000, min_tx_h1=10,
                     mcap_min=20_000, mcap_max=100_000_000, max_costo=0.07, rr_A=1.4, rr_B=1.0,
                     score_A=6.5, score_B=5.0),
    "normal": dict(_comun, riesgo_A=0.02, tam_max=0.25, perdida_diaria=0.15, dd_max=0.25, dd_pausa_min=180,
                   riesgo_abierto_max=0.15, min_liq=25_000, min_vol24=50_000, min_tx_h1=20,
                   mcap_min=50_000, mcap_max=50_000_000, max_costo=0.05, rr_A=1.6, rr_B=1.2,
                   score_A=7.0, score_B=5.5),
}
if SOLO_SOLANA:   # sin monedas de CoinGecko (no son swaps Solana vía Jupiter)
    for _p in PERFILES.values():
        _p["max_cg"] = 0

# ---------------------------------------------------------------- LÍMITES DEL OPERADOR (Fabian) — duros, en código
LIMITES = dict(
    capital_max_usd=15.0,        # 1. capital máximo de la mesa
    max_por_operacion_usd=5.0,   # 2. máximo por operación
    max_posiciones=3,            # 3. máximo de posiciones abiertas (cada una de un activo distinto)
    perdida_diaria_max_usd=2.0,  # 4. pérdida diaria máxima => bloquea la mesa hasta el día siguiente (Lima)
    slippage_max_pct=3.0,        # 5. slippage máximo (Jupiter slippageBps = 300) y price impact máximo
    liquidez_min_usd=8_000,      # 8. liquidez mínima del pool (bajada por Fabian 2026-12-09 15:32)
    max_operaciones_dia=None,    # 9. SIN límite diario de operaciones (Fabian 2026-12-10 02:24; antes 20)
    capital_pausa_usd=10.0,      # stop total: si el capital baja a $10 la mesa se pausa hasta que Fabian autorice
    reserva_sol=0.03,            # reserva de SOL para comisiones (DENTRO del tope de $15); nunca se opera
    puntaje_min=55,              # entrada con puntaje >= 55 y Guardián CLEARED (bajado por Fabian 2026-12-09 15:32)
    reintentos_venta_slippage_bps=(300, 600, 1000),   # solo salidas; confirma estado on-chain antes de cada reintento
)
# SCALPING Solana (especificación definitiva de Fabian, 2026-12-09): tenencias 1-5 min. Parámetros de señal/salida ajustables.
SCALPING = dict(
    entrada_forzada_cada_min=5,   # PAPEL: si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata (Fabian 2026-12-10)
    liquidez_min_forzada_usd=3_000,   # liquidez mínima SOLO para entradas forzadas en papel
    max_hold_min=15,              # tiempo máximo por posición: a los 15 min se cierra si hay ruta de venta ejecutable (Fabian 2026-12-10 08:35; antes 5)
    liquidez_min_usd=8_000,
    slippage_entrada_pct=3.0,
    senales_min=2,                # basta con 2 de las 4 señales de 1 min (pedido de Fabian 2026-12-09 16:52)
    min_velas_1m=5,               # mínimo de velas de 1 min cerradas para evaluar la estructura
    vol_ratio_min=1.0,            # volumen medio de las últimas 3 velas de 1 min / media de las 10 anteriores
    compras_m5_min=3,             # compras en 5 min (DEX) mínimas y > ventas
    extension_max_5m=0.25,        # si ya subió más de 15% en 5 min: entrada tardía
    stop_min_pct=0.015, stop_max_pct=0.05,   # stop pre-compra = mínimo de las últimas 5 velas de 1 min, acotado
    factor_ruptura=2.0,           # ruptura: movimiento esperado = rango medio 1m x2
    esperado_max_pct=0.08,        # tope del movimiento restante esperado
    margen_neto_min_pct=0.001,    # el movimiento esperado debe superar costos + 0.3%
    caida_liquidez_pct=30.0,      # caída de liquidez que fuerza la salida
    bucle_max_s=330,              # bucle dentro del job: hasta 5.5 min (la ronda tarda ~3-3.7 min; el job tiene 8 min de tope)
    bucle_intervalo_s=15,         # revisa posiciones abiertas cada 15 s
    bucle_entradas_cada_s=60,     # busca nuevas entradas dentro del bucle como mucho cada 60 s
)

# Puntaje de entrada 0-100 (pesos)
PESOS_PUNTAJE = dict(investigador=25, grafico=30, termometro=15, liquidez_volumen=30)
# Capital base: USDC (compras USDC->token, ventas token->USDC)
BASE_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
BASE_DECIMALES = 6
# Filtros del Guardián (Solana / RugCheck)
GUARDIAN = dict(min_holders=100, max_insiders_pct=25.0,
                top10_bajo_pct=35.0,    # <=35%: riesgo bajo
                top10_alto_pct=60.0,    # >35% y <=60%: moderado => CHALLENGED; >60%: alto => nunca CLEARED (REJECTED)
                rc_score_max=60, rc_score_cuestionar=30)
# Monitoreo EXIT/RUG por posición abierta
RUG = dict(caida_liquidez_pct=50.0, dev_vende_pct=50.0)

_ag = PERFILES["agresivo"]
_ag.update(capital=LIMITES["capital_max_usd"], max_pos=LIMITES["max_posiciones"],
           min_liq=max(_ag["min_liq"], LIMITES["liquidez_min_usd"]),
           stop_max=min(_ag["stop_max"], SCALPING["stop_max_pct"]),
           perdida_diaria=LIMITES["perdida_diaria_max_usd"] / LIMITES["capital_max_usd"])
