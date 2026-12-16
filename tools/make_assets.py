#!/usr/bin/env python3
"""Gera print.png/demo.gif (PIL) refletindo a UI: azul-noite, pares
conectados por linhas curvas e trilha de encontros. Demo real."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(__file__), "..")
W, H = 1200, 750
TXT, MUT, AZUL = (224,242,254), (147,180,232), (56,189,248)

def fonte(tam, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, tam) if os.path.exists(p) else ImageFont.load_default()

MENTORES = [("Marina","programacao · 2/2"),("Otávio","dados · 1/1"),
            ("Paula","design · 1/2"),("Rafael","negocios · 1/1")]
MENTORADOS = [("Sara","programacao"),("Vitor","programacao"),("Tiago","dados"),
              ("Uma","design"),("Wanda","negocios")]
# (mentor_idx, mentorado_idx, cor status)
PARES = [(0,0,AZUL),(0,1,(129,140,248)),(1,2,(251,146,60)),(2,3,AZUL),(3,4,(129,140,248))]
TRILHA = [("18/11","currículo e LinkedIn"),("02/12","simulado de entrevista"),
          ("09/12","revisão do projeto"),("23/12","próximo sugerido")]

def curva(d, x1, y1, x2, y2, cor, largura):
    pontos = []
    for i in range(41):
        t = i/40
        mt = 1-t
        cx1, cy1, cx2, cy2 = x1+230, y1, x2-230, y2
        x = mt**3*x1 + 3*mt*mt*t*cx1 + 3*mt*t*t*cx2 + t**3*x2
        y = mt**3*y1 + 3*mt*mt*t*cy1 + 3*mt*t*t*cy2 + t**3*y2
        pontos.append((x,y))
    d.line(pontos, fill=cor, width=largura)

def quadro(destaque=0):
    img = Image.new("RGB", (W, H), (4,8,31)); d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, cor in [(160,0,(30,58,138)), (1140,20,(49,46,129))]:
        for i in range(240):
            d.ellipse([cx-330+i, cy-290+i, cx+330-i, cy+290-i], fill=cor+(2,))
    d.text((44,30), "ARA 216 · Mentoria em Rede", font=fonte(36,True), fill=TXT)
    d.text((44,80), "5 pares conectados · 2 em dia · 1 atrasado · 2 sem encontro", font=fonte(18), fill=MUT)
    for i,a in enumerate(["todas","programacao","dados","design","negocios"]):
        x = 640+i*104
        d.rounded_rectangle([x,32,x+96,70],19, fill=(37,99,235) if i==0 else (255,255,255,20),
                            outline=(255,255,255,45))
        d.text((x+48,51), a, font=fonte(12,True), fill=TXT, anchor="mm")
    d.rounded_rectangle([44,116,1156,540],24, fill=(255,255,255,14), outline=(255,255,255,40))
    ys_m = [176+i*104 for i in range(4)]
    ys_d = [160+i*88 for i in range(5)]
    for i,(mi,di,cor) in enumerate(PARES):
        curva(d, 300, ys_m[mi], 900, ys_d[di], cor+(255 if i==destaque else 140,),
              6 if i==destaque else 3)
    for i,(nome,meta) in enumerate(MENTORES):
        y = ys_m[i]
        d.rounded_rectangle([70,y-34,300,y+34],16, fill=(11,21,51), outline=AZUL+(160,), width=2)
        d.text((90,y-20), nome, font=fonte(19,True), fill=TXT)
        d.text((90,y+6), "mentor(a) · "+meta, font=fonte(13), fill=MUT)
    for i,(nome,area) in enumerate(MENTORADOS):
        y = ys_d[i]
        d.rounded_rectangle([900,y-32,1130,y+32],16, fill=(11,21,51), outline=AZUL+(160,), width=2)
        d.text((1110,y-18), nome, font=fonte(19,True), fill=TXT, anchor="ra")
        d.text((1110,y+8), area, font=fonte(13), fill=MUT, anchor="ra")
    d.rounded_rectangle([44,560,1156,706],24, fill=(255,255,255,14), outline=(255,255,255,40))
    d.text((70,578), "Trilha de encontros — Marina ⟷ Sara", font=fonte(19,True), fill=TXT)
    d.line([96,648,1104,648], fill=AZUL+(90,), width=3)
    for i,(data,tema) in enumerate(TRILHA):
        x = 110+i*300
        ultimo = i == len(TRILHA)-1
        d.ellipse([x-10,638,x+10,658], fill=(129,140,248) if ultimo else AZUL)
        d.text((x,614), data, font=fonte(16,True), fill=(125,211,252))
        d.text((x,666), tema, font=fonte(14), fill=MUT)
    return img

os.makedirs(os.path.join(RAIZ,"assets"), exist_ok=True)
quadro().save(os.path.join(RAIZ,"assets","print.png"))
qs = [quadro(i) for i in range(5)]
qs[0].save(os.path.join(RAIZ,"assets","demo.gif"), save_all=True,
           append_images=qs[1:]+[qs[0]], duration=900, loop=0)
print("print.png e demo.gif gerados")
