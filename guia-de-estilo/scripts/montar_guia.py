#!/usr/bin/env python3
"""Monta o PDF do guia de estilo a partir de guia.json. Formato em references/formato.md.
Uso: montar_guia.py guia.json [--saida arquivo.pdf] [--conferir]"""
import argparse, glob, html, json, os, re, shutil, sys

ap = argparse.ArgumentParser()
ap.add_argument("guia"); ap.add_argument("--saida"); ap.add_argument("--conferir", action="store_true"); a = ap.parse_args()
G = json.load(open(a.guia, encoding="utf-8")); BASE = os.path.dirname(os.path.abspath(a.guia))
P = G["pecas"]; PAG = G["paginas"]; ETAPAS = G.get("etapas", {}); SUB = G.get("equivalentes", {})
PASTA = os.path.join(BASE, G.get("pasta_pecas", "pecas")); erros, avisos = [], []

# ---------- conferência ----------
LOOKS = [l for p in PAG if p["tipo"] in ("looks", "combinacoes") for l in p["looks"]]
for i, l in enumerate(LOOKS, 1):
    l["n"] = i
    for k in l["pecas"]:
        if k not in P: erros.append(f'look {i} ({l["nome"]}): peça "{k}" não existe em "pecas"')
for k, v in P.items():
    if str(v.get("situacao")) not in ("tem", "1", "2", "3", "4", "opcional"): erros.append(f'peça "{k}": situacao inválida')
USO = {k: v.get("sugestao") or [l["n"] for l in LOOKS if k in l["pecas"]] for k, v in P.items()}
for k, u in USO.items():
    if len(u) < 2: erros.append(f'peça "{k}" entra em {len(u)} look; precisa de pelo menos 2')
    if any(n < 1 or n > len(LOOKS) for n in u): erros.append(f'peça "{k}": sugestao cita look que não existe')
def feitos(tem): return [l["n"] for l in LOOKS if all(k in tem or SUB.get(k) in tem for k in l["pecas"])]
print(f"{len(LOOKS)} looks, {len(P)} peças")
for l in LOOKS: print(f'  {l["n"]:>2}. {l["nome"]}: {", ".join(l["pecas"])}')
tem, BARRAS = set(), []
for e in ["tem", "1", "2", "3", "4"]:
    novas = {k for k, v in P.items() if str(v["situacao"]) == e}
    if not novas: continue
    tem |= novas; t = "O que você já tem" if e == "tem" else f"+ etapa {e}, {ETAPAS.get(e, {}).get('quando', '')}".rstrip(", ")
    BARRAS.append((t, len(feitos(tem)), len(tem)))
EX = G.get("extras")
if EX is None:
    EX, s = [], set(tem); op = [k for k in P if k not in tem and k not in SUB]
    while op and len(EX) < 6:
        k = max(op, key=lambda k: (len(feitos(s | {k})), len(USO[k]))); s.add(k); EX.append(k); op.remove(k)
if EX: BARRAS.append((("+ o extra abaixo" if len(EX) == 1 else f"+ os {len(EX)} extras abaixo"), len(feitos(tem | set(EX))), len(tem | set(EX))))
print("Rendimento:", "; ".join(f"{t}: {v} looks com {q} peças" for t, v, q in BARRAS))
def img(k):
    for x in ("jpg", "jpeg", "png", "webp"):
        f = os.path.join(PASTA, f"{k}.{x}")
        if os.path.exists(f): return f
sem = [k for k in P if not img(k)]
if sem: avisos.append(f"{len(sem)} peças sem foto (uso a cor): {', '.join(sem)}")
for p in PAG:
    for c in [p.get("imagem")] + [b.get("foto") for b in p.get("blocos", [])]:
        if c and not os.path.exists(os.path.join(BASE, c)): (avisos if a.conferir else erros).append(f"imagem não encontrada: {c}")
for x in avisos: print("AVISO:", x)
for x in erros: print("ERRO:", x)
if erros: sys.exit(1)
if a.conferir: sys.exit(0)

