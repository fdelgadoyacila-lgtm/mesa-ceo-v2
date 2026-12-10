import os as _os
_os.environ["MESA_PAPEL_CHALLENGED"] = "0"   # las pruebas verifican la regla estricta
"""El Ejecutor no decide: devuelve tickets incompletos, vencidos o sin aprobación; respeta límites duros y kill switch."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MESA_REGISTRO"] = "/tmp/mesa_test_registro"
os.environ.pop("SOLANA_PRIVATE_KEY", None)
os.environ["MODO"] = "papel"
from config import BASE_MINT, LIMITES  # noqa: E402
from ejecutor import jupiter, mesa  # noqa: E402
from ejecutor.ajustes import modo  # noqa: E402
import gobierno  # noqa: E402

MINT = "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm"


def ticket(**kw):
    q = {"inputMint": BASE_MINT, "outputMint": MINT, "inAmount": "5000000", "outAmount": "43000000",
         "otherAmountThreshold": "41700000", "priceImpactPct": "0.0004", "slippageBps": 300, "routePlan": [], "_ts": time.time()}
    t = {"id": "T1", "token": "WIF", "mint": MINT, "lado": "COMPRA", "monto_usd": 5.0, "monto_aprobado_usd": 5.0,
         "slippage_max_bps": 300, "stop": 0.098, "objetivo": 0.15, "precio_ref": 0.115, "guardian": "CLEARED",
         "tesorero_ok": True, "puntaje": 75, "cotizacion": q}
    t.update(kw)
    return t


def estado(**kw):
    s = {"open_positions": [], "cash": 13.14, "reserva_usd": 1.86}
    s.update(kw)
    return s


class TestTicket(unittest.TestCase):
    def test_modo_papel_por_defecto(self):
        self.assertEqual(modo(), "papel")
        os.environ["MODO"] = "real"            # sin clave sigue en papel
        self.assertEqual(modo(), "papel")
        os.environ["MODO"] = "papel"

    def test_firma_bloqueada_en_papel(self):
        with self.assertRaises(PermissionError):
            jupiter._keypair()

    def test_falta_campo(self):
        r = mesa.ejecutar(estado(), ticket(stop=None), 15)
        self.assertEqual(r["estado"], "DEVUELTO"); self.assertIn("falta campo 'stop'", r["motivos"])

    def test_guardian_challenged_no_bloquea_en_papel(self):
        from unittest import mock
        from ejecutor import ajustes
        m = mesa.verificar_ticket(ticket(guardian="CHALLENGED"))
        self.assertFalse(any("Guardián" in x for x in m))
        m = mesa.verificar_ticket(ticket(guardian="REJECTED"))
        self.assertFalse(any("Guardián" in x for x in m))
        with mock.patch.object(ajustes, "modo", return_value="real"):
            self.assertTrue(any("Guardián" in x for x in mesa.verificar_ticket(ticket(guardian="CHALLENGED"))))   # real: solo CLEARED

    def test_puntaje_bajo_devuelto(self):
        self.assertEqual(mesa.ejecutar(estado(), ticket(puntaje=54), 15)["estado"], "DEVUELTO")

    def test_monto_mayor_a_5_devuelto(self):
        self.assertEqual(mesa.ejecutar(estado(), ticket(monto_usd=6.0, monto_aprobado_usd=6.0), 15)["estado"], "DEVUELTO")

    def test_cotizacion_vencida_devuelta(self):
        t = ticket(); t["cotizacion"]["_ts"] -= 60
        r = mesa.ejecutar(estado(), t, 15)
        self.assertEqual(r["estado"], "DEVUELTO"); self.assertTrue(any("vencida" in m for m in r["motivos"]))

    def test_monto_cambiado_devuelto(self):
        t = ticket(); t["cotizacion"]["inAmount"] = "4000000"
        self.assertEqual(mesa.ejecutar(estado(), t, 15)["estado"], "DEVUELTO")

    def test_kill_switch(self):
        os.environ["PAUSA"] = "1"
        try:
            r = mesa.ejecutar(estado(), ticket(), 15)
        finally:
            os.environ.pop("PAUSA")
        self.assertTrue(any("kill switch" in m for m in r["motivos"]))

    def test_perdida_diaria_bloquea_solo_en_real(self):
        from unittest import mock
        from ejecutor import ajustes
        s = estado(); d = mesa.cuadre_del_dia(s); d["realizado_usd"] = -2.0
        self.assertFalse(any("pérdida diaria" in m for m in mesa.limites(s, ticket(), 15)))   # papel: desactivado (Fabian 2026-12-10)
        with mock.patch.object(ajustes, "modo", return_value="real"), mock.patch.object(mesa, "modo", return_value="real"), \
                mock.patch.object(mesa, "_limites_wallet", return_value=[]):
            self.assertTrue(any("pérdida diaria" in m for m in mesa.limites(s, ticket(), 15)))

    def test_stop_total_a_10(self):
        s = estado()
        r = mesa.ejecutar(s, ticket(), 9.99)
        self.assertTrue(any("STOP TOTAL" in m for m in r["motivos"])); self.assertTrue(s.get("stop_total"))

    def test_tope_capital_15(self):
        s = estado(open_positions=[{"ejec": True, "cost_total": 11.0}])
        r = mesa.ejecutar(s, ticket(), 15)
        self.assertTrue(any("capital" in m for m in r["motivos"]))

    def test_max_posiciones(self):
        s = estado(open_positions=[{"ejec": True, "cost_total": 1.0}] * LIMITES["max_posiciones"])
        self.assertTrue(any(f"máximo {LIMITES['max_posiciones']} posiciones" in m for m in mesa.ejecutar(s, ticket(), 15)["motivos"]))

    def test_orden_previa_sin_confirmar(self):
        s = estado(orden_pendiente={"firma": "abc"})
        self.assertTrue(any("sin estado on-chain confirmado" in m for m in mesa.ejecutar(s, ticket(), 15)["motivos"]))

    def test_sin_limite_de_operaciones_dia(self):
        s = estado(); mesa.cuadre_del_dia(s)["operaciones"] = 999
        self.assertFalse(any("operaciones/día" in m for m in mesa.limites(s, ticket(), 15)))

    def test_tesorero_solo_reduce(self):
        m, rech, notas = gobierno.tesorero_revisar(estado(), 9.0, "CLEARED")
        self.assertEqual(m, 9.0); self.assertIsNone(rech)      # papel: interés compuesto, sin tope fijo de $5 (topes: USDC y $15)
        m, rech, _ = gobierno.tesorero_revisar(estado(), 3.0, "CLEARED")
        self.assertEqual(m, 3.0)
        m, rech, _ = gobierno.tesorero_revisar(estado(), 3.0, "CHALLENGED")
        self.assertIsNone(rech)                                   # papel: Guardián solo advierte


if __name__ == "__main__":
    unittest.main()
