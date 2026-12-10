import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ejecutor import ajustes  # noqa: E402


class TestChallengedPapel(unittest.TestCase):
    def setUp(self):
        self._env = dict(os.environ)

    def tearDown(self):
        os.environ.clear(); os.environ.update(self._env)

    def test_papel_acepta_challenged_no_rejected(self):
        os.environ.pop("SOLANA_PRIVATE_KEY", None); os.environ["MODO"] = "papel"; os.environ["MESA_PAPEL_CHALLENGED"] = "1"
        self.assertTrue(ajustes.guardian_aprueba("CLEARED"))
        self.assertTrue(ajustes.guardian_aprueba("CHALLENGED"))
        self.assertTrue(ajustes.guardian_aprueba("REJECTED"))   # papel: Guardián informativo
        self.assertTrue(ajustes.guardian_aprueba(None))         # papel: el Guardián nunca bloquea
        os.environ["MESA_PAPEL_GUARDIAN"] = "1"
        self.assertTrue(ajustes.guardian_aprueba("REJECTED"))

    def test_real_solo_cleared(self):
        os.environ["MODO"] = "real"; os.environ["SOLANA_PRIVATE_KEY"] = "x"; os.environ["MESA_PAPEL_CHALLENGED"] = "1"
        self.assertTrue(ajustes.guardian_aprueba("CLEARED"))
        self.assertFalse(ajustes.guardian_aprueba("CHALLENGED"))
        self.assertFalse(ajustes.guardian_aprueba("REJECTED"))


if __name__ == "__main__":
    unittest.main()
