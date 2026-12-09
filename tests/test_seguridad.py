import os as _os
_os.environ["MESA_PAPEL_CHALLENGED"] = "0"   # las pruebas verifican la regla estricta
"""La verificación anti-transferencias rechaza transacciones con fondos hacia terceros (sin red, sin claves reales)."""
import base64
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from solders.hash import Hash  # noqa: E402
from solders.instruction import AccountMeta, Instruction  # noqa: E402
from solders.message import MessageV0  # noqa: E402
from solders.pubkey import Pubkey  # noqa: E402
from solders.signature import Signature  # noqa: E402
from solders.transaction import VersionedTransaction  # noqa: E402

from ejecutor import seguridad as S  # noqa: E402

DUENO = "CBEADkb8TZAXHjVE3zwad4L995GZE7rJcacJ7asebkVG"      # pubkey pública cualquiera (no es del usuario)
TERCERO = "9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM"
WIF = "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
PK = Pubkey.from_string


def tx(*ixs):
    msg = MessageV0.try_compile(PK(DUENO), list(ixs), [], Hash.default())
    return base64.b64encode(bytes(VersionedTransaction.populate(msg, [Signature.default()]))).decode()


def sol_transfer(dest, lamports=1000):   # instrucción construida a mano SOLO en el test
    return Instruction(PK(S.SYSTEM), struct.pack("<IQ", 2, lamports),
                       [AccountMeta(PK(DUENO), True, True), AccountMeta(PK(dest), False, True)])


def spl(tipo, cuentas, extra=b""):
    return Instruction(PK(S.TOKEN), bytes([tipo]) + extra, [AccountMeta(PK(c), i == len(cuentas) - 1, True) for i, c in enumerate(cuentas)])


class TestVerificacion(unittest.TestCase):
    def rechaza(self, t, texto):
        with self.assertRaises(S.TransaccionRechazada) as cm:
            S.verificar(t, DUENO, [USDC, WIF], WIF)
        self.assertIn(texto, str(cm.exception))

    def test_transfer_sol_a_tercero_rechazado(self):
        self.rechaza(tx(sol_transfer(TERCERO)), "transfer de SOL a tercero")

    def test_transfer_sol_a_wsol_propia_aceptado(self):
        obs = S.verificar(tx(sol_transfer(S.ata(DUENO, S.SOL_MINT))), DUENO, [USDC, WIF], WIF)
        self.assertTrue(any("propia" in o for o in obs))

    def test_transfer_spl_a_tercero_rechazado(self):
        t = tx(spl(3, [S.ata(DUENO, USDC), S.ata(TERCERO, USDC), DUENO], struct.pack("<Q", 5)))
        self.rechaza(t, "transfer SPL a tercero")

    def test_transfer_checked_a_tercero_rechazado(self):
        t = tx(spl(12, [S.ata(DUENO, USDC), USDC, S.ata(TERCERO, USDC), DUENO], struct.pack("<QB", 5, 6)))
        self.rechaza(t, "transferChecked SPL a tercero")

    def test_close_account_a_tercero_rechazado(self):
        self.rechaza(tx(spl(9, [S.ata(DUENO, WIF), TERCERO, DUENO])), "closeAccount")

    def test_close_account_a_la_misma_wallet_aceptado(self):
        obs = S.verificar(tx(spl(9, [S.ata(DUENO, WIF), DUENO, DUENO])), DUENO, [USDC, WIF], WIF)
        self.assertTrue(any("closeAccount propia" in o for o in obs))

    def test_approve_delegacion_rechazado(self):
        self.rechaza(tx(spl(4, [S.ata(DUENO, USDC), TERCERO, DUENO], struct.pack("<Q", 5))), "no permitida")

    def test_set_authority_rechazado(self):
        self.rechaza(tx(spl(6, [S.ata(DUENO, USDC), DUENO], bytes([2, 1]) + bytes(PK(TERCERO)))), "no permitida")

    def test_programa_desconocido_rechazado(self):
        ix = Instruction(PK("Memo1UhkJRfHyvLMcVucJwxXeuD728EqVDDwQDxFMNo"), b"hola", [AccountMeta(PK(DUENO), True, False)])
        self.rechaza(tx(ix), "programa no permitido")

    def test_pagador_ajeno_rechazado(self):
        msg = MessageV0.try_compile(PK(TERCERO), [sol_transfer(S.ata(DUENO, S.SOL_MINT))], [], Hash.default())
        t = base64.b64encode(bytes(VersionedTransaction.populate(msg, [Signature.default(), Signature.default()]))).decode()
        self.rechaza(t, "pagador")


if __name__ == "__main__":
    unittest.main()
