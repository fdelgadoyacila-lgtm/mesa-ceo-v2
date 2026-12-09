"""Ciclo completo en PAPEL con cifras reales de Jupiter: ticket de compra ($5 USDC -> WIF) -> Ejecutor ->
módulo EXIT/RUG -> venta (WIF -> USDC) -> P&L neto con costos (red, prioridad, renta de cuenta de token recuperada).
El candidato es FORZADO solo para probar la tubería de ejecución (no es una señal de la estrategia).
Estado y registro en /tmp (no ensucia la mesa). Salida: pruebas/resultado_ciclo_papel.md"""
import json
import os
import shutil
import sys
from datetime import datetime, timezone

os.environ["MESA_DIR"] = "/tmp/mesa_ciclo/estado"
os.environ["MESA_REGISTRO"] = "/tmp/mesa_ciclo/registro"
os.environ["MODO"] = "papel"
os.environ.pop("SOLANA_PRIVATE_KEY", None)
shutil.rmtree("/tmp/mesa_ciclo", ignore_errors=True)
os.makedirs("/tmp/mesa_ciclo/estado")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import datos  # noqa: E402
import salidas  # noqa: E402
import tesorero as tz  # noqa: E402
from ejecutor import registro  # noqa: E402
from ejecutor.ajustes import modo  # noqa: E402

WIF = "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm"


def main():
    now = datetime.now(timezone.utc)
    par = datos.ds_token_pairs("solana", WIF)[0]
    c = dict(par, chain="solana", contract=WIF, token="WIF", ts_datos=now.timestamp(), nota_sent=None,
             inv={"hechos": ["mcap y FDV verificados (DexScreener)", "pool con historial > 1 año"], "flags": [], "rumores": [], "resumen": "prueba"})
    px = c["price"]
    plan = {"estrategia": "PRUEBA_TUBERIA", "score": 9.5, "stop": px * 0.92, "stop_pct": 0.08, "objetivo": px * 1.2, "target_pct": 0.2,
            "invalidacion_px": px * 0.9, "invalidacion": f"precio <= {px*0.9:.6g}", "horizonte_min": 240, "motivo": "candidato forzado de prueba",
            "temporalidad": "5m", "rr": 2.5, "atr_pct": 0.01}
    guard = {"veredicto": "CLEARED", "resumen": "prueba", "flags": [], "evidencia": {}, "riesgo_venta": False}
    state = {"open_positions": [], "closed_positions": [], "cash": 15.0, "costos": {"gas": 0, "slippage": 0, "impuestos": 0}}
    import gobierno
    from ejecutor import mesa
    gobierno.preparar_capital(state, mesa._precio_sol())      # reserva de SOL dentro del tope de $15
    pos, fallo = tz.abrir(state, None, c, plan, "A", 5.0, {}, now, 1, guard, c["inv"], "meme", None, None)
    L = [f"# Ciclo en papel — {now.astimezone(registro.LIMA):%Y-%m-%d %H:%M:%S} (Lima) · modo {modo()}", ""]
    if fallo:
        L.append(f"Compra NO ejecutada: {fallo}")
    else:
        L += [f"- COMPRA: ${pos['size_usd']:.4f} USDC -> {pos['qty']:.6f} WIF (raw {pos['qty_raw']}) · precio efectivo ${pos['entry_fill']:.6f} "
              f"(DexScreener ${px:.6f}) · costos de red ${pos['gas_in']:.5f} (incluye renta de cuenta de token ${pos['renta_ata_usd']:.5f}) · "
              f"puntaje {pos['puntaje']} {pos['desglose']}"]
        mot, pxe = salidas.revisar(state, pos, datetime.now(timezone.utc))
        L.append(f"- EXIT/RUG: valor ejecutable ${pos.get('valor_actual', 0):.4f} (P&L {pos.get('pnl_pct', 0):+.2%}) · liquidez ${pos.get('liq_actual') or 0:,.0f} · motivo de venta: {mot or 'ninguno'}")
        e, cerrada = tz.vender(state, pos, 1.0, pxe, datetime.now(timezone.utc), "venta de prueba (cierre del ciclo)")
        L.append(f"- VENTA: {e['lado']} · recibido neto ${e['size']:.4f} · costos ${e['costos']:.5f} · P&L neto ${e['pnl']:+.4f} · cerrada={cerrada}")
        L.append(f"- Efectivo final ${state['cash']:.4f} (USDC inicial ${15.0 - state['reserva_usd']:.4f} + reserva SOL ${state['reserva_usd']:.4f} = $15) · operaciones del día {state['ejecutor']['operaciones']} · comisiones ${state['ejecutor']['comisiones_usd']:.5f}")
    cd = state.get("costos_detalle") or {}
    L.append("- Costos acumulados por separado (USD): " + ", ".join(f"{k.replace('_usd', '')} {v:.5f}" for k, v in cd.items()))
    op = [x for x in registro.leer() if x["tipo"] == "operacion"]
    L.append("- Cotizado vs recibido: " + "; ".join(f"{x['lado']} cotizado {x['monto_cotizado_out_raw']} / recibido {x.get('monto_recibido_out_raw')} (papel: sin fill real)" for x in op))
    evs = registro.leer()
    L += ["", f"Eventos registrados (append-only): {len(evs)} → " + ", ".join(sorted({x['tipo'] for x in evs}))]
    open(os.path.join(RAIZ, "pruebas", "resultado_ciclo_papel.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(evs, open(os.path.join(RAIZ, "pruebas", "resultado_ciclo_papel_eventos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print("\n".join(L))
    return 0 if not fallo else 1


if __name__ == "__main__":
    sys.exit(main())
