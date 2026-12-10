import os as _os
_os.environ["MESA_PAPEL_CHALLENGED"] = "0"   # las pruebas verifican la regla estricta
"""Scalping Solana (especificación de Fabian 2026-12-09): apertura/cierre, salidas por objetivo neto / stop / tiempo 5 min,
rotación de capital, 3 posiciones, SIN tope diario de operaciones, pérdida diaria $2 solo en real, recuperación de estado, duplicados y
ventas fallidas (reintentos -> ATASCADA). Todo con mocks: sin red, sin claves."""
import json
import os
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

os.environ["MESA_REGISTRO"] = "/tmp/mesa_test_registro"
os.environ.pop("SOLANA_PRIVATE_KEY", None)
os.environ["MODO"] = "papel"

import gobierno  # noqa: E402
import operativa  # noqa: E402
import ronda  # noqa: E402
import salidas  # noqa: E402
import scalping  # noqa: E402
import tesorero as tz  # noqa: E402
from config import LIMITES, PERFILES, SCALPING  # noqa: E402
from ejecutor import ajustes, mesa  # noqa: E402

MINTS = ["MintA1111111111111111111111111111111111111", "MintB2222222222222222222222222222222222222",
         "MintC3333333333333333333333333333333333333", "MintD4444444444444444444444444444444444444"]
P = PERFILES["agresivo"]


def venta_res(out_raw):
    return {"estado": "EJECUTADA", "modo": "papel", "out_raw": out_raw, "in_raw": 1_000_000, "firma": None,
            "costos_red": {"total_usd": 0.001, "renta_ata_sol": 0.0, "sol_usd": 62.0, "prioridad_lamports": 0},
            "desglose": {k: 0.0 for k in operativa.COSTO_KEYS} | {"total_usd": 0.001},
            "cotizado_out_raw": out_raw, "recibido_out_raw": None}


def posicion(i=0, cost=5.0, edad_min=0.0, **kw):
    now = datetime.now(timezone.utc)
    p = {"id": f"solana:{MINTS[i]}:1", "token": f"T{i}", "contract": MINTS[i], "chain": "solana", "pool": "POOL", "sector": "s",
         "ejec": True, "scalping": True, "cost_total": cost, "size_usd": cost, "qty": 10.0, "qty_initial": 10.0,
         "qty_raw": 10_000_000, "decimales": 6, "gas_out": 0.001, "entry_price": 0.5, "entrada_ref": 0.5,
         "stop": 0.5 * 0.97, "stop_pct": 0.03, "inval_px": 0.5 * 0.97, "objetivo": 0.53, "objetivo_neto_usd": 0.10,
         "realized_pnl": 0.0, "costos_pagados": 0.0, "estrategia": "scalping_1m", "clase": "B", "riesgo_usd": 0.15, "opened_at": (now - timedelta(minutes=edad_min)).isoformat(),
         "last_price": 0.5, "renta_ata_usd": 0.0, "modo": "papel"}
    p.update(kw)
    return p


def estado(posiciones=()):
    return {"open_positions": list(posiciones), "closed_positions": [], "cash": 13.14 - sum(p["cost_total"] for p in posiciones),
            "reserva_usd": 1.86, "rounds": 1, "cooldowns": {}, "vetados": {}, "perfil": "agresivo"}


def cerrar_con(state, valor_venta, px):
    with mock.patch.object(salidas, "valorar", return_value=(valor_venta, px)), \
            mock.patch.object(salidas.datos, "ds_token_pairs", return_value=[]), \
            mock.patch.object(datos_rugcheck_mod(), "rugcheck", return_value={}), \
            mock.patch.object(mesa, "vender_con_reintentos", side_effect=lambda s, t, eq: venta_res(int(round(valor_venta * 1e6)))):
        return ronda.revisar_abiertas(state, P, datetime.now(timezone.utc), 1, False)


def datos_rugcheck_mod():
    import datos
    return datos


class TestReglasScalping(unittest.TestCase):
    def test_reglas_antiguas_eliminadas_y_limites_spec(self):
        for k in ("objetivo_pct", "trailing_pct", "cierre_parcial_frac", "stop_pct", "stop_tiempo_h"):
            self.assertNotIn(k, LIMITES)
        self.assertEqual(LIMITES["puntaje_min"], 55)
        self.assertEqual(LIMITES["liquidez_min_usd"], 8_000)
        self.assertEqual(SCALPING["max_hold_min"], 15)
        self.assertEqual((LIMITES["max_posiciones"], LIMITES["max_operaciones_dia"], LIMITES["perdida_diaria_max_usd"]), (3, None, 2.0))


