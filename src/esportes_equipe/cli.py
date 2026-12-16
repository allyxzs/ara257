"""CLI do ARA 257."""
import json, sys
from pathlib import Path
from .core import PORTA, VERSAO, analisar, demo, formatar, grafico_svg
from .web import servir

AJUDA="""ARA 257 · Esportes em Equipe
Uso:
  ara257 demo                          demo fictícia offline
  ara257 analisar exemplo/time.json    tabela + escalação do seu JSON
  ara257 grafico [caminho.svg]         gráfico da demo (determinístico)
  ara257 serve [--port N]              página em http://127.0.0.1:2570
  ara257 --version
"""
def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h","--help","ajuda"): print(AJUDA); return 0
    cmd=args[0]
    if cmd=="--version": print(f"ara257 {VERSAO}"); return 0
    if cmd=="demo": print(formatar(demo()),end=""); return 0
    if cmd=="analisar":
        if len(args)<2: print("uso: ara257 analisar <arquivo.json>",file=sys.stderr); return 2
        try:
            dados=json.loads(Path(args[1]).read_text(encoding="utf-8"))
            print(formatar(analisar(dados)),end=""); return 0
        except (OSError,ValueError,KeyError) as e:
            print(f"erro: {e}",file=sys.stderr); return 1
    if cmd=="grafico":
        destino=args[1] if len(args)>1 else "assets/grafico.svg"
        Path(destino).write_text(grafico_svg(),encoding="utf-8")
        print(f"gráfico escrito em {destino}"); return 0
    if cmd=="serve":
        porta=PORTA
        if "--port" in args: porta=int(args[args.index("--port")+1])
        servir(porta); return 0
    print(f"comando desconhecido: {cmd}\n{AJUDA}",file=sys.stderr); return 2
