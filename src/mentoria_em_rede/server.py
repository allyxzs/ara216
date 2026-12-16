"""Servidor local (só 127.0.0.1:2160) com API JSON."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import analisar, demo
from .web import PAGINA

PORTA = 2160


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, status: int, corpo: dict) -> None:
        dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self) -> None:  # noqa: N802 (nome da stdlib)
        rota = self.path.split("?")[0]
        if rota == "/":
            dados = PAGINA.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)
        elif rota == "/api/health":
            self._json(200, {"ok": True, "agente": "ara216", "porta": PORTA})
        elif rota == "/api/demo":
            self._json(200, demo())
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path.split("?")[0] != "/api/parear":
            self._json(404, {"erro": "rota não encontrada"})
            return
        tamanho = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
        try:
            entrada = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            self._json(200, analisar(entrada))
        except (ValueError, TypeError, KeyError) as e:
            self._json(400, {"erro": str(e)})

    def log_message(self, *args) -> None:  # silêncio no terminal
        pass


def servir() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", PORTA), Manipulador)
    print(f"🧭 ARA 216 · Mentoria em Rede em http://127.0.0.1:{PORTA} "
          "(só local, Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
