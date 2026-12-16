import json
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mentoria_em_rede.core import analisar, demo, grafico_svg, mascarar, relatorio_texto
from mentoria_em_rede.server import Manipulador


class TestNucleo(unittest.TestCase):
    def test_demo_pares_e_status(self):
        r = demo()
        self.assertEqual(r["total_pares"], 5)
        self.assertEqual(r["resumo_status"],
                         {"em-dia": 2, "atrasado": 1, "sem-encontro": 2})
        pares = {(p["mentor"].split()[0], p["mentorado"].split()[0]) for p in r["pares"]}
        self.assertIn(("Marina", "Sara"), pares)
        self.assertIn(("Otávio", "Tiago"), pares)

    def test_capacidade_respeitada(self):
        r = demo()
        for carga in r["carga_mentores"]:
            self.assertLessEqual(carga["mentorados"], carga["capacidade"])

    def test_sem_par_com_motivo(self):
        r = demo()
        self.assertEqual(len(r["sem_par"]), 1)
        self.assertIn("musica", r["sem_par"][0]["motivo"])

    def test_trilha_e_proximo_sugerido(self):
        r = demo()
        sara = next(p for p in r["pares"] if p["mentorado"].startswith("Sara"))
        self.assertEqual(sara["total_encontros"], 3)
        self.assertEqual(sara["ultimo_encontro"], "2026-12-09")
        self.assertEqual(sara["proximo_sugerido"], "2026-12-23")
        self.assertEqual(sara["status"], "em-dia")
        tiago = next(p for p in r["pares"] if p["mentorado"].startswith("Tiago"))
        self.assertEqual(tiago["status"], "atrasado")

    def test_determinismo_mascaramento_e_erros(self):
        self.assertEqual(relatorio_texto(demo()), relatorio_texto(demo()))
        self.assertEqual(grafico_svg(demo()), grafico_svg(demo()))
        self.assertEqual(mascarar("sala?token=abc"), "sala?token=••••")
        with self.assertRaises(ValueError):
            analisar({"mentores": [], "mentorados": []})
        with self.assertRaises(ValueError):
            analisar({"referencia": "ontem",
                      "mentores": [{"nome": "A", "areas": ["x"]}],
                      "mentorados": [{"nome": "B", "area": "x"}]})


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def test_health_demo_pagina_e_post(self):
        with urllib.request.urlopen(self.base + "/api/health") as resp:
            self.assertEqual(json.load(resp),
                             {"ok": True, "agente": "ara216", "porta": 2160})
        with urllib.request.urlopen(self.base + "/api/demo") as resp:
            self.assertEqual(json.load(resp)["total_pares"], 5)
        with urllib.request.urlopen(self.base + "/") as resp:
            pagina = resp.read().decode("utf-8")
        self.assertIn("Mentoria", pagina)
        self.assertIn("Trilha de encontros", pagina)
        corpo = json.dumps({"programa": "Teste", "referencia": "2026-12-16",
                            "mentores": [{"nome": "A", "areas": ["x"], "capacidade": 1}],
                            "mentorados": [{"nome": "B", "area": "x"}]}).encode()
        req = urllib.request.Request(self.base + "/api/parear", data=corpo,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(json.load(resp)["total_pares"], 1)


if __name__ == "__main__":
    unittest.main()
