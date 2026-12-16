import json, sys, threading, unittest, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from esportes_equipe.core import analisar, classificar, demo, demo_dados, frequencia, grafico_svg, mascarar
from esportes_equipe.web import criar_servidor

class TestNucleo(unittest.TestCase):
    def test_tabela_pontos_e_desempate(self):
        t=classificar(demo_dados()["resultados"])
        self.assertEqual(t[0]["time"],"Estrela do Bairro"); self.assertEqual(t[0]["pontos"],7)
        self.assertEqual([l["posicao"] for l in t],[1,2,3,4])
    def test_frequencia(self):
        self.assertEqual(frequencia({"presencas":9,"total_treinos":10}),90.0)
        with self.assertRaises(ValueError): frequencia({"presencas":11,"total_treinos":10})
    def test_escalacao_433_por_assiduidade(self):
        r=demo(); self.assertEqual(len(r["escalacao"]),11)
        nomes=[e["nome"] for e in r["escalacao"]]
        self.assertNotIn("Téo (fictício)",nomes)  # DEF com menor frequência fica no banco
        self.assertEqual(sum(1 for e in r["escalacao"] if e["posicao"]=="ATA"),3)
    def test_alerta_elenco_curto_e_falta_posicao(self):
        r=analisar({"time":"X","jogadores":[{"nome":"A","posicao":"ATA","presencas":1,"total_treinos":10,"gols":0}]})
        self.assertTrue(any("elenco curto" in a for a in r["alertas"]))
        self.assertTrue(any("GOL" in a for a in r["alertas"]))
        self.assertTrue(any("frequência baixa" in a for a in r["alertas"]))
    def test_posicao_invalida(self):
        with self.assertRaises(ValueError):
            analisar({"jogadores":[{"nome":"A","posicao":"XYZ","presencas":1,"total_treinos":1}]})
    def test_mascaramento(self):
        self.assertNotIn("abc123segredo",mascarar("token=abc123segredo"))
        self.assertIn("••••",mascarar("Bearer abcdefghij"))
    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(demo(),demo()); self.assertEqual(grafico_svg(),grafico_svg())
        self.assertIn("Estrela do Bairro",grafico_svg())
    def test_resumo(self):
        r=demo(); self.assertEqual(r["resumo"]["jogadores"],14)
        self.assertEqual(r["resumo"]["gols_do_elenco"],31)

class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv=criar_servidor(0); cls.porta=cls.srv.server_address[1]
        cls.t=threading.Thread(target=cls.srv.serve_forever,daemon=True); cls.t.start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def _get(self,p):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{p}") as r: return r.status,r.read().decode()
    def test_health(self):
        s,b=self._get("/api/health"); d=json.loads(b)
        self.assertEqual((s,d["ok"],d["agente"],d["porta"]),(200,True,"ara257",2570))
    def test_demo_e_pagina(self):
        s,b=self._get("/api/demo"); self.assertEqual(json.loads(b)["resumo"]["titulares"],11)
        s,b=self._get("/"); self.assertIn("Esportes em Equipe",b); self.assertIn("campo",b)
    def test_post_analisar(self):
        req=urllib.request.Request(f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps(demo_dados()).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as r: d=json.loads(r.read())
        self.assertEqual(d["tabela"][0]["pontos"],7)
if __name__=="__main__": unittest.main()