class TestSalidas(unittest.TestCase):
    def test_cierre_por_objetivo_neto(self):
        s = estado([posicion()])
        _, cerradas, _, _, _ = cerrar_con(s, 5.20, 0.52)       # neto ≈ 5.20 - 0.001 - 5.0 = +0.199 >= 0.10
        self.assertEqual(len(cerradas), 1)
        self.assertIn("objetivo neto", cerradas[0][2])
        self.assertEqual(s["open_positions"], [])
        self.assertAlmostEqual(s["closed_positions"][0]["realized_pnl"], 5.20 - 0.00131 - 5.0, places=6)

    def test_papel_stop_no_cierra_en_perdida(self):
        s = estado([posicion()])
        _, cerradas, _, _, _ = cerrar_con(s, 4.80, 0.48)       # -4% neto < -3% stop: en papel NO se cierra
        self.assertEqual(cerradas, [])
        self.assertEqual(len(s["open_positions"]), 1)
        with mock.patch.object(scalping, "solo_ganancia", return_value=False):   # real: el stop sigue
            _, cerradas, _, _, _ = cerrar_con(s, 4.80, 0.48)
        self.assertEqual(len(cerradas), 1); self.assertIn("stop", cerradas[0][2])

    def test_papel_15_min_en_perdida_espera_positivo(self):
        s = estado([posicion(edad_min=16)])
        _, cerradas, _, _, _ = cerrar_con(s, 4.90, 0.49)       # pérdida tras 16 min: sigue abierta
        self.assertEqual(cerradas, [])
        self.assertTrue(s["open_positions"][0].get("esperando_positivo"))
        _, cerradas, _, _, _ = cerrar_con(s, 5.05, 0.505)      # luego queda en positivo: se cierra
        self.assertEqual(len(cerradas), 1)
        self.assertIn("positivo", cerradas[0][2])

    def test_papel_no_cierra_por_tiempo_antes_de_15_min(self):
        s = estado([posicion(edad_min=6)])
        _, cerradas, _, _, _ = cerrar_con(s, 5.01, 0.501)
        self.assertEqual(cerradas, [])

    def test_no_cierra_antes_de_5_min_si_nada_se_cumple(self):
        s = estado([posicion(edad_min=2.0)])
        _, cerradas, _, _, _ = cerrar_con(s, 5.02, 0.502)
        self.assertEqual(cerradas, [])
        self.assertEqual(len(s["open_positions"]), 1)

    def test_posicion_vieja_al_inicio_de_la_ejecucion_papel_espera_si_pierde(self):
        s = estado([posicion(edad_min=20)])
        _, cerradas, _, _, _ = cerrar_con(s, 4.99, 0.499)      # pérdida: no se cierra en papel
        self.assertEqual(cerradas, [])
        _, cerradas, _, _, _ = cerrar_con(s, 5.30, 0.53)       # ganancia neta: se cierra
        self.assertEqual(len(cerradas), 1)


