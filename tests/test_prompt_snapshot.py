"""Regressão da montagem da curadoria. Sem cliente real ou credenciais."""
import json
import unittest
from unittest.mock import patch

from scripts import prompt_snapshot as snapshot


class TestSnapshot(unittest.TestCase):
    def test_base(self):
        expected = json.loads(snapshot.BASE.read_text(encoding="utf-8"))
        with patch("socket.socket.connect", side_effect=AssertionError("rede")), \
             patch("socket.getaddrinfo", side_effect=AssertionError("DNS")):
            self.assertEqual(snapshot.manifest(), expected["manifest"])

    def test_order_and_history(self):
        rows = json.loads(snapshot.ITEMS.read_text(encoding="utf-8"))
        for case in snapshot.CASES:
            with self.subTest(case=case):
                data = snapshot.capture(case)
                user = data["request"]["messages"][1]["content"]
                urls = [r["url"] for r in rows]
                if case == "inversa":
                    urls.reverse()
                positions = [user.index(url) for url in urls]
                self.assertEqual(positions, sorted(positions))
                for token in ("Caso sintético de memória", "Chamada sintética T1",
                              "coletou 12 posts"):
                    self.assertEqual(token in user, case == "memoria_simulada")

    def test_detects_space_and_parameter(self):
        p = snapshot.pipeline
        original = snapshot.capture("direta")
        with patch.object(p, "SYSTEM_INSTRUCTION", p.SYSTEM_INSTRUCTION + " "):
            changed = snapshot.capture("direta")
        self.assertNotEqual(snapshot.digest(original), snapshot.digest(changed))
        with patch.object(p, "DEEPSEEK_MODEL", "modelo-simulado"):
            changed = snapshot.capture("direta")
        self.assertEqual(original["request"]["messages"], changed["request"]["messages"])
        self.assertNotEqual(snapshot.digest(original), snapshot.digest(changed))
