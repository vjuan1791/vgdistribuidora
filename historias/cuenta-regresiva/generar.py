"""Genera la historia de la cuenta regresiva a Navidad y Año Nuevo para VG Distribuidora.
Uso: python3 generar.py [AAAA-MM-DD]   (sin fecha usa la fecha de hoy en Argentina)
Deja historia-faltan-N.html y luego render.js saca el PNG."""
import sys, datetime, os
try:
    from zoneinfo import ZoneInfo
    hoy = datetime.datetime.now(ZoneInfo("America/Argentina/Mendoza")).date()
except Exception:
    hoy = (datetime.datetime.utcnow() - datetime.timedelta(hours=3)).date()
if len(sys.argv) > 1:
    hoy = datetime.date.fromisoformat(sys.argv[1])
# Hasta el 25/12 cuenta a Navidad; del 26/12 al 1/1 cuenta a Año Nuevo
if hoy.month == 12 and hoy.day <= 25:
    fiesta, n = "Navidad", (datetime.date(hoy.year, 12, 25) - hoy).days
elif (hoy.month == 12 and hoy.day > 25) or (hoy.month == 1 and hoy.day == 1):
    fiesta = "Año Nuevo"
    n = (datetime.date(hoy.year + (1 if hoy.month == 12 else 0), 1, 1) - hoy).days
else:
    sys.exit(f"Fuera de la cuenta regresiva ({hoy})")
if n > 30:
    sys.exit(f"Fuera de la cuenta regresiva ({hoy}, faltan {n})")

# Paletas: fondo, color acento (degradé del número), texto, logo
PALETAS = [
    dict(bg="#a3182b 0%,#6d0f1d 45%,#360710 100%", g1="#fff6dc", g2="#f3d28a", g3="#b98a35", acc="#f3d28a", txt="#f6ead2", sub="#f1dcc0", logo="logo-oro.png"),       # bordó
    dict(bg="#1f6b47 0%,#0f3f2b 45%,#061c13 100%", g1="#fff6dc", g2="#f3d28a", g3="#b98a35", acc="#f3d28a", txt="#f6ead2", sub="#dfe9df", logo="logo-oro.png"),       # verde
    dict(bg="#2b2b2b 0%,#141414 50%,#050505 100%", g1="#fff3cf", g2="#e9c46a", g3="#a8782a", acc="#e9c46a", txt="#f5f0e6", sub="#cfc8bb", logo="logo-oro.png"),       # negro y oro
    dict(bg="#fffaf0 0%,#f4e6cc 55%,#e3cba3 100%", g1="#d63447", g2="#b3192e", g3="#7a0f1f", acc="#b3192e", txt="#3a1d12", sub="#6e4a36", logo="logo-navy.png"),       # crema y rojo
    dict(bg="#e0303f 0%,#b5121f 50%,#6e0812 100%", g1="#ffffff", g2="#fff1d6", g3="#f3d28a", acc="#fff1d6", txt="#ffffff", sub="#ffe1e1", logo="logo-crema.png"),     # rojo navideño
    dict(bg="#3b2a63 0%,#1f1440 50%,#0c0720 100%", g1="#fff6dc", g2="#f3d28a", g3="#c08a3a", acc="#f3d28a", txt="#f3eefc", sub="#d8cff0", logo="logo-oro.png"),       # violeta noche
    dict(bg="#0f5560 0%,#073840 50%,#021a1e 100%", g1="#ffffff", g2="#e8f3f2", g3="#c9a35a", acc="#e8c27a", txt="#eefaf8", sub="#cfe6e3", logo="logo-crema.png"),     # petróleo
]
# Productos: [izq-afuera, izq, centro, der, der-afuera]  (todos están en la web)
SETS = [
    ["amarula", "baileys", "sidra-rama-caida", "santa-julia-chenin-dulce", "cosecha-tardia"],
    ["jack-1l", "sidra-rama-caida", "skyy-comun", "baileys", "sheridans"],
    ["jack-1l", "dv-catena", "sidra-rama-caida", "santa-julia-malbec", "jager"],
    ["aperol", "sidra-rama-caida", "skyy-comun", "santa-julia-chenin-dulce", "amarula"],
    ["jager", "fernet-750", "skyy-comun", "coca-25", "aperol"],
    ["cosecha-tardia", "santa-julia-malbec", "sidra-rama-caida", "dv-catena", "sheridans"],
    ["baileys", "jack-1l", "sidra-rama-caida", "santa-julia-chenin-dulce", "amarula"],
]
ALTOS = {"chandon":640, "sidra-rama-caida":600, "black-label":600, "skyy-comun":620, "baileys":520, "amarula":430, "sheridans":380,
         "jack-1l":420, "red-label":520, "jager":440, "aperol":480, "dv-catena":540, "santa-julia-malbec":540, "santa-julia-chenin-dulce":540,
         "cosecha-tardia":470, "fernet-750":500, "coca-25":520}