class TestCapitalYLimites(unittest.TestCase):
    def test_capital_vuelve_al_disponible_y_se_reutiliza(self):
        s = estado([posicion(cost=5.0)])
        cash0 = s["cash"]
        _, cerradas, _, _, _ = cerrar_con(s, 5.20, 0.52)
        self.assertEqual(len(cerradas), 1)
        self.assertAlmostEqual(s["cash"], cash0 + 5.20 - 0.00131, places=6)
        otra = {"chain": "solana", "contract": MINTS[1]}
        self.assertIsNone(tz.permitido(s, P, otra, "s", None))

    def test_tres_posiciones_y_no_recompra(self):
        s = estado([posicion(0), posicion(1), posicion(2)])
        self.assertIn("sin cupos", tz.permitido(s, P, {"chain": "solana", "contract": MINTS[3]}, "otro", None))
        self.assertIn("no se recompra", tz.permitido(s, P, {"chain": "solana", "contract": MINTS[0]}, "s", None))
        t = {"id": "C-x", "token": "D", "mint": MINTS[3], "lado": "COMPRA", "monto_usd": 3.0, "monto_aprobado_usd": 3.0,
             "slippage_max_bps": 300, "stop": 0.1, "objetivo": 0.2, "precio_ref": 0.15, "guardian": "CLEARED",
             "tesorero_ok": True, "puntaje": 80}
        self.assertTrue(any("máximo 3" in b for b in mesa.limites(s, t, 15)))

    def test_sin_tope_diario_de_operaciones(self):
        s = estado()
        mesa.cuadre_del_dia(s)["operaciones"] = 500
        t = {"id": "C-y", "token": "A", "mint": MINTS[0], "lado": "COMPRA", "monto_usd": 3.0, "monto_aprobado_usd": 3.0,
             "slippage_max_bps": 300, "stop": 0.1, "objetivo": 0.2, "precio_ref": 0.15, "guardian": "CLEARED",
             "tesorero_ok": True, "puntaje": 80}
        self.assertFalse(any("operaciones" in b for b in mesa.limites(s, t, 15)))
        self.assertIsNone(LIMITES["max_operaciones_dia"])

    def test_perdida_diaria_2_papel_no_bloquea_real_si(self):
        s = estado()
        mesa.cuadre_del_dia(s)["realizado_usd"] = -2.5
        t = {"id": "C-z", "token": "A", "mint": MINTS[0], "lado": "COMPRA", "monto_usd": 3.0, "monto_aprobado_usd": 3.0,
             "slippage_max_bps": 300, "stop": 0.1, "objetivo": 0.2, "precio_ref": 0.15, "guardian": "CLEARED",
             "tesorero_ok": True, "puntaje": 80}
        self.assertFalse(any("pérdida diaria" in b for b in mesa.limites(s, t, 15)))      # papel: sin bloqueo
        with mock.patch.object(ajustes, "modo", return_value="real"), mock.patch.object(mesa, "modo", return_value="real"), \
                mock.patch.object(mesa, "_limites_wallet", return_value=[]):
            self.assertTrue(any("pérdida diaria" in b for b in mesa.limites(s, t, 15)))   # real: sigue el bloqueo de $2
            self.assertEqual(mesa.limites(s, dict(t, lado="VENTA", qty_raw=1), 15), [])   # salir siempre permitido
        self.assertTrue(any("STOP TOTAL" in b for b in mesa.limites(estado(), t, 9.99)))  # equity stop $10 sigue en papel


def _dt(min_atras):
    return datetime.now(timezone.utc) - timedelta(minutes=min_atras)


