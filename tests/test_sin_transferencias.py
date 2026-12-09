import os as _os
_os.environ["MESA_PAPEL_CHALLENGED"] = "0"   # las pruebas verifican la regla estricta
"""Falla si el código de producción contiene cualquier función o constructor de transferencias/retiros."""
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROHIBIDO = [
    r"def\s+\w*(transfer|transferir|retir|withdraw|enviar_a|send_to|drain)\w*\s*\(",
    r"system_program\s*\.\s*transfer", r"from\s+solders\.system_program\s+import", r"TransferParams",
    r"spl\.token", r"transfer_checked\s*\(", r"\btransfer\s*\(", r"create_transfer", r"getTransferInstruction",
    r"set_authority\s*\(", r"\bapprove\s*\(",
]


class TestSinTransferencias(unittest.TestCase):
    def test_codigo_sin_funciones_de_transferencia(self):
        hallazgos = []
        for base, dirs, files in os.walk(RAIZ):
            dirs[:] = [d for d in dirs if d not in ("tests", ".git", "__pycache__", ".venv", "venv")]
            for f in files:
                if not f.endswith(".py"):
                    continue
                p = os.path.join(base, f)
                with open(p, encoding="utf-8") as fh:
                    txt = fh.read()
                for pat in PROHIBIDO:
                    for m in re.finditer(pat, txt, re.IGNORECASE):
                        hallazgos.append(f"{os.path.relpath(p, RAIZ)}: '{m.group(0)}'")
        self.assertEqual(hallazgos, [], "Código de transferencia encontrado:\n" + "\n".join(hallazgos))

    def test_el_detector_funciona(self):
        muestra = "def transferir_a(dest):\n    ix = system_program.transfer(TransferParams(...))\n"
        self.assertTrue(any(re.search(p, muestra, re.IGNORECASE) for p in PROHIBIDO))


if __name__ == "__main__":
    unittest.main()
