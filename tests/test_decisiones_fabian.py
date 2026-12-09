"""Decisiones de Fabian (12:49): Cazador con todas las categorías y rotación, máximo 3 posiciones de activos distintos
sin recompra, cierre parcial 50% a +30%, alertas de compra/venta ejecutada. Todo con mocks: sin red, sin claves."""
import os
import sys
import time
import unittest
from datetime import datetime, timezone
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.environ["MESA_REGISTRO"] = "/tmp/mesa_test_registro"
os.environ.pop("SOLANA_PRIVATE_KEY", None)
os.environ["MODO"] = "papel"
import cazador, datos, operativa, salidas, tesorero as tz  # noqa: E402
from config import LIMITES, PERFILES  # noqa: E402
from ejecutor import mesa  # noqa: E402

A, B, C_, D_ = "MintAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", "MintBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB", "MintCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC", "MintDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD"
P = PERFILES["agresivo"]


def pos(mint, token="T", cost=4.0):
    return {"id": f"solana:{mint}:1", "token": token, "contract": mint, "chain": "solana", "sector": "s", "ejec": True, "cost_total": cost,
            "qty": 10.0, "qty_initial": 10.0, "gas_out": 0.01, "slip_out": 0.005, "sell_tax": 0.0, "last_price": 1.0, "entry_price": 1.0, "stop": 0.85, "objetivo": 1.3, "realized_pnl": 0.0, "costos_pagados": 0.0}


class TestCazador(unittest.TestCase):
    def test_categoria_solo_con_dato(self):
        self.assertEqual(cazador.categoria({"token": "WIF"}), "memecoin")
        self.assertEqual(cazador.categoria({"token": "AI16Z", "name": "AI agent"}), "ia")
        self.assertEqual(cazador.categoria({"token": "XYZ"}), "desconocida")
        self.assertEqual(cazador.categoria({"token": "XYZ", "info": {"tags": ["defi"]}}), "defi")
        old = datetime.fromtimestamp(time.time() - 60 * 86400, tz=timezone.utc).isoformat()
        self.assertEqual(cazador.categoria({"token": "XYZ", "created_at": old, "liquidity": 2_000_000}), "consolidado")
        self.assertEqual(cazador.categoria({"token": "XYZ", "created_at": old, "liquidity": 50_000}), "desconocida")

    def test_explora_top_volumen_y_busqueda_por_categoria_rotando(self):
        llamadas = []
        def gt(net, kind, pages=(1,)):
            llamadas.append(("gt", kind, pages))
            return [{"chain": "solana", "contract": f"gt{kind}{pages[0]}", "token": "x", "pool": "p"}]
        def ds(q):
            llamadas.append(("ds", q))
            return [{"chain": "solana", "contract": "ds" + q.replace(" ", ""), "token": "y", "pool": "p"}]
        with mock.patch.object(datos, "gt_pools", gt), mock.patch.object(datos, "ds_listas", return_value=[]), \
                mock.patch.object(datos, "ds_buscar", ds), mock.patch.object(datos, "cg_markets", return_value=[]):
            paginas, consultas = [], []
            for r in range(6):
                llamadas.clear()
                cands, info = cazador.explorar({}, P, r, datetime.now(timezone.utc))
                paginas += [x[2] for x in llamadas if x[0] == "gt" and x[1] == "pools"]
                consultas += [x[1] for x in llamadas if x[0] == "ds"]
                self.assertTrue(all(c["chain"] == "solana" for c in cands))
        self.assertEqual(paginas, [(1,), (2,), (3,), (1,), (2,), (3,)])
        self.assertEqual(len(set(consultas)), 6)            # una categoría distinta por ronda

    def test_no_compra_por_popularidad(self):
        c = {"chain": "solana", "contract": A, "token": "A", "pool": "p", "price": 1.0, "liquidity": 50000, "vol": {"h24": 100000},
             "buys": {"h1": 10}, "sells": {"h1": 5}, "pc": {}}
        n1 = cazador.nota(dict(c, origen="gt_top_volumen_p1"))[0]
        n2 = cazador.nota(dict(c, origen="ds_busqueda:ia"))[0]
        self.assertEqual(n1, n2)


