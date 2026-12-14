"""Lámina vectorial de alternativas del mismo fragmento. Se exporta mediante Inkscape."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import json,html,subprocess,tempfile,os
p=Path(__file__).resolve().parent
d=json.loads((p/'control_escalera.json').read_text('utf8'))
r=d['banda_inferior']
ink='#173937';paper='#f7f3e8';dim='#415b55';jade='#126f63';orange='#ad4925';line='#c3ccbd';white='#fffef9';pale='#e2ede6'
svg=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1450 1010" width="1450" height="1010">']
def rect(x,y,w,h,fill,rad=0):
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{fill}"/>')
def text(x,y,s,size=21,color=ink,strong=False,fam='DejaVu Sans',anchor='start'):
 svg.append(f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{700 if strong else 400}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{html.escape(str(s))}</text>')
def segment(a,b,c=ink,w=1):
 svg.append(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{c}" stroke-width="{w}"/>')
def dot(x,y,col=ink):
 svg.append(f'<circle cx="{x}" cy="{y}" r="5.6" fill="{col}" stroke="white" stroke-width="1.8"/>')
def val(x,n=2):
 q=Decimal(str(x)).quantize(Decimal(1).scaleb(-n),rounding=ROUND_HALF_UP)
 return str(q).replace('.',',')
rect(0,0,1450,1010,paper)
rect(0,0,1450,128,ink)
text(45,42,'SEPÚLVEDA     /     ENLACE DE LOS FUEROS CON EL CONDE     /     VÍA OSM 292662910',17,'#f8ce81',True)
text(43,98,'La escalera de Trigo 3',47,white,False,'DejaVu Serif')
text(1405,92,'Estudio aislado  ·  Fuera del juego',24,white,True,anchor='end')
text(45,172,'Dos ajustes a los mismos 20 ecos de suelo',29,ink,True)
text(45,207,'Se reconocen tres tabicas antes de la meseta en una vista de 2015. La base queda fuera del encuadre.',22,dim)
rect(45,233,682,390,white,14)
text(68,267,'Cota sobre el nivel del mar · m',17,dim,True)
xv=lambda x:139+(x-.7)*278
yv=lambda z:534-(z-78.56)*383
for j in range(7):
 z=78.6+j*.1;y=yv(z)
 segment((135,y),(702,y),line,.9)
 text(121,y+5,val(z+900,1),16,dim,anchor='end')
for j in range(6):
 x=.70+j*.4;X=xv(x)
 segment((X,306),(X,542),line,.85)
 text(X,565,val(x,1),16,dim,anchor='middle')
text(416,600,'Distancia en el perfil local D · m',16,dim,True,anchor='middle')
for j,(x,c) in enumerate([(744,jade),(1083,orange)]):
 code='AB'[j]
 a=r['alternativa_'+code.lower()]
 rect(x,233,322,390,white,14)
 text(x+17,267,'Alternativa '+code,21,c,True)
 svg.append(f'<image x="{x+11}" y="286" width="300" height="238" xlink:href="Capturas/Escalera_{code}_estudio.png"/>')
 text(x+17,558,'Raíz del error cuadrático medio',16,dim)
 text(x+17,595,val(a['rmse_local_m']*100,2)+' cm',29,c,True)
 t=[.7,*a['bordes_intermedios_m'],2.70];h=a['cotas_locales_m']
 for k in range(4):
  segment((xv(t[k]),yv(h[k])),(xv(t[k+1]),yv(h[k])),c,3.8)
  if k<3:segment((xv(t[k+1]),yv(h[k])),(xv(t[k+1]),yv(h[k+1])),c,3.8)
for _,_,s,z in r['apoyos_s_e_d_z']:dot(xv(s),yv(z))
dot(428,261);text(442,267,'Suelo',16,dim)
for x,c,title in [(533,jade,'A'),(613,orange,'B')]:
 segment((x,261),(x+31,261),c,4);text(x+42,267,title,17,c,True)
rect(45,646,1360,135,pale,14)
for x in [490,932]:segment((x,666),(x,761),line,1.3)
for x,v,t1,t2 in [(67,'979,182 m','Mediana de los nueve ecos','junto al portal de Trigo 3.'),(514,'36 cm','Cambio máximo de una arista','al retirar un solo eco.'),(957,'2,60 m','Tramo superior sin ecos de suelo','a menos de 1,90 m del eje.')]:
 text(x,695,v,34,ink,True)
 text(x,730,t1,19,dim)
 text(x,755,t2,19,dim)
text(45,826,'Qué falta por medir',25,ink,True)
text(45,862,'Las dos muestras tienen límites artificiales. La posición, altura y sección del pasamanos son ilustrativas.',21,dim)
text(45,895,'Faltan el arranque, el desembarco, el recuento en ambos sentidos y medidas por peldaño. No hay un total certificado.',20,dim)
segment((45,920),(1405,920),line)
text(45,947,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',15,dim)
text(45,974,'Dirección General del Catastro, 40227, producto derivado sin carácter oficial. Eje © OpenStreetMap contributors · ODbL 1.0 · www.openstreetmap.org/copyright.',15,dim)
svg.append('</svg>')
(p/'Comparar_escalera.svg').write_text('\n'.join(svg),'utf8')
with tempfile.TemporaryDirectory() as td:
 for ext in ['png','pdf']:
  out=(p/'Capturas' if ext=='png' else p)/('Comparar_escalera.'+ext)
  subprocess.run(['inkscape','Comparar_escalera.svg','--export-filename='+str(out)],cwd=p,env={**os.environ,'HOME':td},check=True)
