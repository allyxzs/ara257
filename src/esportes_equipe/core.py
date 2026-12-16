"""Núcleo do ARA 257 — Esportes em Equipe.

Times amadores, treinos e campeonatos, tudo local e determinístico:
tabela de classificação, frequência nos treinos e escalação sugerida
por posição e assiduidade. Nenhuma rede, nenhuma dependência externa.
"""
import html
import re

VERSAO = "1.0.0"
AGENTE = "ara257"
PORTA = 2570
FORMACAO = {"GOL": 1, "DEF": 4, "MEI": 3, "ATA": 3}  # 4-3-3
POSICOES = tuple(FORMACAO)

_SEGREDO = re.compile(
    r"(?i)\b(token|senha|password|secret|api[_-]?key)\s*[:=]\s*\S+"
    r"|\bBearer\s+\S+"
    r"|\b[A-Fa-f0-9]{24,}\b"
)


def mascarar(texto):
    """Mascara segredos que apareçam na entrada; nunca ecoa por inteiro."""
    if not isinstance(texto, str):
        return texto
    return _SEGREDO.sub(lambda m: (m.group(0).split("=")[0].split(":")[0] + "=••••")
                         if ("=" in m.group(0) or ":" in m.group(0)) else "••••", texto)


def _inteiro(valor, campo):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise ValueError(f"campo '{campo}' deve ser inteiro >= 0")
    return valor


def classificar(resultados):
    """Tabela do campeonato: 3 pts vitória, 1 empate; desempate por
    vitórias, saldo, gols pró e nome (determinístico)."""
    tabela = {}
    for r in resultados:
        casa, visitante = str(r["casa"]), str(r["visitante"])
        gc = _inteiro(r["gols_casa"], "gols_casa")
        gv = _inteiro(r["gols_visitante"], "gols_visitante")
        for nome in (casa, visitante):
            tabela.setdefault(nome, dict(time=nome, jogos=0, vitorias=0, empates=0,
                                         derrotas=0, gols_pro=0, gols_contra=0, pontos=0))
        a, b = tabela[casa], tabela[visitante]
        a["jogos"] += 1; b["jogos"] += 1
        a["gols_pro"] += gc; a["gols_contra"] += gv
        b["gols_pro"] += gv; b["gols_contra"] += gc
        if gc > gv:
            a["vitorias"] += 1; a["pontos"] += 3; b["derrotas"] += 1
        elif gv > gc:
            b["vitorias"] += 1; b["pontos"] += 3; a["derrotas"] += 1
        else:
            a["empates"] += 1; b["empates"] += 1
            a["pontos"] += 1; b["pontos"] += 1
    linhas = list(tabela.values())
    for linha in linhas:
        linha["saldo"] = linha["gols_pro"] - linha["gols_contra"]
    linhas.sort(key=lambda l: (-l["pontos"], -l["vitorias"], -l["saldo"],
                               -l["gols_pro"], l["time"]))
    for i, linha in enumerate(linhas, 1):
        linha["posicao"] = i
    return linhas


def frequencia(jogador):
    total = _inteiro(jogador.get("total_treinos", 0), "total_treinos")
    presencas = _inteiro(jogador.get("presencas", 0), "presencas")
    if presencas > total:
        raise ValueError("presencas não pode passar de total_treinos")
    return round(100.0 * presencas / total, 1) if total else 0.0


def escalar(jogadores):
    """Escalação 4-3-3: por posição, quem mais treina (desempate: gols, nome)."""
    escalacao, banco, faltas = [], [], []
    for posicao, vagas in FORMACAO.items():
        candidatos = [j for j in jogadores if j.get("posicao") == posicao]
        candidatos.sort(key=lambda j: (-frequencia(j), -_inteiro(j.get("gols", 0), "gols"),
                                       str(j.get("nome", ""))))
        titulares, resto = candidatos[:vagas], candidatos[vagas:]
        if len(titulares) < vagas:
            faltas.append({"posicao": posicao, "faltam": vagas - len(titulares)})
        escalacao += [{"nome": mascarar(str(j["nome"])), "posicao": posicao,
                       "frequencia": frequencia(j), "gols": _inteiro(j.get("gols", 0), "gols")}
                      for j in titulares]
        banco += [{"nome": mascarar(str(j["nome"])), "posicao": posicao,
                   "frequencia": frequencia(j)} for j in resto]
    return escalacao, banco, faltas


def analisar(dados):
    if not isinstance(dados, dict):
        raise ValueError("entrada deve ser um objeto JSON")
    jogadores = dados.get("jogadores", [])
    resultados = dados.get("resultados", [])
    treinos = sorted(dados.get("treinos", []), key=lambda t: str(t.get("data", "")))
    for j in jogadores:
        if j.get("posicao") not in POSICOES:
            raise ValueError(f"posição inválida: {j.get('posicao')!r} (use {POSICOES})")
    tabela = classificar(resultados)
    escalacao, banco, faltas = escalar(jogadores)
    frequencias = [frequencia(j) for j in jogadores]
    media = round(sum(frequencias) / len(frequencias), 1) if frequencias else 0.0
    alertas = []
    if len(jogadores) < 11:
        alertas.append(f"elenco curto: {len(jogadores)} jogador(es), mínimo 11 para entrar em campo")
    for falta in faltas:
        alertas.append(f"faltam {falta['faltam']} jogador(es) na posição {falta['posicao']} para fechar o 4-3-3")
    for j in jogadores:
        if frequencia(j) < 60:
            alertas.append(f"{mascarar(str(j['nome']))} com frequência baixa nos treinos ({frequencia(j):.1f}%)")
    return {
        "time": mascarar(str(dados.get("time", "Time sem nome"))),
        "campeonato": mascarar(str(dados.get("campeonato", "Campeonato amador"))),
        "tabela": tabela,
        "escalacao": escalacao,
        "banco": banco,
        "treinos": [{"data": str(t.get("data", "")), "local": mascarar(str(t.get("local", ""))),
                     "foco": mascarar(str(t.get("foco", "")))} for t in treinos],
        "resumo": {"jogadores": len(jogadores), "titulares": len(escalacao),
                   "frequencia_media": media,
                   "gols_do_elenco": sum(_inteiro(j.get("gols", 0), "gols") for j in jogadores)},
        "alertas": alertas,
    }