# ---------- páginas ----------
def fmt(t):
    t = html.escape(str(t), quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
def src(c): return "file://" + os.path.join(BASE, c).replace(" ", "%20")
def tile(k):
    f = img(k)
    if f: return f'<img src="file://{f.replace(" ", "%20")}">'
    return f'<div class="am"><i style="background:{html.escape(P[k].get("cor", "#b9b4a8"))}"></i></div>'
S, n = [], 1
def page(b, c=""):
    global n; n += 1
    S.append(f'<section class="p {c}">{b}<div class="f"><span>{fmt(G.get("titulo", "Guia de estilo"))} · {fmt(G["nome"])}</span><span>{n}</span></div></section>')
def cab(p, cls="lead"): return f'<h2>{fmt(p["titulo"])}</h2>' + (f'<p class="{cls}">{fmt(p["lead"])}</p>' if p.get("lead") else "")
MES = "jan fev mar abr mai jun jul ago set out nov dez".split()
def clima(D):
    todos = [t for v in D.values() for m in v for t in m]; lo = min(todos)//5*5 - 5; hi = -(-max(todos)//5)*5; y = lambda t: 186 - (t-lo)*150/(hi-lo)
    s = '<svg viewBox="0 0 640 212" style="width:100%">'; larg = 300 if len(D) > 1 else 620
    for j, (nome, v) in enumerate(list(D.items())[:2]):
        x0 = j*335; s += f'<text x="{x0}" y="14" class="pt">{fmt(nome)}</text>'
        t = lo
        while t <= hi: s += f'<line x1="{x0}" x2="{x0+larg}" y1="{y(t)}" y2="{y(t)}" stroke="#ddd8cd" stroke-width=".7"/>'; t += 5
        for i, (mn, mx) in enumerate(v):
            x = x0 + larg*(i+.5)/12
            s += f'<rect x="{x-5}" y="{y(mx)}" width="10" height="{max(y(mn)-y(mx), 2)}" rx="4" fill="#2f4a75"/><text x="{x}" y="{y(mx)-4}" class="v">{mx}</text><text x="{x}" y="{y(mn)+12}" class="v">{mn}</text><text x="{x}" y="209" class="m">{MES[i]}</text>'
    return s + "</svg>"
def bloco(b):
    s = f'<h3>{fmt(b["h3"])}</h3>' if b.get("h3") else ""
    ps = b.get("p", []); ps = "".join(f"<p>{fmt(x)}</p>" for x in ([ps] if isinstance(ps, str) else ps))
    if b.get("foto"): s += f'<div class="ft"><img src="{src(b["foto"])}"><div>{ps}</div></div>'
    else: s += ps
    if b.get("lista"): s += "<ul>" + "".join(f"<li>{fmt(x)}</li>" for x in b["lista"]) + "</ul>"
    if b.get("tabela"):
        t = b["tabela"]; s += "<table><tr>" + "".join(f"<th>{fmt(x)}</th>" for x in t["colunas"]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{fmt(x)}</td>" for x in l) + "</tr>" for l in t["linhas"]) + "</table>"
    if b.get("cores"): s += '<div class="sws">' + "".join(f'<div class="sw"><i style="background:{html.escape(c[0])}"></i><b>{fmt(c[1])}</b><span>{fmt(c[2]) if len(c) > 2 else ""}</span></div>' for c in b["cores"]) + "</div>"
    if b.get("clima"): s += '<p class="pq">Mínima e máxima médias por mês, em °C</p>' + clima(b["clima"])
    if b.get("pequeno"): s += "".join(f'<p class="pq">{fmt(x)}</p>' for x in ([b["pequeno"]] if isinstance(b["pequeno"], str) else b["pequeno"]))
    return f'<div class="bl">{s}</div>'
def p_looks(p, chave):
    I = p[chave]; topo = f'<img class="tri" src="{src(p["imagem"])}">' if p.get("imagem") else ""
    def col(l):
        t = (f'{l["n"]}. ' if "n" in l else "") + fmt(l["nome"])
        mini = "" if topo or "pecas" not in l else '<div class="mini">' + "".join(tile(k) for k in l["pecas"]) + "</div>"
        return f'<div>{mini}<h3>{t}</h3><p class="t">{fmt(l.get("quando", ""))}</p><p>{fmt(l["texto"])}</p>' + (f'<p class="s">{fmt(l["dica"])}</p>' if l.get("dica") else "") + "</div>"
    pe = f'<div class="foot">{fmt(p["rodape"])}</div>' if p.get("rodape") else ""
    page(f'{topo}<div class="in {"" if topo else "alto"}">{cab(p)}<div class="c3">{"".join(col(l) for l in I)}</div>{pe}</div>', "lk")
def nl(k): return f'{len(USO[k])} looks'
def grade(ks, linha, cols=4): return f'<div class="gr" style="grid-template-columns:repeat({cols},1fr)">' + "".join(f'<div>{tile(k)}<b>{fmt(P[k]["nome"])}</b><span>{linha(k)}</span></div>' for k in ks) + "</div>"
def fluxo(titulo, lead, itens):
    """itens: (altura em mm, html, título de continuação). Quebra em páginas pela altura estimada."""
    ini = f"<h2>{titulo}</h2>" + (f'<p class="ed">{fmt(lead)}</p>' if lead else ""); alt = 32 if lead else 18; buf = ini
    for h, s, cont in itens:
        if alt + h > 258 and buf not in (ini, ""):
            page(buf, "gp"); buf, alt = (f'<h3 class="cat">{cont} (continuação)</h3>', 12) if cont else ("", 0)
        buf += s; alt += h
    if buf: page(buf, "gp")
def p_compras(p):
    it = []
    for e in "1234":
        ks = [k for k, v in P.items() if str(v["situacao"]) == e]
        if not ks: continue
        E = ETAPAS.get(e, {}); c = f'<div class="et"><h3>{e}. {fmt(E.get("titulo", "Etapa "+e))}</h3><span>{fmt(E.get("quando", ""))}</span></div><p class="ed">{fmt(E.get("texto", ""))}</p>'
        nc = 5 if len(ks) in (5, 9, 10) else 4; ls = [ks[i:i+nc] for i in range(0, len(ks), nc)]
        for i, l in enumerate(ls): it.append((67 + (20 if i == 0 else 0), (c if i == 0 else "") + grade(l, lambda k: (fmt(P[k]["nota"])+"<br>" if P[k].get("nota") else "") + nl(k), nc), f"{e}. {fmt(E.get('titulo', 'Etapa '+e))}" if i else None))
    fluxo("O que comprar, etapa por etapa", p.get("lead"), it)
def p_rende(p):
    mx = max(v for _, v, _ in BARRAS) or 1
    bars = "".join(f'<div class="br"><div>{fmt(t)}</div><div><i style="width:{max(v*58/mx, .6):.1f}mm"></i>{v} {"look" if v == 1 else "looks"} com {q} peças</div></div>' for t, v, q in BARRAS)
    s = f'<h2>Quanto cada compra rende</h2><p class="ed" style="margin-bottom:5mm">Dos {len(LOOKS)} looks do guia, quantos dá para montar inteiros em cada momento. É uma conta mínima: trocando uma peça por outra parecida, saem mais.</p>{bars}'
    if EX: s += '<h3 style="margin-top:8mm">Extras que mais rendem</h3><p class="ed">Se for comprar além das etapas, comece por aqui, nesta ordem.</p>' + grade(EX, lambda k: "looks " + ", ".join(map(str, USO[k])), 6)
    if G.get("nao_comprar"): s += "<h3>O que não comprar agora</h3><ul>" + "".join(f"<li>{fmt(x)}</li>" for x in G["nao_comprar"]) + "</ul>"
    page(s, "gp")
def p_catalogo(p):
    gr = {}
    for k, v in P.items(): gr.setdefault(v["grupo"], []).append(k)
    rot = {"tem": "Já tem", "opcional": "Opcional"}; it = []
    for g, ks in gr.items():
        for i in range(0, len(ks), 6):
            cel = "".join(f'<div>{tile(k)}<b>{fmt(P[k]["nome"])}</b><em class="{"j" if P[k]["situacao"] == "tem" else ""}">{rot.get(str(P[k]["situacao"]), "Etapa "+str(P[k]["situacao"]))}</em><span>{", ".join(map(str, USO[k]))}</span></div>' for k in ks[i:i+6])
            it.append((54 + (12 if i == 0 else 0), (f'<h3 class="cat">{fmt(g)}</h3>' if i == 0 else "") + f'<div class="cg">{cel}</div>', fmt(g) if i else None))
    fluxo(f"As {len(P)} peças", "Situação de cada peça e os números dos looks em que ela entra.", it)
def p_comb(p):
    r = "".join(f'<div class="rx"><div><h3>{l["n"]}. {fmt(l["nome"])}</h3><p>{fmt(l.get("texto", ""))}</p></div><div>' + "".join(f'<div>{tile(k)}<small>{fmt(P[k]["nome"])}</small></div>' for k in l["pecas"]) + "</div></div>" for l in p["looks"])
    page(cab(p, "ed") + '<div style="height:4mm"></div>' + r, "gp")
for p in PAG:
    t = p["tipo"]
    if t == "texto": page(cab(p) + "".join(bloco(b) for b in p["blocos"]))
    elif t == "looks": p_looks(p, "looks")
    elif t == "produtos": p_looks(p, "itens")
    elif t == "combinacoes": p_comb(p)
    elif t == "compras": p_compras(p)
    elif t == "rendimento": p_rende(p)
    elif t == "catalogo": p_catalogo(p)
    else: sys.exit(f"ERRO: tipo de página desconhecido: {t}")

CSS = """
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
:root{--s:"Gillius ADF","Gill Sans","Lato","Open Sans","DejaVu Sans",sans-serif;--a:#1d2f4f}
body{font:12.6pt/1.45 Gelasio,Georgia,"Liberation Serif",serif;color:#23272e;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.p{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page;background:#fff;padding:20mm 18mm 0}.p:last-child{break-after:auto}
.lk{padding:0}.in{padding:7mm 14mm 0}.alto{padding-top:20mm}.gp{padding:14mm 17mm 0}
.f{position:absolute;left:17mm;right:17mm;bottom:8mm;display:flex;justify-content:space-between;font:9pt var(--s);color:#6b6a64}
h2,h3,th,.t{font-family:var(--s)}h2{font-size:29pt;line-height:1.1;font-weight:400;color:var(--a);margin-bottom:2.5mm}h3{font-size:15.5pt;line-height:1.15;font-weight:700;color:var(--a);margin-bottom:1.5mm}
a{color:var(--a)}.lead{font-size:13.6pt;margin-bottom:6mm;max-width:172mm}.bl{margin-bottom:6mm}p+p{margin-top:2mm}ul{padding-left:5mm}li{margin-bottom:1.5mm}
.c3{display:grid;grid-template-columns:repeat(3,1fr);gap:7mm}.c3 p{font-size:12.4pt;line-height:1.38;margin-top:0}.c3 .t{font-size:12pt;color:#56653a;margin-bottom:1.6mm}.c3 .s{margin-top:1.6mm;color:#5a4636}
.foot{margin-top:7mm;padding-top:4.5mm;border-top:.4mm solid var(--a);font-size:12.4pt}.tri{display:block;width:210mm;max-height:140mm;object-fit:cover}
.mini{display:grid;grid-template-columns:1fr 1fr;gap:1.5mm;margin-bottom:3mm}
table{border-collapse:collapse;width:100%}th{text-align:left;font-size:12pt;color:var(--a);padding:1.5mm 3mm 1.5mm 0;border-bottom:.4mm solid var(--a)}td{vertical-align:top;padding:2.1mm 4mm 2.1mm 0;border-bottom:.2mm solid #ddd8cd;font-size:12.3pt;line-height:1.36}td:first-child{font:700 12.5pt/1.3 var(--s);color:var(--a)}
.sws{display:grid;grid-template-columns:repeat(5,1fr);gap:4mm}.sw i{display:block;height:20mm;margin-bottom:1.2mm;border:.2mm solid #d5d0c5}.sw b{display:block;font:700 12pt/1.15 var(--s)}.sw span{display:block;font:11pt/1.2 var(--s);color:#55534d}
.ft{display:grid;grid-template-columns:52mm 1fr;gap:9mm}.ft img{width:52mm;height:70mm;object-fit:cover}.pq{font-size:10.6pt;line-height:1.4;color:#55534d}
.pt{font:700 14px var(--s);fill:var(--a)}.v,.m{font:11px var(--s);text-anchor:middle;fill:#23272e}
img{display:block}.gr img,.cg img,.rx img,.mini img{width:100%;aspect-ratio:.9;object-fit:cover}.am{background:#ECE6DC;aspect-ratio:.9;display:flex;align-items:center;justify-content:center}.am i{width:54%;height:60%;border-radius:1mm;border:.2mm solid rgba(0,0,0,.12)}
.gr{display:grid;gap:4.5mm 5mm;margin:3mm 0 5mm}.gr b,.cg b{display:block;font:700 11.6pt/1.15 var(--s);color:var(--a);margin-top:1.6mm}.gr span{display:block;font:10.6pt/1.2 var(--s);color:#55534d;margin-top:.5mm}
.et{display:flex;justify-content:space-between;align-items:baseline;border-bottom:.4mm solid var(--a);margin-top:4mm}.et span{font:12pt var(--s);color:#56653a}.ed{font-size:11.8pt;line-height:1.36;margin-top:1.6mm}
.cat{margin:3.5mm 0 1.5mm;border-bottom:.4mm solid var(--a);padding-bottom:.8mm}.cg{display:grid;grid-template-columns:repeat(6,1fr);gap:3.4mm;margin-bottom:2.6mm}.cg b{font-size:11.2pt}.cg em{display:block;font:normal 10.6pt/1.2 var(--s);color:#56653a}.cg em.j{color:#8a4b22}.cg span{display:block;font:10.6pt/1.2 var(--s);color:#55534d}
.rx{display:grid;grid-template-columns:47mm 1fr;gap:5mm;padding:2.4mm 0;border-top:.2mm solid #cfc9bb}.rx p{font-size:11.6pt;line-height:1.32}.rx h3{font-size:13pt}.rx>div:last-child{display:grid;grid-template-columns:repeat(5,1fr);gap:2mm}.rx small{display:block;font:10pt/1.1 var(--s);color:#55534d;margin-top:.6mm}
.br{display:grid;grid-template-columns:62mm 1fr;gap:4mm;align-items:center;margin-bottom:2.2mm;font:12pt/1.2 var(--s)}.br i{display:inline-block;height:6mm;background:#2f4a75;border-radius:0 1mm 1mm 0;vertical-align:middle;margin-right:2mm}
.cv{padding:0;background:#f1ece2}.cv img{width:210mm;height:222mm;object-fit:cover;object-position:50% 0}.cv h1{font:400 44pt/1 var(--s);color:var(--a);margin:11mm 18mm 3mm}.cv p{margin:0 18mm;font-size:13.5pt;max-width:165mm}.cv.sf h1{margin-top:105mm}
"""
cp = G.get("capa"); cp = cp if cp and os.path.exists(os.path.join(BASE, cp)) else None
capa = f'<section class="p cv {"" if cp else "sf"}">' + (f'<img src="{src(cp)}">' if cp else "") + f'<h1>{fmt(G.get("titulo", "Guia de estilo"))}</h1><p>{fmt(G["nome"])}. {fmt(G.get("subtitulo", ""))}</p></section>'
doc = f'<!doctype html><html lang="{G.get("idioma", "pt-BR")}"><meta charset="utf-8"><title>{fmt(G.get("titulo", "Guia de estilo"))} - {fmt(G["nome"])}</title><style>{CSS}</style><body>{capa}{"".join(S)}</body></html>'
hf = os.path.join(BASE, "guia.html"); open(hf, "w", encoding="utf-8").write(doc)
out = a.saida or os.path.join(BASE, f'Guia de estilo - {G["nome"]}.pdf')

def navegador():
    for c in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(c): return shutil.which(c)
    g = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")); return g[0] if g else None
passou = []
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=navegador(), args=["--no-sandbox"]); g = b.new_page(); g.goto("file://" + hf.replace(" ", "%20")); g.wait_for_timeout(800)
        for i, v in enumerate(g.evaluate("""()=>[...document.querySelectorAll('.p')].map(s=>{let f=s.querySelector('.f');if(!f)return 99;let m=0;s.querySelectorAll('*').forEach(e=>{if(!f.contains(e))m=Math.max(m,e.getBoundingClientRect().bottom)});return (f.getBoundingClientRect().top-m)/3.7795})"""), 1):
            if v < 0: passou.append(f"página {i}: passa {-v:.0f} mm do limite; corte texto ou divida a página")
        g.pdf(path=out, prefer_css_page_size=True, print_background=True); b.close()
except ImportError:
    from weasyprint import HTML
    HTML(hf).write_pdf(out); print("AVISO: sem playwright, não medi se o texto passa da página. Olhe todas.")
print(f"PDF: {out} ({len(S)+1} páginas)")
for x in passou: print("ERRO:", x)
sys.exit(1 if passou else 0)
