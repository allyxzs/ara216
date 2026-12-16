"""Núcleo da Mentoria em Rede.

Pareia mentores e mentorados por área e interesses compartilhados
(respeitando a capacidade de cada mentor) e acompanha a trilha de
encontros de cada par: último encontro, próximo sugerido (+14 dias)
e status (em dia / atrasado / sem encontro). Determinístico, local.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

_RE_SEGREDO = re.compile(r"(token|senha|secret|api_key|chave)=[^\s&]+", re.IGNORECASE)


def mascarar(texto: str) -> str:
    return _RE_SEGREDO.sub(r"\1=••••", texto)


def _data(valor: str, campo: str) -> date:
    try:
        return date.fromisoformat(valor)
    except (ValueError, TypeError):
        raise ValueError(f"{campo}: data inválida {valor!r} (use 2026-12-16)") from None


def analisar(entrada: dict) -> dict:
    mentores = entrada.get("mentores") or []
    mentorados = entrada.get("mentorados") or []
    if not mentores:
        raise ValueError("informe ao menos um mentor")
    if not mentorados:
        raise ValueError("informe ao menos um mentorado")
    referencia = _data(entrada.get("referencia") or "2026-12-16", "referencia")

    capacidade = {}
    for m in mentores:
        cap = int(m.get("capacidade") or 1)
        if cap < 1:
            raise ValueError(f"mentor {m.get('nome')}: capacidade deve ser >= 1")
        capacidade[m["nome"]] = cap

    # Candidatos ordenados por compatibilidade (interesses em comum),
    # desempate estável pelos nomes — pareamento guloso determinístico.
    candidatos = []
    for mentor in mentores:
        for mentorado in mentorados:
            if mentorado.get("area") not in (mentor.get("areas") or []):
                continue
            comuns = sorted(set(mentor.get("interesses") or [])
                            & set(mentorado.get("interesses") or []))
            candidatos.append((-(len(comuns)), mentor["nome"], mentorado["nome"],
                               mentor, mentorado, comuns))
    candidatos.sort(key=lambda c: (c[0], c[1], c[2]))

    pares = []
    mentorado_pareado = set()
    carga = {m["nome"]: 0 for m in mentores}
    for neg_comuns, nome_mentor, nome_mentorado, mentor, mentorado, comuns in candidatos:
        if nome_mentorado in mentorado_pareado:
            continue
        if carga[nome_mentor] >= capacidade[nome_mentor]:
            continue
        mentorado_pareado.add(nome_mentorado)
        carga[nome_mentor] += 1
        pares.append({
            "mentor": nome_mentor,
            "mentorado": nome_mentorado,
            "area": mentorado.get("area"),
            "objetivo": mascarar(str(mentorado.get("objetivo") or "")),
            "interesses_comuns": comuns,
            "compatibilidade": -neg_comuns,
            "encontros": [],
        })

    indice_par = {(p["mentor"], p["mentorado"]): p for p in pares}
    encontros_orfaos = []
    for e in entrada.get("encontros") or []:
        quando = _data(e.get("data"), "encontro")
        par = indice_par.get((e.get("mentor"), e.get("mentorado")))
        registro = {"data": quando.isoformat(), "tema": mascarar(str(e.get("tema") or ""))}
        if par is None:
            encontros_orfaos.append({**registro, "mentor": e.get("mentor"),
                                     "mentorado": e.get("mentorado")})
        else:
            par["encontros"].append(registro)

    for par in pares:
        par["encontros"].sort(key=lambda e: e["data"])
        par["total_encontros"] = len(par["encontros"])
        if par["encontros"]:
            ultimo = date.fromisoformat(par["encontros"][-1]["data"])
            par["ultimo_encontro"] = ultimo.isoformat()
            par["proximo_sugerido"] = (ultimo + timedelta(days=14)).isoformat()
            dias = (referencia - ultimo).days
            par["dias_desde_ultimo"] = dias
            par["status"] = "atrasado" if dias > 21 else "em-dia"
        else:
            par["ultimo_encontro"] = None
            par["proximo_sugerido"] = (referencia + timedelta(days=7)).isoformat()
            par["dias_desde_ultimo"] = None
            par["status"] = "sem-encontro"

    pares.sort(key=lambda p: (p["area"] or "", p["mentor"], p["mentorado"]))
    sem_par = []
    for mentorado in mentorados:
        if mentorado["nome"] in mentorado_pareado:
            continue
        tem_mentor_area = any(mentorado.get("area") in (m.get("areas") or [])
                              for m in mentores)
        motivo = ("mentores da área lotados (capacidade cheia)" if tem_mentor_area
                  else f"nenhum mentor na área {mentorado.get('area')}")
        sem_par.append({"nome": mentorado["nome"], "area": mentorado.get("area"),
                        "motivo": motivo})

    return {
        "programa": entrada.get("programa") or "programa sem nome",
        "referencia": referencia.isoformat(),
        "pares": pares,
        "total_pares": len(pares),
        "sem_par": sem_par,
        "encontros_orfaos": encontros_orfaos,
        "carga_mentores": [{"nome": m["nome"], "areas": m.get("areas") or [],
                            "capacidade": capacidade[m["nome"]],
                            "mentorados": carga[m["nome"]]} for m in mentores],
        "resumo_status": {
            s: sum(1 for p in pares if p["status"] == s)
            for s in ("em-dia", "atrasado", "sem-encontro")
        },
    }


def relatorio_texto(r: dict) -> str:
    linhas = [
        f"🧭 Mentoria em Rede — {r['programa']} (referência {r['referencia']})",
        f"{r['total_pares']} par(es) · em dia {r['resumo_status']['em-dia']} · "
        f"atrasado {r['resumo_status']['atrasado']} · "
        f"sem encontro {r['resumo_status']['sem-encontro']}",
        "",
        "Pares conectados:",
    ]
    icones = {"em-dia": "🟢", "atrasado": "🟠", "sem-encontro": "🔵"}
    for p in r["pares"]:
        comuns = ", ".join(p["interesses_comuns"]) or "—"
        linhas.append(
            f"\n{icones[p['status']]} {p['mentor']} ⟷ {p['mentorado']} [{p['area']}] "
            f"· compatibilidade {p['compatibilidade']} (interesses: {comuns})")
        if p["objetivo"]:
            linhas.append(f"    objetivo: {p['objetivo']}")
        if p["encontros"]:
            trilha = " → ".join(f"{e['data'][8:10]}/{e['data'][5:7]} {e['tema']}"
                                 for e in p["encontros"])
            linhas.append(f"    trilha: {trilha}")
            linhas.append(f"    último há {p['dias_desde_ultimo']} dia(s) · "
                          f"próximo sugerido: {p['proximo_sugerido']} · {p['status']}")
        else:
            linhas.append(f"    sem encontro ainda · sugerir primeiro até "
                          f"{p['proximo_sugerido']}")
    if r["sem_par"]:
        linhas += ["", "Mentorados sem par (recrutar mentores):"]
        linhas += [f"  · {s['nome']} [{s['area']}]: {s['motivo']}" for s in r["sem_par"]]
    if r["encontros_orfaos"]:
        linhas += ["", "Encontros sem par correspondente (conferir nomes):"]
        linhas += [f"  · {e['data']} {e['mentor']} × {e['mentorado']}"
                   for e in r["encontros_orfaos"]]
    return "\n".join(linhas) + "\n"


DEMO_ENTRADA = {
    "programa": "Trilha de Mentoria Girassol (fictício)",
    "referencia": "2026-12-16",
    "mentores": [
        {"nome": "Marina (fictícia)", "areas": ["programacao"], "capacidade": 2,
         "interesses": ["python", "carreira", "open-source"]},
        {"nome": "Otávio (fictício)", "areas": ["programacao", "dados"], "capacidade": 1,
         "interesses": ["dados", "sql"]},
        {"nome": "Paula (fictícia)", "areas": ["design"], "capacidade": 2,
         "interesses": ["portfolio", "ux"]},
        {"nome": "Rafael (fictício)", "areas": ["negocios"], "capacidade": 1,
         "interesses": ["vendas", "financas"]},
    ],
    "mentorados": [
        {"nome": "Sara (fictícia)", "area": "programacao",
         "objetivo": "primeiro emprego como dev júnior",
         "interesses": ["python", "carreira"]},
        {"nome": "Tiago (fictício)", "area": "dados",
         "objetivo": "migrar de planilhas para SQL",
         "interesses": ["dados", "sql"]},
        {"nome": "Uma (fictícia)", "area": "design",
         "objetivo": "montar portfólio de UX", "interesses": ["portfolio", "ux"]},
        {"nome": "Vitor (fictício)", "area": "programacao",
         "objetivo": "contribuir com open-source", "interesses": ["open-source", "python"]},
        {"nome": "Wanda (fictícia)", "area": "negocios",
         "objetivo": "precificar a loja da família", "interesses": ["financas"]},
        {"nome": "Xande (fictício)", "area": "musica",
         "objetivo": "produzir o primeiro EP", "interesses": ["producao"]},
    ],
    "encontros": [
        {"mentor": "Marina (fictícia)", "mentorado": "Sara (fictícia)",
         "data": "2026-11-18", "tema": "currículo e LinkedIn"},
        {"mentor": "Marina (fictícia)", "mentorado": "Sara (fictícia)",
         "data": "2026-12-02", "tema": "simulado de entrevista"},
        {"mentor": "Marina (fictícia)", "mentorado": "Sara (fictícia)",
         "data": "2026-12-09", "tema": "revisão do projeto"},
        {"mentor": "Otávio (fictício)", "mentorado": "Tiago (fictício)",
         "data": "2026-11-10", "tema": "primeiras consultas SQL"},
        {"mentor": "Paula (fictícia)", "mentorado": "Uma (fictícia)",
         "data": "2026-12-05", "tema": "estrutura do portfólio"},
        {"mentor": "Paula (fictícia)", "mentorado": "Uma (fictícia)",
         "data": "2026-12-12", "tema": "estudo de caso"},
    ],
}


def demo() -> dict:
    return analisar(DEMO_ENTRADA)


def grafico_svg(r: dict) -> str:
    """Barras de encontros por par, determinístico byte a byte."""
    barras = []
    for i, p in enumerate(r["pares"]):
        y = 118 + i * 54
        largura = min(420, p["total_encontros"] * 90)
        cor = {"em-dia": "#38bdf8", "atrasado": "#fb923c",
               "sem-encontro": "#818cf8"}[p["status"]]
        rotulo = f"{p['mentor'].split(' ')[0]} ⟷ {p['mentorado'].split(' ')[0]}"
        barras.append(
            f'<text x="40" y="{y + 18}" fill="#e0f2fe" font-size="16">{rotulo}</text>'
            f'<rect x="240" y="{y}" width="420" height="24" rx="12" fill="#ffffff14"/>'
            f'<rect x="240" y="{y}" width="{largura}" height="24" rx="12" fill="{cor}"/>'
            f'<text x="676" y="{y + 18}" fill="#7dd3fc" font-size="16" '
            f'font-weight="bold">{p["total_encontros"]}</text>')
    altura = 150 + len(r["pares"]) * 54
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{altura}" '
        f'viewBox="0 0 760 {altura}">'
        f'<rect width="760" height="{altura}" rx="24" fill="#050b24"/>'
        '<text x="40" y="52" fill="#e0f2fe" font-size="26" font-weight="bold" '
        'font-family="sans-serif">ARA 216 · Mentoria em Rede</text>'
        '<text x="40" y="82" fill="#7dd3fc" font-size="16" font-family="sans-serif">'
        f'encontros por par (demo) · {r["total_pares"]} pares conectados</text>'
        f'<g font-family="sans-serif">{"".join(barras)}</g></svg>\n')
