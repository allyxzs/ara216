"""CLI do ARA 216: demo, parear, grafico, serve, --version."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import __version__
from .core import analisar, demo, grafico_svg, relatorio_texto
from .server import PORTA, servir


def _uso() -> None:
    print(f"""ARA 216 · Mentoria em Rede — conectar mentores e mentorados com acompanhamento

Uso:
  ara216 demo                     rede de demonstração (offline, fictícia)
  ara216 parear <programa.json>   pareia e acompanha o programa do arquivo
  ara216 grafico [saida.svg]      gera o gráfico por par (padrão: assets/grafico.svg)
  ara216 serve                    sobe a UI em 127.0.0.1:{PORTA}
  ara216 --version                versão""")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else ""
    try:
        if comando == "demo":
            sys.stdout.write(relatorio_texto(demo()))
        elif comando == "parear":
            if len(args) < 2:
                print("uso: ara216 parear <programa.json>", file=sys.stderr)
                return 2
            entrada = json.loads(Path(args[1]).read_text(encoding="utf-8"))
            sys.stdout.write(relatorio_texto(analisar(entrada)))
        elif comando == "grafico":
            saida = args[1] if len(args) > 1 else "assets/grafico.svg"
            svg = grafico_svg(demo())
            if saida == "-":
                sys.stdout.write(svg)
            else:
                Path(saida).write_text(svg, encoding="utf-8")
                print(f"gráfico escrito em {saida}")
        elif comando == "serve":
            servir()
        elif comando in ("--version", "-V"):
            print(f"ara216 {__version__}")
        else:
            _uso()
    except (OSError, ValueError, KeyError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
