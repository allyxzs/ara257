# ARA 257 — Esportes em Equipe

![Demonstração do ARA 257](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: campo de futebol desenhado em lima sobre verde escuro">

**Times amadores, treinos e campeonatos — escalação por quem realmente treina, sem sair da sua máquina.**

O ARA 257 organiza o time do bairro, da firma ou da escola: lê um JSON
com elenco, resultados e treinos, monta a **tabela do campeonato**,
calcula a **frequência nos treinos** e sugere a **escalação 4-3-3**
priorizando assiduidade (desempate por gols e nome). É local e privado,
em Python só com biblioteca padrão: nada é enviado para nuvem nenhuma,
e segredos que aparecerem na entrada são mascarados (`••••`) na saída.

## O que ele faz

- **Tabela de verdade** — 3 pontos por vitória, 1 por empate; desempate
  por vitórias, saldo, gols pró e nome, sempre determinístico.
- **Escalação 4-3-3** — por posição (GOL/DEF/MEI/ATA), quem mais treina
  entra; o resto vai para o banco, e posição sem gente vira alerta.
- **Frequência e alertas** — média do elenco, elenco curto (< 11),
  jogador abaixo de 60% de presença.
- **Agenda de treinos** ordenada por data, com local e foco.
- **Página local** com o campo desenhado (verde-campo escuro + lima),
  escalação posicionada, tabela e números grandes.

## Demonstração (valores conferidos)

```console
$ ./bin/ara257 demo
ARA 257 · Esportes em Equipe — Estrela do Bairro
Campeonato: Liga Amadora do Bairro — turno fictício

Tabela:
  1º Estrela do Bairro: 7 pts (2V 1E 0D, saldo +4)
  2º Real da Vila: 5 pts (1V 2E 0D, saldo +2)
  3º Atlético do Parque: 2 pts (0V 2E 1D, saldo -3)
  4º União da Praça: 1 pts (0V 1E 2D, saldo -3)
...
Frequência média do elenco: 83.6% · 14 jogadores · 31 gols do elenco
```

Demo 100% offline, com dados fictícios fixos (referência 2026-12-16).

![Interface: campo desenhado com a escalação e a tabela ao lado](assets/print.png)

![Gráfico da demo](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara257 demo                        # demo fictícia offline
./bin/ara257 analisar exemplo/time.json  # seu time (mesmo formato do exemplo)
./bin/ara257 grafico assets/grafico.svg  # regenera o gráfico (determinístico)
./bin/ara257 serve                       # http://127.0.0.1:2570
./bin/ara257 --version
make check                               # testes + diff do gráfico
```

Formato do JSON: `time`, `campeonato`, `jogadores[]`
(`nome`, `posicao` GOL/DEF/MEI/ATA, `presencas`, `total_treinos`, `gols`),
`resultados[]` (`casa`, `visitante`, `gols_casa`, `gols_visitante`) e
`treinos[]` (`data`, `local`, `foco`). Veja `exemplo/time.json`.

## API local

- `GET /api/health` → `{"ok": true, "agente": "ara257", "porta": 2570}`
- `GET /api/demo` → análise da demo em JSON
- `POST /api/analisar` → corpo JSON no formato acima, devolve tabela,
  escalação, banco, treinos, resumo e alertas

O servidor escuta **somente em 127.0.0.1:2570**. Sem telemetria, sem CDN.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem tabela/desempate, frequência, escalação, alertas, mascaramento
de segredo, determinismo da demo/gráfico e o servidor (health, demo,
POST e página).

## Privacidade

Tudo roda na sua máquina. Comunicação externa nenhuma por padrão;
nomes e dados do exemplo são fictícios. A escalação é uma sugestão por
assiduidade — quem escala de verdade é o treinador. 🙂

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