def demo_dados():
    """Dados fictícios fixos (referência 2026-12-16). Nenhum dado real."""
    def j(nome, pos, pres, gols):
        return {"nome": nome, "posicao": pos, "presencas": pres, "total_treinos": 10, "gols": gols}
    return {
        "time": "Estrela do Bairro",
        "campeonato": "Liga Amadora do Bairro — turno fictício",
        "jogadores": [
            j("Rafa (fictício)", "GOL", 10, 0), j("Léo (fictício)", "GOL", 7, 0),
            j("Caio (fictício)", "DEF", 9, 1), j("Beto (fictício)", "DEF", 10, 0),
            j("Igor (fictício)", "DEF", 8, 2), j("Nando (fictício)", "DEF", 9, 0),
            j("Téo (fictício)", "DEF", 5, 0),
            j("Milo (fictício)", "MEI", 10, 3), j("Duda (fictícia)", "MEI", 9, 4),
            j("Rui (fictício)", "MEI", 8, 1), j("Vini (fictício)", "MEI", 6, 2),
            j("Zeca (fictício)", "ATA", 9, 7), j("Lia (fictícia)", "ATA", 10, 6),
            j("Otto (fictício)", "ATA", 7, 5),
        ],
        "resultados": [
            {"casa": "Estrela do Bairro", "visitante": "União da Praça", "gols_casa": 2, "gols_visitante": 1},
            {"casa": "Real da Vila", "visitante": "Estrela do Bairro", "gols_casa": 1, "gols_visitante": 1},
            {"casa": "Estrela do Bairro", "visitante": "Atlético do Parque", "gols_casa": 3, "gols_visitante": 0},
            {"casa": "União da Praça", "visitante": "Real da Vila", "gols_casa": 0, "gols_visitante": 2},
            {"casa": "Atlético do Parque", "visitante": "União da Praça", "gols_casa": 1, "gols_visitante": 1},
            {"casa": "Real da Vila", "visitante": "Atlético do Parque", "gols_casa": 2, "gols_visitante": 2},
        ],
        "treinos": [
            {"data": "2026-12-17", "local": "Campo da praça (fictício)", "foco": "saída de bola"},
            {"data": "2026-12-19", "local": "Campo da praça (fictício)", "foco": "bola parada"},
            {"data": "2026-12-21", "local": "Quadra coberta (fictícia)", "foco": "finalização"},
        ],
    }


def demo():
    return analisar(demo_dados())


def grafico_svg(resultado=None):
    """Barras de pontos da tabela; determinístico byte a byte."""
    r = resultado or demo()
    tabela = r["tabela"]
    largura, altura = 720, 90 + 44 * max(len(tabela), 1)
    maximo = max([l["pontos"] for l in tabela] + [1])
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
              f'viewBox="0 0 {largura} {altura}" role="img">',
              f'<rect width="{largura}" height="{altura}" fill="#06180d"/>',
              '<text x="28" y="40" fill="#d9f99d" font-family="sans-serif" font-size="22" '
              'font-weight="bold">ARA 257 · Pontos no campeonato (demo)</text>']
    for i, linha in enumerate(tabela):
        y = 66 + i * 44
        w = int(380 * linha["pontos"] / maximo)
        cor = "#a3e635" if linha["time"] == r["time"] else "#2f7d4f"
        partes.append(f'<text x="28" y="{y + 18}" fill="#e7f6e9" font-family="sans-serif" '
                      f'font-size="15">{linha["posicao"]}º {html.escape(linha["time"])}</text>')
        partes.append(f'<rect x="300" y="{y}" width="{w}" height="24" rx="12" fill="{cor}"/>')
        partes.append(f'<text x="{308 + w}" y="{y + 18}" fill="#d9f99d" '
                      f'font-family="sans-serif" font-size="15">{linha["pontos"]} pts</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def formatar(r):
    linhas = [f"ARA 257 · Esportes em Equipe — {r['time']}",
              f"Campeonato: {r['campeonato']}", "", "Tabela:"]
    for l in r["tabela"]:
        linhas.append(f"  {l['posicao']}º {l['time']}: {l['pontos']} pts "
                      f"({l['vitorias']}V {l['empates']}E {l['derrotas']}D, saldo {l['saldo']:+d})")
    linhas += ["", "Escalação sugerida (4-3-3, por assiduidade):"]
    for e in r["escalacao"]:
        linhas.append(f"  {e['posicao']}  {e['nome']} — frequência {e['frequencia']:.1f}%, {e['gols']} gol(s)")
    linhas += ["", f"Frequência média do elenco: {r['resumo']['frequencia_media']:.1f}% · "
                   f"{r['resumo']['jogadores']} jogadores · {r['resumo']['gols_do_elenco']} gols do elenco",
               "", "Próximos treinos:"]
    linhas += [f"  {t['data']} — {t['local']} ({t['foco']})" for t in r["treinos"]] or ["  (nenhum)"]
    if r["alertas"]:
        linhas += ["", "Alertas:"] + [f"  ! {a}" for a in r["alertas"]]
    return "\n".join(linhas) + "\n"