GANCHOS = [
    ("¿Ya tenés con qué brindar?", "Combos de Fiestas hasta el 31/12"),
    ("¿Quién pone la bebida? 👀", "Etiquetá al que siempre se hace el distraído"),
    ("Mandáselo al que organiza la cena 📲", "Que después no digan que no avisamos"),
    ("Este año el brindis lo ponés vos 🥂", "Elegí tranqui desde el celu"),
    ("¿Dejás todo para el 24?", "Esta vez adelantate 😉"),
    ("La mesa ya la tenés. ¿Y la bebida?", "Combos de Fiestas hasta el 31/12"),
    ("Pedí ahora y olvidate 🎁", "Te lo llevamos a tu casa"),
    ("¿Qué se toma en tu mesa? 🍷", "Hay para todos los gustos"),
]
GANCHOS_AN = [
    ("¿Con qué vas a brindar a las 12? 🥂", "Que no te agarre sin espumante"),
    ("Que el último brindis sea bueno ✨", "Combos de Fiestas hasta el 31/12"),
    ("Mandáselo al grupo de la previa 📲", "Organizarse también es un brindis"),
    ("¿Con qué brindás vos a las 12? 🥂", "Hay para todos los gustos"),
    ("Pedí ahora y olvidate 🎁", "Te lo llevamos a tu casa"),
    ("No dejes la bebida para el 31 😅", "Adelantate y pedí hoy"),
]
i = hoy.day
P = PALETAS[i % len(PALETAS)]
S = SETS[(i + i // 7) % len(SETS)]  # corre una posición por semana para no repetir
G = GANCHOS[i % len(GANCHOS)] if fiesta == "Navidad" else GANCHOS_AN[i % len(GANCHOS_AN)]

if fiesta == "Año Nuevo":
    # un grupo distinto por día (y distinto del de Navidad el 26)
    S = {26: SETS[4], 27: SETS[5], 28: SETS[2], 29: SETS[6], 30: SETS[0], 31: SETS[3], 1: SETS[1]}[hoy.day]
    if n == 0:
        titulo = '<div class="feliz">¡Feliz<br>Año Nuevo!</div>'
        G = ("¡Gracias por este año! ✨", "Que el próximo venga con muchos brindis")
    elif n == 1:
        titulo = '<div class="falt">HOY SE BRINDA</div><div class="feliz" style="margin-top:20px;font-size:170px">31/12</div><div class="dias">Último día del año ✨</div>'
        G = ("¿Ya tenés todo para las 12? 🥂", "Si te falta algo, todavía estás a tiempo")
    else:
        titulo = f'<div class="falt">FALTAN</div><div class="num">{n}</div><div class="dias">días para <b>Año Nuevo</b> 🥂</div>'
elif n == 0:
    arriba, numero, abajo = "", "", ""
    titulo = '<div class="feliz">¡Feliz<br>Navidad!</div>'
    G = ("Gracias por elegirnos este año 🎄", "Brindamos con vos")
    S = SETS[0]
elif n == 1:
    titulo = '<div class="falt">MAÑANA ES</div><div class="feliz" style="margin-top:20px">Navidad</div><div class="dias">Hoy es <b>Nochebuena</b> 🎄</div>'
    G = ("¿Todo listo para brindar? 🥂", "Si te falta algo, todavía estás a tiempo")
else:
    titulo = f'<div class="falt">FALTAN</div><div class="num">{n}</div><div class="dias">días para <b>Navidad</b> 🎄</div>'

pos = [("left:60px", "rotateY(30deg) rotateZ(-5deg)"), ("left:225px", "rotateY(20deg) rotateZ(-3deg)"), (None, ""),
       ("right:225px", "rotateY(-20deg) rotateZ(3deg)"), ("right:60px", "rotateY(-30deg) rotateZ(5deg)")]
bot = []
for k, (prod, (lado, tr)) in enumerate(zip(S, pos)):
    h = ALTOS.get(prod, 500) if k == 2 else int(ALTOS.get(prod, 500) * (0.95 if k in (1, 3) else 0.85))
    if k == 2:
        bot.append(f'<div class="b c"><img src="cut/{prod}.png" style="height:{h}px"></div>')
    else:
        bot.append(f'<div class="b" style="{lado};transform:{tr};z-index:{1 if k in (0,4) else 2}"><img src="cut/{prod}.png" style="height:{h}px"></div>')
# el del centro va arriba de todo
bot = [b for k, b in enumerate(bot) if k != 2] + [bot[2]]

chispas = "".join(f'<div class="spark" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"></div>' for x, y, s in
                  [(120,300,8),(930,260,10),(860,640,6),(180,780,7),(70,560,5),(1000,900,6),(300,170,5),(760,200,7)])
estrellas = "".join(f'<div class="star" style="left:{x}px;top:{y}px;font-size:{s}px">✦</div>' for x, y, s in
                    [(150,420,34),(880,470,44),(960,760,24),(90,900,26)])

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter;position:relative;color:{P["txt"]};
background:radial-gradient(70% 40% at 50% 62%,{P["bg"]})}}
.spark{{position:absolute;border-radius:50%;background:{P["acc"]};box-shadow:0 0 12px 3px {P["acc"]}aa}}
.star{{position:absolute;color:{P["acc"]};text-shadow:0 0 14px {P["acc"]}}}
.logo{{position:absolute;top:96px;left:50%;transform:translateX(-50%);height:96px}}
.top{{position:absolute;top:230px;width:100%;text-align:center}}
.falt{{font-size:34px;letter-spacing:.4em;font-weight:500;color:{P["acc"]};padding-left:.4em}}
.num,.feliz{{font-weight:900;letter-spacing:-.06em;margin-top:6px;
background:linear-gradient(180deg,{P["g1"]} 0%,{P["g2"]} 45%,{P["g3"]} 100%);-webkit-background-clip:text;color:transparent;
filter:drop-shadow(0 14px 30px rgba(0,0,0,.35))}}
.num{{font-size:430px;line-height:.85}}
.feliz{{font-size:190px;line-height:.92;letter-spacing:-.045em;padding:10px 0 20px}}
.dias{{font-size:54px;font-weight:300;margin-top:6px}}
.dias b{{font-weight:700}}
.stage{{position:absolute;top:830px;left:0;right:0;height:640px;perspective:1600px}}
.b{{position:absolute;bottom:0;filter:drop-shadow(0 30px 30px rgba(0,0,0,.5))}}
.b.c{{left:0;right:0;display:flex;justify-content:center;bottom:-10px;z-index:3}}
.floor{{position:absolute;left:80px;right:80px;bottom:-40px;height:90px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.45),transparent)}}
.foot{{position:absolute;bottom:150px;width:100%;text-align:center;padding:0 60px}}
.q{{font-size:54px;font-weight:800;letter-spacing:-.02em;line-height:1.1}}
.s{{font-size:32px;font-weight:300;margin-top:14px;color:{P["sub"]}}}
.url{{display:inline-block;margin-top:30px;border:2px solid {P["acc"]};color:{P["acc"]};font-weight:600;font-size:34px;padding:16px 38px;border-radius:999px;letter-spacing:.02em}}
</style></head><body>
{chispas}{estrellas}
<img class="logo" src="{P["logo"]}">
<div class="top">{titulo}</div>
<div class="stage" style="top:{"830px" if "num" in titulo else "740px"}"><div class="floor"></div>{"".join(bot)}</div>
<div class="foot"><div class="q">{G[0]}</div><div class="s">{G[1]}</div><div class="url">vgdistribuidora.com.ar</div></div>
</body></html>'''
aqui = os.path.dirname(os.path.abspath(__file__))
nombre = f"historia-{'navidad' if fiesta == 'Navidad' else 'anio-nuevo'}-{hoy.isoformat()}"
open(os.path.join(aqui, nombre + ".html"), "w").write(html)
print(nombre)
