<p align="center"><img src="assets/demo.gif" alt="ARA 216 em ação: pares conectados por linhas e trilha de encontros" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 216" width="120"></p>

# ARA 216 · Mentoria em Rede

**Conectar mentores e mentorados com acompanhamento — pareamento com critério e trilha que não deixa ninguém esfriar.**

O ARA 216 pareia mentores e mentorados por área e interesses compartilhados,
respeitando a capacidade de cada mentor, e acompanha cada par: trilha de
encontros realizados, dias desde o último, próximo sugerido no ritmo quinzenal
(+14 dias) e status **em dia / atrasado** (mais de 21 dias sem encontro) /
**sem encontro**. Quem fica sem par aparece com o motivo, para recrutar mentores
na área certa. Roda 100% local, em Python só com a biblioteca padrão.

## O que faz

- **Pareamento determinístico** — compatibilidade = interesses em comum, desempate estável, capacidade respeitada.
- **Trilha de encontros** — histórico por par, próximo sugerido e alerta de atraso.
- **Sem par com motivo** — área sem mentor ou mentores lotados.
- **Encontros órfãos** — registros que não batem com nenhum par são sinalizados, não somem.
- **UI própria** — azul-noite de vidro, mentores à esquerda e mentorados à direita
  ligados por linhas curvas coloridas pelo status, pílulas por área e a trilha
  de encontros como linha do tempo clicável.

<p align="center"><img src="assets/print.png" alt="Interface do ARA 216: rede de pares e trilha" width="820"></p>

## Demo (saída real, determinística e offline)

```text
$ ./bin/ara216 demo
🧭 Mentoria em Rede — Trilha de Mentoria Girassol (fictício) (referência 2026-12-16)
5 par(es) · em dia 2 · atrasado 1 · sem encontro 2

Pares conectados:

🟠 Otávio (fictício) ⟷ Tiago (fictício) [dados] · compatibilidade 2 (interesses: dados, sql)
    objetivo: migrar de planilhas para SQL
    trilha: 10/11 primeiras consultas SQL
    último há 36 dia(s) · próximo sugerido: 2026-11-24 · atrasado

🟢 Paula (fictícia) ⟷ Uma (fictícia) [design] · compatibilidade 2 (interesses: portfolio, ux)
    objetivo: montar portfólio de UX
    trilha: 05/12 estrutura do portfólio → 12/12 estudo de caso
    último há 4 dia(s) · próximo sugerido: 2026-12-26 · em-dia

🔵 Rafael (fictício) ⟷ Wanda (fictícia) [negocios] · compatibilidade 1 (interesses: financas)
    objetivo: precificar a loja da família
    sem encontro ainda · sugerir primeiro até 2026-12-23

🟢 Marina (fictícia) ⟷ Sara (fictícia) [programacao] · compatibilidade 2 (interesses: carreira, python)
    objetivo: primeiro emprego como dev júnior
    trilha: 18/11 currículo e LinkedIn → 02/12 simulado de entrevista → 09/12 revisão do projeto
    último há 7 dia(s) · próximo sugerido: 2026-12-23 · em-dia

🔵 Marina (fictícia) ⟷ Vitor (fictício) [programacao] · compatibilidade 2 (interesses: open-source, python)
    objetivo: contribuir com open-source
    sem encontro ainda · sugerir primeiro até 2026-12-23

Mentorados sem par (recrutar mentores):
  · Xande (fictício) [musica]: nenhum mentor na área musica```

<p align="center"><img src="assets/grafico.svg" alt="Encontros por par" width="640"></p>

## Como rodar

Pré-requisito: Python 3.10+ (nada é instalado).

```bash
./bin/ara216 demo                        # rede de demonstração fictícia
./bin/ara216 parear exemplo/programa.json
./bin/ara216 grafico assets/grafico.svg  # encontros por par (determinístico)
./bin/ara216 serve                       # UI em http://127.0.0.1:2160
make check                               # testes + gráfico com diff + demo + exemplo
```

Formato de entrada: JSON com `programa`, `referencia` (`2026-12-16`), `mentores`
(`nome`, `areas`, `capacidade`, `interesses`), `mentorados` (`nome`, `area`,
`objetivo`, `interesses`) e `encontros` (`mentor`, `mentorado`, `data`, `tema`).
Veja `exemplo/programa.json`.

## API local (só 127.0.0.1:2160)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara216","porta":2160}` |
| `GET /api/demo` | rede da demo em JSON |
| `POST /api/parear` | corpo = JSON do programa; devolve pares, trilhas e status |

## Testes

```bash
python3 -m unittest discover -s tests -v   # pareamento, capacidade, trilha,
                                           # status, determinismo e servidor
```

## Privacidade

Tudo roda na sua máquina: servidor só em `127.0.0.1`, sem CDN, sem telemetria.
Pessoas da demo são fictícias.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
