import os as _os
_os.environ["MESA_PAPEL_CHALLENGED"] = "0"   # las pruebas verifican la regla estricta
"""Pruebas del 'prompt definitivo': Guardián (top10/holders), capital con reserva, ventas fallidas, costos, persistencia,
idempotencia, papel sin firmar, modo real bloqueado y límites. Todo con mocks: sin red, sin claves, sin transacciones."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.environ["MESA_REGISTRO"] = "/tmp/mesa_test_registro"
os.environ.pop("SOLANA_PRIVATE_KEY", None)
os.environ["MODO"] = "papel"
import datos, guardian, gobierno, operativa  # noqa: E402
from config import BASE_MINT, LIMITES, PERFILES  # noqa: E402
from ejecutor import jupiter, mesa, rpc, seguridad  # noqa: E402
from ejecutor.ajustes import SOL_MINT, modo  # noqa: E402

MINT = "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm"
P = PERFILES["agresivo"]


def quote(lado="COMPRA", monto=5_000_000, out=43_000_000):
    ent, sal = (BASE_MINT, MINT) if lado == "COMPRA" else (MINT, BASE_MINT)
    return {"inputMint": ent, "outputMint": sal, "inAmount": str(monto), "outAmount": str(out), "otherAmountThreshold": str(int(out * .97)),
            "priceImpactPct": "0.0004", "slippageBps": 300, "routePlan": [{"swapInfo": {"label": "Mock"}}], "_ts": time.time()}


def ticket(**kw):
    t = {"id": "C-R1-X", "token": "WIF", "mint": MINT, "lado": "COMPRA", "monto_usd": 5.0, "monto_aprobado_usd": 5.0, "slippage_max_bps": 300,
         "stop": 0.098, "objetivo": 0.15, "precio_ref": 0.115, "guardian": "CLEARED", "tesorero_ok": True, "puntaje": 75, "cotizacion": quote()}
    t.update(kw)
    return t


def estado(**kw):
    s = {"open_positions": [], "cash": 13.14, "reserva_usd": 1.86}
    s.update(kw)
    return s


FAKE_SW = {"swapTransaction": "AAAA", "prioritizationFeeLamports": 25000, "lastValidBlockHeight": 1}


# --------------------------------------------------------------------------- Guardián
def reporte(top10=30.0, holders=500, score=1, n=10):
    w = list(range(n, 0, -1))
    tot = sum(w)
    th = [{"owner": f"O{i}", "address": f"A{i}", "pct": top10 * x / tot, "insider": False} for i, x in enumerate(w)]
    d = {"rugged": False, "mintAuthority": None, "freezeAuthority": None, "topHolders": th, "markets": [], "risks": [],
         "score_normalised": score, "creator": "DEV", "creatorBalance": 0, "totalMarketLiquidity": 50000}
    if holders is not None:
        d["totalHolders"] = holders
    return d


def cand(liq=50000):
    return {"chain": "solana", "contract": MINT, "token": "T", "liquidity": liq, "source": "test", "dex": "x",
            "buys": {"h1": 20, "h6": 40}, "sells": {"h1": 10, "h6": 20}, "price": 0.1}


def veredicto(rep, liq=50000):
    with mock.patch.object(datos, "rugcheck", return_value=rep):
        return guardian.revisar(cand(liq), P, {}, time.time())


class TestGuardian(unittest.TestCase):
    def test_top10_bajo_cleared(self):
        self.assertEqual(veredicto(reporte(top10=30))["veredicto"], "CLEARED")
        self.assertEqual(veredicto(reporte(top10=35))["veredicto"], "CLEARED")

    def test_top10_moderado_challenged(self):
        for v in (35.5, 50, 60):
            r = veredicto(reporte(top10=v))
            self.assertEqual(r["veredicto"], "CHALLENGED", v)
            self.assertTrue(any(f["cod"] == "top10_moderado" for f in r["flags"]))

    def test_top10_alto_nunca_cleared(self):
        for v in (60.5, 75, 95):
            r = veredicto(reporte(top10=v))
            self.assertNotEqual(r["veredicto"], "CLEARED", v)
            self.assertEqual(r["veredicto"], "REJECTED", v)

    def test_minimo_100_holders(self):
        self.assertEqual(veredicto(reporte(holders=99))["veredicto"], "REJECTED")
        self.assertEqual(veredicto(reporte(holders=100))["veredicto"], "CLEARED")

    def test_dato_desconocido_no_es_seguro(self):
        self.assertEqual(veredicto(reporte(holders=None))["veredicto"], "CHALLENGED")
        r = reporte(); r["topHolders"] = []
        self.assertEqual(veredicto(r)["veredicto"], "CHALLENGED")
        r = reporte(); r["score_normalised"] = None
        self.assertEqual(veredicto(r)["veredicto"], "CHALLENGED")

    def test_rugcheck_caido_con_respaldo_nunca_cleared(self):
        info = {"top10_pct": 10, "dev_pct": 1, "mint_authority": "no", "freeze_authority": "no", "is_honeypot": "no"}
        with mock.patch.object(datos, "rugcheck", return_value=None), mock.patch.object(datos, "gt_token_info", return_value=info):
            r = guardian.revisar(cand(), P, {}, time.time())
        self.assertEqual(r["veredicto"], "CHALLENGED")

    def test_sin_ninguna_fuente_rejected(self):
        with mock.patch.object(datos, "rugcheck", return_value=None), mock.patch.object(datos, "gt_token_info", return_value=None):
            r = guardian.revisar(cand(), P, {}, time.time())
        self.assertEqual(r["veredicto"], "REJECTED")

    def test_liquidez_minima_8k(self):
        self.assertEqual(veredicto(reporte(), liq=7_000)["veredicto"], "REJECTED")

    def test_tesorero_no_autoriza_lo_rechazado(self):
        for v in ("REJECTED", "CHALLENGED"):
            m, rech, _ = gobierno.tesorero_revisar(estado(), 3.0, v)
            self.assertIsNone(rech)                               # papel: Guardián solo advierte
        from unittest import mock
        from ejecutor import ajustes
        with mock.patch.object(ajustes, "modo", return_value="real"):
            m, rech, _ = gobierno.tesorero_revisar(estado(), 3.0, "REJECTED")
            self.assertEqual(m, 0.0); self.assertIn("REJECTED", rech)   # real: sin cambios

    def test_puntaje_alto_no_anula_rechazo(self):
        c = dict(cand(), pool="P", price=0.115, ts_datos=time.time(), nota_sent=9, vol={"h24": 1e6},
                 inv={"hechos": ["a", "b", "c"], "flags": [], "rumores": []})
        plan = {"estrategia": "X", "score": 10, "stop": 0.098, "objetivo": 0.15, "stop_pct": 0.1, "target_pct": 0.3, "invalidacion_px": 0.09,
                "invalidacion": "x", "horizonte_min": 60, "motivo": "m", "temporalidad": "5m", "rr": 2}
        self.assertGreaterEqual(gobierno.puntaje(c, plan)[0], 90)
        guard = {"veredicto": "REJECTED", "resumen": "veto", "flags": [], "evidencia": {}}
        px = {MINT: {"usd": 0.115, "decimales": 6}, SOL_MINT: {"usd": 62}}
        from unittest import mock as _m
        from ejecutor import ajustes as _aj
        with _m.patch.object(_aj, "modo", return_value="real"), \
                mock.patch.object(jupiter, "precio_usd", return_value=px), \
                mock.patch.object(mesa, "ejecutar", side_effect=AssertionError("no debe llegar al Ejecutor")):
            pos, fallo = operativa.abrir(estado(), P, c, plan, "A", 3.0, {}, __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
                                         1, guard, c["inv"], "s", None, 9, 15.0)
        self.assertIsNone(pos); self.assertEqual(fallo["lado"], "NO_TRADE")


# --------------------------------------------------------------------------- Capital
class TestCapital(unittest.TestCase):
    def test_reserva_dentro_del_tope(self):
        s = {"open_positions": [], "cash": 15.0}
        gobierno.preparar_capital(s, 62.0)
        self.assertAlmostEqual(s["reserva_usd"], 1.86)
        self.assertAlmostEqual(s["cash"], 15.0 - 1.86)
        import tesorero as tz
        self.assertAlmostEqual(tz.equity(s), 15.0)           # USDC + reserva = tope
        gobierno.preparar_capital(s, 62.0)                    # no vuelve a descontar ni aumenta
        self.assertAlmostEqual(s["cash"], 13.14)

    def test_reserva_que_no_cabe_no_opera(self):
        s = {"open_positions": [], "cash": 15.0}
        gobierno.preparar_capital(s, 600.0)                   # 0.03 SOL = $18 > $15
        self.assertIn("no cabe", s["reserva_error"])
        r = mesa.ejecutar(s, ticket(), 15)
        self.assertEqual(r["estado"], "DEVUELTO"); self.assertTrue(any("reserva" in m for m in r["motivos"]))

    def test_precio_sol_desconocido_no_opera(self):
        s = {"open_positions": [], "cash": 15.0}
        gobierno.preparar_capital(s, None)
        self.assertEqual(mesa.ejecutar(s, ticket(), 15)["estado"], "DEVUELTO")

    def test_patrimonio_conservador_con_posiciones(self):
        import tesorero as tz
        pos = {"ejec": True, "cost_total": 5.1, "qty": 10, "qty_initial": 10, "valor_actual": 5.5, "gas_out": 0.02}
        s = estado(open_positions=[pos])
        self.assertAlmostEqual(tz.equity(s), 13.14 + 1.86 + 5.48)       # cotización de venta - costo de salida
        pos2 = dict(pos); del pos2["valor_actual"]                      # sin cotización: costo x 0.95 - salida
        self.assertAlmostEqual(tz.valor_liq(pos2), 5.1 * 0.95 - 0.02)

    def test_capital_nunca_sube_solo(self):
        s = {"open_positions": [], "cash": 20.0}                         # saldo irreal > tope
        gobierno.preparar_capital(s, 62.0)
        self.assertLessEqual(s["cash"] + s["reserva_usd"], LIMITES["capital_max_usd"] + 1e-9)

    def test_limites_fuera_de_rango_bloquean(self):
        casos = [dict(monto_usd=5.01, monto_aprobado_usd=4.0), dict(slippage_max_bps=301), dict(puntaje=54),
                 dict(tesorero_ok=False)]   # papel: el Guardián ya no bloquea; el monto no puede superar lo aprobado
        for kw in casos:
            self.assertEqual(mesa.ejecutar(estado(), ticket(**kw), 15)["estado"], "DEVUELTO", kw)
        self.assertEqual(mesa.ejecutar(estado(cash=3.0), ticket(), 15)["estado"], "DEVUELTO")   # USDC insuficiente

    def test_pausa_y_stop_total_son_mecanismos_separados(self):
        os.environ["PAUSA"] = "1"
        try:
            self.assertTrue(mesa.limites(estado(), ticket(), 15))                  # compra bloqueada
            venta = ticket(lado="VENTA", qty_raw=1000)
            self.assertEqual(mesa.limites(estado(), venta, 15), [])                # salida permitida con PAUSA
        finally:
            os.environ.pop("PAUSA")
        s = estado()
        gobierno.chequear_paros(s, 9.5)
        self.assertIn("patrimonio", s["stop_total"])
        self.assertTrue(mesa.limites(s, ticket(), 15))
        self.assertEqual(mesa.limites(s, ticket(lado="VENTA", qty_raw=1000), 15), [])
        s2 = estado(); gobierno.chequear_paros(s2, 12.0)
        self.assertFalse(s2.get("stop_total"))


# --------------------------------------------------------------------------- Ventas fallidas
class TestVentasFallidas(unittest.TestCase):
    def venta(self):
        return {"id": "V-R1-x", "token": "WIF", "mint": MINT, "lado": "VENTA", "qty_raw": 1_000_000, "slippage_max_bps": 300,
                "stop": 0.1, "objetivo": 0.2, "guardian": "CLEARED", "tesorero_ok": True}

    def test_tres_intentos_3_6_10_con_estado_y_cotizacion_nueva(self):
        usados, onchain, cot = [], [], []
        def fake_q(mint, qty, bps):
            cot.append(bps); return quote("VENTA", 1_000_000, 100_000) | {"slippageBps": bps}
        def fake_ej(state, t, eq):
            usados.append(t["slippage_max_bps"]); return {"estado": "FALLIDA", "motivos": ["Slippage exceeded"]}
        def fake_onchain(pos, qty):
            onchain.append(1); return "abierta", qty
        with mock.patch.object(mesa, "cotizar_venta", fake_q), mock.patch.object(mesa, "ejecutar", fake_ej), \
                mock.patch.object(mesa, "estado_posicion_onchain", fake_onchain):
            r = mesa.vender_con_reintentos(estado(), self.venta(), 15)
        self.assertEqual(r["estado"], "ATASCADA")
        self.assertEqual(usados, [300, 600, 1000]); self.assertEqual(cot, [300, 600, 1000])
        self.assertEqual(len(onchain), 3)                      # estado on-chain consultado antes de CADA intento

    def test_si_on_chain_ya_no_hay_saldo_no_reintenta(self):
        with mock.patch.object(mesa, "estado_posicion_onchain", return_value=("cerrada", 0)), \
                mock.patch.object(mesa, "cotizar_venta", side_effect=AssertionError("no debe cotizar")):
            r = mesa.vender_con_reintentos(estado(), self.venta(), 15)
        self.assertEqual(r["estado"], "PENDIENTE")

    def test_si_no_se_puede_consultar_no_reintenta(self):
        with mock.patch.object(mesa, "estado_posicion_onchain", return_value=("desconocida", None)):
            self.assertEqual(mesa.vender_con_reintentos(estado(), self.venta(), 15)["estado"], "PENDIENTE")

    def test_ampliacion_de_slippage_nunca_en_compras(self):
        t = ticket(slippage_max_bps=600, cotizacion=quote() | {"slippageBps": 600})
        self.assertEqual(mesa.ejecutar(estado(), t, 15)["estado"], "DEVUELTO")


# --------------------------------------------------------------------------- Costos
class TestCostos(unittest.TestCase):
    def test_costos_por_separado_y_cotizado_vs_recibido(self):
        q = quote()
        dg = mesa.desglose(q, FAKE_SW, "COMPRA", True, 62.0, 5.0)
        for k in ("comision_red_usd", "priority_fee_usd", "slippage_usd", "price_impact_usd", "apertura_cuenta_token_usd", "renta_recuperada_usd"):
            self.assertIn(k, dg)
        self.assertAlmostEqual(dg["comision_red_usd"], 5000 / 1e9 * 62)
        self.assertAlmostEqual(dg["priority_fee_usd"], 25000 / 1e9 * 62)
        self.assertAlmostEqual(dg["apertura_cuenta_token_usd"], jupiter.RENTA_ATA_SOL * 62)
        self.assertAlmostEqual(dg["price_impact_usd"], 0.0004 * 5.0)
        self.assertEqual(dg["slippage_usd"], 0.0); self.assertFalse(dg["slippage_real_medido"])      # papel: sin fill real
        real = mesa.desglose(q, FAKE_SW, "COMPRA", True, 62.0, 5.0, fee_real_lamports=30000, recibido_raw=int(43_000_000 * 0.99))
        self.assertAlmostEqual(real["slippage_usd"], 0.01 * 5.0, places=6)                              # cotizado 43.0 vs recibido 42.57
        self.assertAlmostEqual(real["priority_fee_usd"], 25000 / 1e9 * 62)

    def test_papel_registra_recibido_nulo(self):
        with mock.patch.object(jupiter, "construir_swap", return_value=FAKE_SW), mock.patch.object(mesa, "_precio_sol", return_value=62.0):
            r = mesa.ejecutar(estado(), ticket(id="C-R9-costos"), 15)
        self.assertEqual(r["estado"], "EJECUTADA")
        self.assertIsNone(r["recibido_out_raw"]); self.assertEqual(r["cotizado_out_raw"], 43_000_000)


# --------------------------------------------------------------------------- Persistencia, idempotencia, papel/real
class TestPersistencia(unittest.TestCase):
    def test_estado_se_recupera_en_ejecucion_nueva(self):
        import ronda
        with tempfile.TemporaryDirectory() as d:
            s = estado(rounds=7, ultima_ronda_procesada=7, ordenes={"C-R7-X": {"estado": "EJECUTADA"}}, stop_total=None,
                       open_positions=[{"ejec": True, "token": "WIF", "qty_raw": 43415024, "peak": 0.12, "trail_on": True}])
            ronda.save_json(os.path.join(d, "estado.json"), s)
            self.assertFalse(os.path.exists(os.path.join(d, "estado.json.tmp")))       # escritura atómica: sin temporales
            out = subprocess.run([sys.executable, "-c", "import json,sys;sys.path.insert(0,%r);import ronda;"
                                  "s=ronda.load_json(%r,None);print(json.dumps([s['rounds'],s['ultima_ronda_procesada'],s['ordenes'],"
                                  "s['open_positions'][0]['qty_raw'],s['open_positions'][0]['trail_on'],s['cash']]))" % (RAIZ, os.path.join(d, "estado.json"))],
                                 capture_output=True, text=True, cwd=RAIZ, timeout=60)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(json.loads(out.stdout), [7, 7, {"C-R7-X": {"estado": "EJECUTADA"}}, 43415024, True, 13.14])

    def test_recuperacion_de_orden_pendiente(self):
        s = estado(orden_pendiente={"firma": "SIG", "ticket": "C-R3-X", "ultimo_bloque": 5})
        with mock.patch.object(jupiter, "estado_firma", return_value=("confirmada", None)):
            txt = mesa.recuperar(s)
        self.assertIn("confirmada", txt); self.assertIsNone(s["orden_pendiente"]); self.assertEqual(s["ordenes"]["C-R3-X"]["estado"], "EJECUTADA")
        s = estado(orden_pendiente={"firma": "SIG", "ticket": "C-R4-X", "ultimo_bloque": 5})
        with mock.patch.object(jupiter, "estado_firma", side_effect=RuntimeError("rpc caído")):
            mesa.recuperar(s)
        self.assertIsNotNone(s["orden_pendiente"])                                      # sin confirmación se mantiene el bloqueo

    def test_no_hay_operaciones_duplicadas(self):
        s = estado()
        with mock.patch.object(jupiter, "construir_swap", return_value=FAKE_SW), mock.patch.object(mesa, "_precio_sol", return_value=62.0):
            r1 = mesa.ejecutar(s, ticket(id="C-R5-DUP", cotizacion=quote()), 15)
            r2 = mesa.ejecutar(s, ticket(id="C-R5-DUP", cotizacion=quote()), 15)
        self.assertEqual(r1["estado"], "EJECUTADA")
        self.assertEqual(r2["estado"], "DEVUELTO"); self.assertIn("duplicada", r2["motivos"][0])
        self.assertEqual(s["ejecutor"]["operaciones"], 1)

    def test_modo_papel_nunca_firma_ni_transmite(self):
        boom = AssertionError("¡el modo papel intentó firmar o transmitir!")
        def rpc_falso(metodo, *a, **k):
            if metodo == "sendTransaction":
                raise boom
            raise RuntimeError("sin red en este test")
        with mock.patch.object(jupiter, "firmar_y_enviar", side_effect=boom), mock.patch.object(jupiter, "_keypair", side_effect=boom), \
                mock.patch.object(rpc, "llamar", rpc_falso), mock.patch.object(jupiter, "construir_swap", return_value=FAKE_SW), \
                mock.patch.object(mesa, "_precio_sol", return_value=62.0):
            r = mesa.ejecutar(estado(), ticket(id="C-R6-PAPEL"), 15)
        self.assertEqual((r["estado"], r["modo"], r["firma"]), ("EJECUTADA", "papel", None))

    def test_modo_real_bloqueado_sin_modo_y_secreto(self):
        try:
            os.environ["MODO"] = "real"; os.environ.pop("SOLANA_PRIVATE_KEY", None)
            self.assertEqual(modo(), "papel")                                   # MODO=real sin secreto => papel
            os.environ["MODO"] = "papel"; os.environ["SOLANA_PRIVATE_KEY"] = "no-es-una-clave-real"
            self.assertEqual(modo(), "papel")                                   # secreto sin MODO=real => papel
            with mock.patch.object(seguridad, "verificar", return_value=[]), self.assertRaises(PermissionError):
                jupiter.firmar_y_enviar("AAAA", "W", [], None)                  # ni siquiera llega a leer la clave
            os.environ["MODO"] = "real"
            self.assertEqual(modo(), "real")                                    # solo con ambos
        finally:
            os.environ["MODO"] = "papel"; os.environ.pop("SOLANA_PRIVATE_KEY", None)


if __name__ == "__main__":
    unittest.main()
