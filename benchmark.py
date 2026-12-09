"""Benchmark en papel: (1) compra al azar — por cada entrada real de la mesa se 'compra' un candidato aleatorio de la
misma ronda con el mismo monto (cotización real de Jupiter) y se vende cuando la mesa cierra su posición;
(2) mantener SOL — valor de $15 en SOL desde el inicio. Cifras de cotizaciones reales; nada se envía."""
import json
import os
import random
from datetime import datetime, timezone

from config import BASE_DECIMALES, DIRS, LIMITES
from ejecutor import jupiter, mesa
from ejecutor.ajustes import SOL_MINT


def _ruta():
    return os.path.join(DIRS["agresivo"], "benchmark.json")


def cargar():
    p = _ruta()
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {"inicio": None, "sol_inicio": None, "aleatorias": {}}


def guardar(b):
    os.makedirs(os.path.dirname(_ruta()), exist_ok=True)
    json.dump(b, open(_ruta(), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def iniciar_si_falta():
    b = cargar()
    if not b.get("sol_inicio"):
        px = jupiter.precio_usd([SOL_MINT]).get(SOL_MINT, {}).get("usd")
        if px:
            b["inicio"], b["sol_inicio"] = datetime.now(timezone.utc).isoformat(), px
            guardar(b)
    return b


def abrir_aleatoria(pos, candidatos, monto):
    pool = [c for c in candidatos if c.get("chain") == "solana" and c.get("contract") and c["contract"] != pos["contract"]]
    if not pool:
        return
    c = random.choice(pool)
    q = mesa.cotizar_compra(c["contract"], monto, int(LIMITES["slippage_max_pct"] * 100))
    b = cargar()
    b["aleatorias"][pos["id"]] = {"token": c.get("token"), "mint": c["contract"], "monto_usd": monto, "qty_raw": int(q["outAmount"]),
                                  "abierta": datetime.now(timezone.utc).isoformat(), "cerrada": None, "valor_salida_usd": None}
    guardar(b)


def cerrar_aleatoria(pos):
    b = cargar()
    a = b["aleatorias"].get(pos["id"])
    if not a or a.get("cerrada"):
        return
    try:
        q = mesa.cotizar_venta(a["mint"], a["qty_raw"], 1000)
        a["valor_salida_usd"] = int(q["outAmount"]) / 10 ** BASE_DECIMALES
    except jupiter.ErrorJupiter as e:
        a["valor_salida_usd"] = 0.0
        a["nota"] = f"sin ruta de venta ({e}): se cuenta como pérdida total"
    a["cerrada"] = datetime.now(timezone.utc).isoformat()
    a["pnl_usd"] = a["valor_salida_usd"] - a["monto_usd"]
    guardar(b)


def resumen():
    b = cargar()
    cerr = [a for a in b["aleatorias"].values() if a.get("cerrada")]
    out = {"aleatorias_cerradas": len(cerr), "aleatorias_pnl_usd": round(sum(a["pnl_usd"] for a in cerr), 4)}
    if b.get("sol_inicio"):
        try:
            px = jupiter.precio_usd([SOL_MINT]).get(SOL_MINT, {}).get("usd")
            out["hold_sol_pnl_usd"] = round(LIMITES["capital_max_usd"] * (px / b["sol_inicio"] - 1), 4)
            out["sol_inicio"], out["sol_ahora"], out["desde"] = b["sol_inicio"], px, b["inicio"]
        except Exception:
            pass
    return out