class TestEntradaForzada(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)

    def test_debida_tras_5_min_sin_entrada(self):
        s = estado()
        self.assertTrue(operativa.forzada_debida(s, self.now)[0])                      # nunca hubo entrada
        s["ultima_entrada_ts"] = (self.now - timedelta(minutes=6)).timestamp()
        self.assertTrue(operativa.forzada_debida(s, self.now)[0])
        s["ultima_entrada_ts"] = (self.now - timedelta(minutes=3)).timestamp()
        self.assertFalse(operativa.forzada_debida(s, self.now)[0])                     # hubo entrada hace 3 min
        s2 = estado([posicion(edad_min=2)])
        self.assertFalse(operativa.forzada_debida(s2, self.now)[0])                    # posición abierta hace 2 min cuenta

    def test_no_con_3_posiciones(self):
        s = estado([posicion(i, edad_min=8, cost=2.0) for i in range(3)])
        ok, mot = operativa.forzada_debida(s, self.now)
        self.assertFalse(ok); self.assertIn("cupo", mot)

    def test_no_con_stop_total_ni_pausa(self):
        s = estado(); s["stop_total"] = "patrimonio $9.99 <= $10"
        self.assertFalse(operativa.forzada_debida(s, self.now)[0])
        s = estado(); s["pausa"] = "orden del director"
        self.assertFalse(operativa.forzada_debida(s, self.now)[0])

    def test_no_en_modo_real(self):
        with mock.patch.object(ajustes, "modo", return_value="real"):
            ok, mot = operativa.forzada_debida(estado(), self.now)
        self.assertFalse(ok); self.assertIn("real", mot)
        t = {"id": "C-f", "token": "A", "mint": MINTS[0], "lado": "COMPRA", "monto_usd": 3.0, "monto_aprobado_usd": 3.0,
             "slippage_max_bps": 300, "stop": 0.1, "objetivo": 0.2, "precio_ref": 0.15, "guardian": "REJECTED",
             "tesorero_ok": True, "puntaje": 10, "forzada": True}
        with mock.patch.object(ajustes, "modo", return_value="real"), mock.patch.object(mesa, "modo", return_value="real"):
            m = mesa.verificar_ticket(t)
            self.assertTrue(any("Guardián" in x for x in m) and any("puntaje" in x for x in m))   # real: reglas normales
            self.assertFalse(ajustes.entrada_forzada_permitida())
        self.assertFalse(any("Guardián" in x or "puntaje" in x for x in mesa.verificar_ticket(t)))  # papel: forzada pasa

    def test_entrada_forzada_elige_mejor_puntaje_y_marca_forzada(self):
        def cand(i, liq):
            return {"contract": MINTS[i], "chain": "solana", "token": f"T{i}", "pool": "p", "price": 0.1, "liquidity": liq,
                    "buys": {}, "sells": {}, "vol": {}, "name": f"t{i}"}
        cands = [cand(0, 5_000), cand(1, 6_000), cand(2, 1_000)]       # el 3.º queda bajo $3,000
        s = estado(); s["cache_inv"] = {}
        g = {"resultado": "VETO", "veredicto": "REJECTED", "buy_tax": 0.0, "sell_tax": 0.0,
             "flags": [{"cod": "liquidez", "sev": "veto", "txt": "liq"}], "resumen": "x"}
        plan = {"atr_pct": 0.01, "stop_pct": 0.02, "score": 1.0}
        ev = {"ok": True, "plan": plan, "costos": {}, "senales": {}, "filtros_ignorados": ["x"]}
        punt = {"T0": 40.0, "T1": 70.0}
        abiertos = []

        def abrir(state, P_, c, plan_, clase, size, cst, now, rnd, g_, inv, sector, narr, nota, forzada=False):
            abiertos.append((c["token"], forzada, size))
            return {"token": c["token"]}, None
        with mock.patch.object(ronda.guardian, "revisar", return_value=g), \
                mock.patch.object(ronda.investigador, "investigar", return_value={"hechos": [], "sector": "s"}), \
                mock.patch.object(ronda.scalping, "evaluar", return_value=ev), \
                mock.patch.object(ronda.gobierno, "puntaje", side_effect=lambda c, pl: (punt[c["token"]], {})), \
                mock.patch.object(ronda.costos, "estimar", return_value={}), \
                mock.patch.object(ronda.tz, "abrir", side_effect=abrir), \
                mock.patch.object(ronda.mesa, "_persistir"):
            ab, rech = ronda._entrada_forzada(s, P, datetime.now(timezone.utc), 1, cands)
        self.assertEqual(len(ab), 1)
        self.assertEqual(abiertos, [("T1", True, 5.0)])       # mejor puntaje, forzada, $5

    def test_entrada_forzada_peligro_duro_solo_advierte_en_papel(self):
        c = {"contract": MINTS[0], "chain": "solana", "token": "T0", "pool": "p", "price": 0.1, "liquidity": 9_000,
             "buys": {}, "sells": {}, "vol": {}, "name": "t0"}
        g = {"resultado": "VETO", "veredicto": "REJECTED", "buy_tax": 0.0, "sell_tax": 0.0, "flags": [{"cod": "mint", "sev": "veto", "txt": "mint authority activa"}]}
        s = estado(); s["cache_inv"] = {}
        ev = {"ok": False, "plan": None, "costos": None, "senales": {}, "motivos": ["sin ruta real de salida (Jupiter no cotiza la venta)"]}
        with mock.patch.object(ronda.guardian, "revisar", return_value=g), \
                mock.patch.object(ronda.investigador, "investigar", return_value={"hechos": [], "sector": "s"}), \
                mock.patch.object(ronda.scalping, "evaluar", return_value=ev) as ev_mock:
            ab, rech = ronda._entrada_forzada(s, P, datetime.now(timezone.utc), 1, [c])
        self.assertEqual(ab, [])
        ev_mock.assert_called()                                   # papel: el veto del Guardián no lo descarta; sigue a la cotización
        self.assertFalse(any("mint" in r for r in rech))

    def test_peligro_duro_nunca_se_salta(self):
        self.assertIsNotNone(operativa.peligro_duro({"resultado": "VETO", "flags": [{"cod": "freeze", "sev": "veto", "txt": "freeze authority activa"}]}))
        self.assertIsNotNone(operativa.peligro_duro({"resultado": "VETO", "flags": [{"cod": "honeypot", "sev": "veto", "txt": "honeypot"}]}))
        self.assertIsNotNone(operativa.peligro_duro({"resultado": "SIN_DATOS", "flags": []}))
        self.assertIsNone(operativa.peligro_duro({"resultado": "VETO", "flags": [{"cod": "liquidez", "sev": "veto", "txt": "liq"}]}))
        self.assertIsNone(operativa.peligro_duro({"resultado": "PASA", "flags": []}))

    def test_evaluar_forzada_ignora_senales_pero_exige_cotizacion_real(self):
        c = {"contract": MINTS[0], "chain": "solana", "pool": "p", "price": 0.1, "liquidity": 4_000, "buys": {"m5": 0}, "sells": {"m5": 9}}
        cst = {"costos_totales_pct": 0.01, "qc": {}, "qv": {}}
        with mock.patch.object(scalping, "velas_1m", return_value=[]), mock.patch.object(scalping, "costos_ida_vuelta", return_value=cst):
            normal = scalping.evaluar(c, 5.0)
            forz = scalping.evaluar(c, 5.0, forzada=True)
        self.assertFalse(normal["ok"])                       # liquidez 4k < 8k y sin velas
        self.assertTrue(forz["ok"] and forz["plan"] and forz["filtros_ignorados"])
        with mock.patch.object(scalping, "velas_1m", return_value=[]), mock.patch.object(scalping, "costos_ida_vuelta", return_value=None):
            self.assertFalse(scalping.evaluar(c, 5.0, forzada=True)["ok"])   # sin ruta real de venta: no hay entrada
        c["liquidity"] = 2_000
        with mock.patch.object(scalping, "velas_1m", return_value=[]), mock.patch.object(scalping, "costos_ida_vuelta", return_value=cst):
            self.assertFalse(scalping.evaluar(c, 5.0, forzada=True)["ok"])   # bajo el mínimo forzado de $3,000


