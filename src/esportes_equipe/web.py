"""Servidor local do ARA 257: página + API JSON, só em 127.0.0.1."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import AGENTE, PORTA, analisar, demo

PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 257 · Esportes em Equipe</title>
<style>
:root{--bg:#04120a;--lima:#a3e635;--texto:#e7f6e9;--muted:#9fc7a8}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 80% -10%,#14532d 0,transparent 60%),var(--bg);padding:28px}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{margin:0;font-size:34px}h1 span{color:var(--lima)}
.pilulas{display:flex;gap:8px}.pilulas a{color:var(--texto);text-decoration:none;padding:8px 16px;
border:1px solid #2f7d4f;border-radius:999px;background:rgba(20,60,35,.55);backdrop-filter:blur(8px)}
.pilulas a.ativo{background:var(--lima);color:#10240f;font-weight:700}
.grade{display:grid;grid-template-columns:1.25fr 1fr;gap:20px;margin-top:22px}
@media(max-width:860px){.grade{grid-template-columns:1fr}}
.cartao{background:rgba(10,40,22,.62);border:1px solid #245c38;border-radius:24px;padding:22px;
backdrop-filter:blur(10px);box-shadow:0 18px 40px rgba(0,0,0,.35)}
.numeros{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:20px}
.numero b{font-size:44px;color:var(--lima);display:block}.numero small{color:var(--muted)}
.campo{position:relative;height:430px;border-radius:18px;overflow:hidden;
background:repeating-linear-gradient(90deg,#0d3d1e 0 56px,#0a3419 56px 112px);border:2px solid #d9f99d55}
.campo:before{content:"";position:absolute;inset:14px;border:2px solid #ffffff66;border-radius:6px}
.campo:after{content:"";position:absolute;left:50%;top:50%;width:110px;height:110px;
border:2px solid #ffffff66;border-radius:50%;transform:translate(-50%,-50%)}
.jogador{position:absolute;transform:translate(-50%,-50%);text-align:center;z-index:2;width:104px}
.jogador i{display:flex;margin:auto;width:38px;height:38px;border-radius:50%;background:var(--lima);
color:#10240f;font-style:normal;font-weight:800;align-items:center;justify-content:center;
box-shadow:0 0 18px #a3e63588}.jogador small{display:block;margin-top:4px;font-size:11px;
text-shadow:0 1px 4px #000}
table{width:100%;border-collapse:collapse}th,td{padding:9px 6px;text-align:left;
border-bottom:1px solid #245c38}tr.destaque{color:var(--lima);font-weight:700}
textarea{width:100%;min-height:130px;border-radius:14px;border:1px solid #2f7d4f;
background:#06180d;color:var(--texto);padding:12px}
button{background:var(--lima);border:0;border-radius:999px;padding:11px 22px;font-weight:800;cursor:pointer}
pre{white-space:pre-wrap;color:#d9f99d}footer{color:var(--muted);margin-top:20px;font-size:13px}
</style></head><body>
<header><div><h1>ARA 257 · <span>Esportes em Equipe</span></h1>
<p>Times amadores, treinos e campeonatos — local, sem sair da sua máquina.</p></div>
<nav class="pilulas"><a class="ativo" href="#campo">Escalação</a><a href="#tabela">Tabela</a>
<a href="#treinos">Treinos</a><a href="#analisar">Analisar</a></nav></header>
<section class="numeros">
<div class="cartao numero"><b id="n-jogadores">–</b><small>jogadores no elenco</small></div>
<div class="cartao numero"><b id="n-freq">–</b><small>frequência média nos treinos</small></div>
<div class="cartao numero"><b id="n-gols">–</b><small>gols do elenco</small></div></section>
<div class="grade">
<section class="cartao" id="campo"><h2>Escalação no campo (4-3-3)</h2><div class="campo" id="desenho"></div></section>
<section class="cartao" id="tabela"><h2>Tabela do campeonato</h2><div id="tabela-corpo"></div>
<h2 id="treinos">Próximos treinos</h2><ul id="lista-treinos"></ul><div id="alertas"></div></section>
</div>
<section class="cartao" id="analisar" style="margin-top:20px"><h2>Analisar meu time (JSON)</h2>
<p>Cole o JSON do seu time (jogadores, resultados, treinos). Nada sai desta máquina.</p>
<textarea id="entrada" aria-label="JSON do time"></textarea>
<p><button id="botao">Montar escalação e tabela</button></p><pre id="saida"></pre></section>
<footer>ARA 257 · roda só em 127.0.0.1:2570 · dados da demo são fictícios</footer>
<script>
const posicoes={GOL:[[50,90]],DEF:[[16,70],[38,74],[62,74],[84,70]],
MEI:[[26,46],[50,50],[74,46]],ATA:[[20,20],[50,14],[80,20]]};
async function carregar(){
 const r=await (await fetch('/api/demo')).json();
 document.getElementById('n-jogadores').textContent=r.resumo.jogadores;
 document.getElementById('n-freq').textContent=r.resumo.frequencia_media.toFixed(1)+'%';
 document.getElementById('n-gols').textContent=r.resumo.gols_do_elenco;
 const usados={};const desenho=document.getElementById('desenho');
 for(const e of r.escalacao){const i=usados[e.posicao]=(usados[e.posicao]||0)+1;
  const [x,y]=posicoes[e.posicao][i-1]||[50,50];
  const d=document.createElement('div');d.className='jogador';d.style.left=x+'%';d.style.top=y+'%';
  d.innerHTML='<i>'+e.posicao+'</i><small></small>';d.querySelector('small').textContent=e.nome;
  desenho.appendChild(d);}
 let html='<table><tr><th>#</th><th>Time</th><th>Pts</th><th>V</th><th>E</th><th>D</th><th>Saldo</th></tr>';
 for(const l of r.tabela)html+='<tr class="'+(l.time===r.time?'destaque':'')+'"><td>'+l.posicao+
  '</td><td>'+l.time+'</td><td>'+l.pontos+'</td><td>'+l.vitorias+'</td><td>'+l.empates+'</td><td>'+
  l.derrotas+'</td><td>'+(l.saldo>0?'+':'')+l.saldo+'</td></tr>';
 document.getElementById('tabela-corpo').innerHTML=html+'</table>';
 document.getElementById('lista-treinos').innerHTML=
  r.treinos.map(t=>'<li>'+t.data+' — '+t.local+' ('+t.foco+')</li>').join('');
 document.getElementById('alertas').innerHTML=r.alertas.length?
  '<h3>Alertas</h3><ul>'+r.alertas.map(a=>'<li>'+a+'</li>').join('')+'</ul>':'';
}
document.getElementById('botao').onclick=async()=>{
 const resp=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:document.getElementById('entrada').value});
 document.getElementById('saida').textContent=JSON.stringify(await resp.json(),null,2);};
carregar();
</script></body></html>
"""


def criar_servidor(porta=PORTA):
    class Manipulador(BaseHTTPRequestHandler):
        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path == "/":
                self._enviar(200, PAGINA, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._enviar(200, json.dumps({"ok": True, "agente": AGENTE, "porta": PORTA}))
            elif self.path == "/api/demo":
                self._enviar(200, json.dumps(demo(), ensure_ascii=False))
            else:
                self._enviar(404, json.dumps({"erro": "rota não encontrada"}))

        def do_POST(self):
            if self.path != "/api/analisar":
                self._enviar(404, json.dumps({"erro": "rota não encontrada"}))
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                self._enviar(200, json.dumps(analisar(dados), ensure_ascii=False))
            except (ValueError, KeyError, TypeError) as exc:
                self._enviar(400, json.dumps({"erro": str(exc)}, ensure_ascii=False))

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA):
    servidor = criar_servidor(porta)
    print(f"ARA 257 em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