class TestPosiciones(unittest.TestCase):
    def st(self, mints):
        return {"open_positions": [pos(m) for m in mints], "cash": 13.0, "reserva_usd": 1.86}

    def test_tres_posiciones_y_no_recompra(self):
        self.assertEqual(LIMITES["max_posiciones"], 3)
        self.assertIsNone(tz.permitido(self.st([A, B]), P, {"chain": "solana", "contract": C_}, "otro_sector", None))
        self.assertIn("sin cupos (3", tz.permitido(self.st([A, B, C_]), P, {"chain": "solana", "contract": D_}, "s", None))
        self.assertIn("no se recompra", tz.permitido(self.st([A]), P, {"chain": "solana", "contract": A}, "s", None))

    def test_ejecutor_bloquea_recompra(self):
        t = {"id": "C-R1", "token": "A", "mint": A, "lado": "COMPRA", "monto_usd": 2.0}
        self.assertTrue(any("no se recompra" in m for m in mesa.limites(self.st([A]), t, 15)))
        self.assertFalse(any("no se recompra" in m for m in mesa.limites(self.st([B]), t, 15)))
        self.assertFalse(any("máximo" in m for m in mesa.limites(self.st([B, C_]), t, 15)))

    def test_al_cerrar_el_capital_vuelve_al_disponible(self):
        s = self.st([A]); s["cash"] = 9.0
        p = s["open_positions"][0]
        s["closed_positions"] = []
        res = {"estado": "EJECUTADA", "modo": "papel", "out_raw": 4_200_000, "in_raw": 10_000_000, "firma": None,
               "costos_red": {"total_usd": 0.01, "renta_ata_sol": 0.0, "sol_usd": 62.0, "prioridad_lamports": 0},
               "desglose": {k: 0.0 for k in operativa.COSTO_KEYS} | {"total_usd": 0.01}, "cotizado_out_raw": 4_200_000, "recibido_out_raw": None}
        p.update(qty_raw=10_000_000, decimales=6, gas_out=0.0)
        with mock.patch.object(mesa, "vender_con_reintentos", return_value=res):
            e, cerrada = tz.vender(s, p, 1.0, 0.42, datetime.now(timezone.utc), "objetivo")
        self.assertTrue(cerrada)
        self.assertAlmostEqual(s["cash"], 9.0 + 4.2 - 0.01 - 0.00031, places=4)     # el USDC vuelve al disponible
        self.assertIn("VENTA EJECUTADA", " ".join(operativa.RONDA["alertas"]))
        self.assertEqual(s["operadas"][A]["ventas"], 1)


class TestCierreParcial(unittest.TestCase):
    def p(self):
        return dict(pos(A), opened_at=datetime.now(timezone.utc).isoformat(), valor_pico=4.0, qty_raw=10_000_000, decimales=6)

    def test_marca_parcial_al_llegar_a_30(self):
        p = self.p()
        with mock.patch.object(salidas, "valorar", return_value=(5.3, 0.53)):       # +32.5%
            motivo, _ = salidas.revisar({}, p, datetime.now(timezone.utc))
        self.assertIsNone(motivo); self.assertTrue(p["parcial_pendiente"]); self.assertTrue(p["trail_on"])
        with mock.patch.object(salidas, "valorar", return_value=(5.0, 0.5)):        # +25%
            salidas.revisar({}, p, datetime.now(timezone.utc))

    def test_sin_parcial_bajo_30(self):
        p = self.p()
        with mock.patch.object(salidas, "valorar", return_value=(4.8, 0.48)):
            salidas.revisar({}, p, datetime.now(timezone.utc))
        self.assertFalse(p.get("parcial_pendiente"))

    def test_venta_parcial_50_no_cierra_la_cuenta(self):
        s = {"open_positions": [], "cash": 9.0, "reserva_usd": 1.86}
        p = self.p(); p["renta_ata_usd"] = 0.12
        res = {"estado": "EJECUTADA", "modo": "papel", "out_raw": 2_650_000, "in_raw": 5_000_000, "firma": None,
               "costos_red": {"total_usd": 0.005, "renta_ata_sol": 0.0, "sol_usd": 62.0, "prioridad_lamports": 0},
               "desglose": {k: 0.0 for k in operativa.COSTO_KEYS} | {"total_usd": 0.005}, "cotizado_out_raw": 2_650_000, "recibido_out_raw": None}
        with mock.patch.object(mesa, "vender_con_reintentos", return_value=res) as v, \
                mock.patch.object(__import__("ejecutor.jupiter", fromlist=["x"]), "cerrar_cuenta_vacia", side_effect=AssertionError("no cerrar cuenta en parcial")):
            e, cerrada = tz.vender(s, p, LIMITES["cierre_parcial_frac"], 0.53, datetime.now(timezone.utc), "cierre parcial 50%")
        self.assertEqual(v.call_args[0][1]["qty_raw"], 5_000_000)                 # 50% de 10,000,000
        self.assertFalse(cerrada); self.assertEqual(p["qty_raw"], 5_000_000)
        self.assertIn("VENTA PARCIAL EJECUTADA", " ".join(operativa.RONDA["alertas"]))


if __name__ == "__main__":
    unittest.main()