class TestEstadoYDuplicados(unittest.TestCase):
    def test_estado_se_recupera_entre_rondas(self):
        with tempfile.TemporaryDirectory() as d:
            s = estado([posicion(edad_min=1)])
            ronda.save_json(os.path.join(d, "estado.json"), s)
            s2 = ronda.load_json(os.path.join(d, "estado.json"), None)
            self.assertEqual(s2["open_positions"][0]["contract"], MINTS[0])
            self.assertEqual(s2["open_positions"][0]["objetivo_neto_usd"], 0.10)

    def test_orden_duplicada_no_se_ejecuta(self):
        s = estado()
        s["ordenes"] = {"C-R1-dup": {"estado": "EJECUTADA"}}
        t = {"id": "C-R1-dup", "token": "A", "mint": MINTS[0], "lado": "COMPRA", "monto_usd": 3.0}
        r = mesa.ejecutar(s, t, 15)
        self.assertEqual(r["estado"], "DEVUELTO")
        self.assertTrue(any("duplicada" in m for m in r["motivos"]))


class TestVentasFallidasScalping(unittest.TestCase):
    def test_fallo_reintentos_y_atascada_con_alerta(self):
        s = estado([posicion(edad_min=6, objetivo_neto_usd=0.0)])   # valor 5.30 > costo: salida en ganancia, se intenta vender
        intentos = []
        def falla(st, t, eq):
            intentos.append(t["slippage_max_bps"])
            return {"estado": "FALLIDA", "motivos": ["slippage"]}
        with mock.patch.object(salidas, "valorar", return_value=(5.30, 0.53)), \
                mock.patch.object(salidas.datos, "ds_token_pairs", return_value=[]), \
                mock.patch.object(mesa, "cotizar_venta", return_value={"outAmount": "5000000", "inAmount": "1", "priceImpactPct": "0", "slippageBps": 300}), \
                mock.patch.object(mesa, "ejecutar", side_effect=falla), \
                mock.patch.object(mesa, "estado_posicion_onchain", return_value=("simulada", None)):
            _, cerradas, _, fallos, _ = ronda.revisar_abiertas(s, P, datetime.now(timezone.utc), 1, False)
        self.assertEqual(cerradas, [])
        self.assertEqual(intentos, [300, 600, 1000])
        self.assertTrue(s["open_positions"][0].get("atascada"))
        self.assertTrue(any("ATASCADA" in a for a in operativa.RONDA["alertas"]))

    def test_papel_marca_fill_simulado(self):
        import inspect
        src = inspect.getsource(mesa)
        self.assertIn("PAPEL: las cifras son la cotización real de Jupiter", src)


