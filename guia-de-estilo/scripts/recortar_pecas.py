#!/usr/bin/env python3
"""Recorta uma folha de peças em grade e salva cada peça em um quadro uniforme.
Uso: recortar_pecas.py folha.png --grade 4x3 --nomes a,b,c,... --saida pecas/
Use "-" no lugar de um nome para pular a célula."""
import argparse, os, sys
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("folha"); ap.add_argument("--grade", required=True, help="colunas x linhas, ex.: 4x3")
ap.add_argument("--nomes", required=True); ap.add_argument("--saida", default="pecas")
ap.add_argument("--fundo", default="#ECE6DC"); a = ap.parse_args()

im = cv2.imread(a.folha)
if im is None: sys.exit(f"Não consegui abrir {a.folha}")
C, R = map(int, a.grade.lower().split("x")); nomes = [n.strip() for n in a.nomes.split(",")]
if len(nomes) != C * R: sys.exit(f"A grade tem {C*R} células, mas vieram {len(nomes)} nomes")
H, W = im.shape[:2]; f = im.astype(np.float32); h = a.fundo.lstrip("#")
T = np.array([int(h[i:i+2], 16) for i in (4, 2, 0)], np.float32); A = .9
os.makedirs(a.saida, exist_ok=True)

# Fundo local: mediana das margens de cada célula, porque o tom varia pela folha.
dif = np.zeros((H, W), np.float32); fundos = {}
for r in range(R):
    for c in range(C):
        y0, y1, x0, x1 = r*H//R, (r+1)*H//R, c*W//C, (c+1)*W//C
        p = f[y0:y1, x0:x1]; m = 6
        b = np.concatenate([p[:, 2:m].reshape(-1, 3), p[:, -m:-2].reshape(-1, 3)])
        med = np.median(b, 0); fundos[r, c] = med
        dif[y0:y1, x0:x1] = np.abs(p - med).max(2)
dif = cv2.GaussianBlur(dif, (3, 3), 0)

def caixas(limiar):
    m = cv2.morphologyEx((dif > limiar).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
    n, _, st, ce = cv2.connectedComponentsWithStats(m); out = {}
    for i in range(1, n):
        x, y, w, hh, ar = st[i]
        if ar < W*H*.00025 or w > W*.95 or hh > H*.95: continue
        # pelo centro da peça: funciona mesmo quando as linhas têm alturas diferentes
        k = (min(int((y+hh/2)*R/H), R-1), min(int((x+w/2)*C/W), C-1)); q = out.get(k)
        out[k] = (x, y, x+w, y+hh, ar) if q is None else (min(q[0], x), min(q[1], y), max(q[2], x+w), max(q[3], y+hh), q[4]+ar)
    return out
normal, sensivel = caixas(26), caixas(9)

for i, nome in enumerate(nomes):
    if nome == "-": continue
    k = divmod(i, C); cel = (W/C)*(H/R); q = normal.get(k)
    # peça clara sobre fundo claro: a primeira medida pega só pedaços
    if q is None or q[4] < .55*(q[2]-q[0])*(q[3]-q[1]) or (q[2]-q[0])*(q[3]-q[1]) < .12*cel: q = sensivel.get(k, q)
    if q is None: print(f"AVISO: não achei a peça {nome} na célula {i+1}"); continue
    g = 7; x0, y0, x1, y1 = max(q[0]-g, 0), max(q[1]-g, 0), min(q[2]+g, W), min(q[3]+g, H)
    o = np.clip(f[y0:y1, x0:x1] * (T / fundos[k]), 0, 255); hh, w = o.shape[:2]
    e = min(6, hh//4, w//4); rp = np.linspace(0, 1, e); m = np.ones((hh, w), np.float32)
    m[:e] *= rp[:, None]; m[-e:] *= rp[::-1][:, None]; m[:, :e] *= rp; m[:, -e:] *= rp[::-1]; m = m[..., None]
    folga = 1.2 if hh < w*1.05 and max(w/(W/C), hh/(H/R)) < .8 else 1.07
    z = max(w/A, hh)*folga; QH, QW = int(z), int(z*A); s = np.ones((QH, QW, 3), np.float32)*T
    y, x = (QH-hh)//2, (QW-w)//2; s[y:y+hh, x:x+w] = o*m + T*(1-m)
    cv2.imwrite(os.path.join(a.saida, nome+".jpg"), cv2.resize(s, (450, 500), interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("ok", nome)
