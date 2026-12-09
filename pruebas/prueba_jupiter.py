"""Prueba técnica verificable (sin dinero, sin claves, sin enviar nada a la red):
1) Cotizaciones reales de Jupiter: SOL->USDC, SOL->WIF, USDC->WIF ($5) y WIF->USDC.
2) Construye transacciones de swap reales SIN FIRMAR para una wallet pública con saldo y las SIMULA con
   simulateTransaction (sigVerify=false, replaceRecentBlockhash=true): compra USDC->WIF y venta WIF->USDC.
3) Pasa cada transacción por la verificación anti-transferencias (seguridad.verificar).
Salida: pruebas/resultado_jupiter.json y pruebas/resultado_jupiter.md"""
import base64
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ejecutor import jupiter, rpc, seguridad  # noqa: E402
from ejecutor.ajustes import SOL_MINT, USDC_MINT  # noqa: E402

WIF = "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm"
WALLET_PUBLICA = os.environ.get("WALLET_PRUEBA", "CBEADkb8TZAXHjVE3zwad4L995GZE7rJcacJ7asebkVG")  # wallet pública con SOL, USDC y WIF (solo simulación; elegida del top de holders de RugCheck)
AQUI = os.path.dirname(os.path.abspath(__file__))


def resumen_q(q, dec_in, dec_out):
    return {"in": int(q["inAmount"]) / 10 ** dec_in, "out": int(q["outAmount"]) / 10 ** dec_out,
            "out_minimo": int(q["otherAmountThreshold"]) / 10 ** dec_out, "price_impact_pct": float(q["priceImpactPct"]) * 100,
            "slippage_bps": q["slippageBps"], "ruta": [r["swapInfo"].get("label") for r in q["routePlan"]], "slot": q.get("contextSlot")}


def simular_swap(nombre, q, mint_in, mint_out, dec_in, dec_out):
    sw = jupiter.construir_swap(q, WALLET_PUBLICA)
    tx = sw["swapTransaction"]
    try:
        obs = seguridad.verificar(tx, WALLET_PUBLICA, [mint_in, mint_out], mint_out)
        ver = {"aceptada": True, "observaciones": obs}
    except seguridad.TransaccionRechazada as e:
        ver = {"aceptada": False, "motivo": str(e)}
    sim = rpc.simular(tx)
    ok = sim.get("err") is None
    logs = sim.get("logs") or []
    ret = (sim.get("returnData") or {}).get("data") or [None]
    out_sim = int.from_bytes(base64.b64decode(ret[0])[:8], "little") / 10 ** dec_out if ret[0] else None
    return {"prueba": nombre, "cotizacion": resumen_q(q, dec_in, dec_out),
            "swap": {"bytes_tx": len(tx) * 3 // 4, "prioridad_lamports": sw.get("prioritizationFeeLamports"),
                     "compute_unit_limit": sw.get("computeUnitLimit"), "ultimo_bloque_valido": sw.get("lastValidBlockHeight")},
            "verificacion_anti_transferencias": ver,
            "simulacion": {"pasa": ok, "error": sim.get("err"), "unidades_computo": sim.get("unitsConsumed"), "salida_simulada": out_sim,
                           "n_logs": len(logs), "logs_inicio": logs[:6], "logs_final": logs[-6:]}}


def main():
    t = datetime.now(timezone.utc)
    px = jupiter.precio_usd([SOL_MINT, WIF, USDC_MINT])
    out = {"fecha_utc": t.isoformat(), "hora_lima": t.astimezone(ZoneInfo("America/Lima")).strftime("%Y-%m-%d %H:%M:%S"),
           "wallet_publica_simulada": WALLET_PUBLICA, "precios_jupiter_usd": {k: v["usd"] for k, v in px.items()}, "cotizaciones": {}, "simulaciones": []}
    q1 = jupiter.cotizar(SOL_MINT, USDC_MINT, 10_000_000, 100)              # 0.01 SOL -> USDC
    q2 = jupiter.cotizar(SOL_MINT, WIF, 10_000_000, 300)                    # 0.01 SOL -> WIF
    q3 = jupiter.cotizar(USDC_MINT, WIF, 5_000_000, 300)                    # $5 USDC -> WIF (compra tipo de la mesa)
    q4 = jupiter.cotizar(WIF, USDC_MINT, 1_000_000, 300)                    # 1 WIF -> USDC (venta)
    out["cotizaciones"] = {"0.01 SOL -> USDC": resumen_q(q1, 9, 6), "0.01 SOL -> WIF": resumen_q(q2, 9, 6),
                           "5 USDC -> WIF": resumen_q(q3, 6, 6), "1 WIF -> USDC": resumen_q(q4, 6, 6)}
    out["simulaciones"].append(simular_swap("COMPRA 5 USDC -> WIF", q3, USDC_MINT, WIF, 6, 6))
    out["simulaciones"].append(simular_swap("VENTA 1 WIF -> USDC", q4, WIF, USDC_MINT, 6, 6))
    json.dump(out, open(os.path.join(AQUI, "resultado_jupiter.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = [f"# Prueba Jupiter — {out['hora_lima']} (Lima)", "", f"Wallet pública simulada (sin firma, nada enviado): `{WALLET_PUBLICA}`", "",
         "## Cotizaciones reales", "| Par | Entra | Sale | Mínimo | Impacto % | Ruta |", "|---|---|---|---|---|---|"]
    for k, v in out["cotizaciones"].items():
        L.append(f"| {k} | {v['in']:g} | {v['out']:.6f} | {v['out_minimo']:.6f} | {v['price_impact_pct']:.4f} | {', '.join(v['ruta'])} |")
    L += ["", "## Simulaciones (simulateTransaction, sigVerify=false, replaceRecentBlockhash=true)"]
    for s in out["simulaciones"]:
        L.append(f"- **{s['prueba']}**: simulación {'PASA' if s['simulacion']['pasa'] else 'FALLA ' + str(s['simulacion']['error'])} · "
                 f"verificación anti-transferencias {'ACEPTADA' if s['verificacion_anti_transferencias']['aceptada'] else 'RECHAZADA: ' + s['verificacion_anti_transferencias']['motivo']} · "
                 f"recibiría (simulado) {s['simulacion']['salida_simulada']} · CU {s['simulacion']['unidades_computo']} · prioridad {s['swap']['prioridad_lamports']} lamports")
        L.append("  - últimos logs: " + " | ".join(x[:110] for x in s["simulacion"]["logs_final"]))
    open(os.path.join(AQUI, "resultado_jupiter.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if all(s["simulacion"]["pasa"] and s["verificacion_anti_transferencias"]["aceptada"] for s in out["simulaciones"]) else 1


if __name__ == "__main__":
    sys.exit(main())