class TestSenalScalping(unittest.TestCase):
    def velas(self, n=20, subida=0.002, vol_final=3.0):
        base = int(time.time() // 60) * 60 - 60 * (n + 1)
        out, px = [], 1.0
        for i in range(n):
            o = px
            px = px * (1 + subida)
            v = 100.0 * (vol_final if i >= n - 3 else 1.0)
            out.append((base + 60 * i, o, max(o, px) * 1.001, min(o, px) * 0.999, px, v))
        return out

    def test_senal_ok_con_costos_bajos(self):
        c = {"chain": "solana", "contract": MINTS[0], "pool": "P", "token": "T", "liquidity": 100_000,
             "buys": {"m5": 30}, "sells": {"m5": 10}}
        cs = {"costos_totales_pct": 0.004, "qc": {}, "qv": {}}
        with mock.patch.object(scalping, "velas_1m", return_value=self.velas()), \
                mock.patch.object(scalping, "costos_ida_vuelta", return_value=cs):
            r = scalping.evaluar(c, 5.0)
        self.assertTrue(r["ok"], r["motivos"])
        self.assertLessEqual(r["plan"]["stop_pct"], SCALPING["stop_max_pct"])
        self.assertGreater(r["plan"]["objetivo_neto_pct"], 0)

    def test_rechaza_si_movimiento_no_cubre_costos(self):
        c = {"chain": "solana", "contract": MINTS[0], "pool": "P", "token": "T", "liquidity": 100_000,
             "buys": {"m5": 30}, "sells": {"m5": 10}}
        cs = {"costos_totales_pct": 0.20, "qc": {}, "qv": {}}
        with mock.patch.object(scalping, "velas_1m", return_value=self.velas()), \
                mock.patch.object(scalping, "costos_ida_vuelta", return_value=cs):
            r = scalping.evaluar(c, 5.0)
        self.assertFalse(r["ok"])
        self.assertTrue(any("no supera costos" in m for m in r["motivos"]))

    def test_rechaza_liquidez_baja(self):
        c = {"chain": "solana", "contract": MINTS[0], "pool": "P", "token": "T", "liquidity": 5_000,
             "buys": {"m5": 30}, "sells": {"m5": 10}}
        with mock.patch.object(scalping, "velas_1m", return_value=self.velas()), \
                mock.patch.object(scalping, "costos_ida_vuelta", return_value={"costos_totales_pct": 0.004}):
            r = scalping.evaluar(c, 5.0)
        self.assertFalse(r["ok"])


if __name__ == "__main__":
    unittest.main()


class TestBucleDefinidoAntesDeMain(unittest.TestCase):
    def test_if_name_main_al_final(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ronda.py"), encoding="utf-8").read()
        self.assertGreater(src.index('if __name__ == "__main__":'), src.rindex("\ndef bucle_scalping("))
        self.assertTrue(hasattr(ronda, "bucle_scalping"))


class TestCompuestoYAdvertencia(unittest.TestCase):
    def test_tamano_base_5_sin_cierre_previo(self):
        s = estado(); s["closed_positions"] = []
        self.assertAlmostEqual(gobierno.tamano_compuesto(s), 5.0)

    def test_tamano_igual_al_ingreso_neto_de_la_ultima_cerrada(self):
        s = estado(); s["ultimo_ingreso_neto_usd"] = 6.81
        self.assertAlmostEqual(gobierno.tamano_compuesto(s), 6.81)
        s2 = estado(); s2["closed_positions"] = [{"ejec": True, "cost_total": 5.0, "realized_pnl": 1.81}]
        self.assertAlmostEqual(gobierno.tamano_compuesto(s2), 6.81)

    def test_tamano_topado_por_usdc_y_tope_15(self):
        s = estado(); s["ultimo_ingreso_neto_usd"] = 20.0
        self.assertLessEqual(gobierno.tamano_compuesto(s), s["cash"] - 0.05 + 1e-9)
        s = estado(); s["ultimo_ingreso_neto_usd"] = 20.0; s["cash"] = 30.0
        self.assertAlmostEqual(gobierno.tamano_compuesto(s), 15.0 - s["reserva_usd"])

    def test_real_mantiene_tope_5(self):
        with mock.patch.object(ajustes, "modo", return_value="real"):
            m, rech, notas = gobierno.tesorero_revisar(estado(), 9.0, "CLEARED")
        self.assertEqual(m, 5.0)

    def test_advertencia_guardian_texto(self):
        t = ajustes.advertencia_guardian({"veredicto": "REJECTED", "flags": [{"cod": "mint", "txt": "mint authority activa"}]})
        self.assertTrue(t.startswith("advertencia del Guardián: REJECTED"))
        self.assertIn("mint authority activa", t)
