"""Sección de control de los retornos, con el eje de calle de la base."""
import argparse,csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import laspy
import shapely as sh
BASE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('laz',type=Path)
n=laspy.read(p.parse_args().laz)
x,y,z,c=np.asarray(n.x)-437250,np.asarray(n.y)-4572050,np.asarray(n.z),np.asarray(n.classification)
a=(x>-20)&(x<24)&(y>60)&(y<93)&(c!=7)&(c!=12)&~np.asarray(n.withheld,dtype=bool)
x,y,z,c=x[a],y[a],z[a],c[a]
with (BASE/'Contraste_rasante.csv').open(encoding='utf-8-sig',newline='') as f:
    filas=[q for q in csv.DictReader(f,delimiter=';') if q['tramo']=='Inicio']
d,e,n,g=np.array([[float(q[k] or 'nan') for k in ('distancia_eje_m','X_local','Y_local','p50_m')] for q in filas]).T
via=sh.LineString(np.column_stack((e,n)))
puntos=sh.points(x,y)
distancia=sh.line_locate_point(via,puntos)
banda=(sh.distance(via,puntos)<=1.25)&(distancia>150)&(distancia<182)
datos=json.loads((BASE.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json').read_text(encoding='utf-8'))
colores={1:'#ae9c8b',2:'#006b62',6:'#a5431d'}
def color(c):return colores.get(c,'#759252')
papel='#fbf8f0'; tinta='#202e36'
plt.rcParams.update({'text.color':tinta,'font.family':'DejaVu Sans','axes.labelcolor':tinta,'xtick.color':tinta,'ytick.color':tinta})
fig=plt.figure(figsize=(14,7.8),facecolor=papel)
fig.text(.059,.928,'SEPÚLVEDA    /    CONTROL DE PASOS                            PNOA   13 SEP 2025      •      ETRS89   HUSO 30',size=11,weight='bold',color=color(2))
fig.text(.058,.853,'El paso bajo la Puerta del Azogue',size=25,weight='bold',fontfamily='DejaVu Serif')
fig.legend([Line2D([],[],color=color(k),marker='o',ms=6,lw=0) for k in [6,2,3,1]],
    ['Edificación','Suelo','Vegetación','Sin clasificar'],ncols=4,loc='center left',bbox_to_anchor=(.044,.792),frameon=False,fontsize=11)
ax=fig.add_axes([.063,.218,.314,.495],facecolor=papel)
bx=fig.add_axes([.445,.218,.513,.495],facecolor=papel)
for a in [ax,bx]:
    a.spines[['left','top','right']].set_visible(False)
    a.tick_params(length=0,pad=6)
    a.grid(axis='both',color='#d5cec2',lw=.55)
    a.set_axisbelow(True)
    a.ticklabel_format(useOffset=False)
ax.set_aspect('equal')
ax.set_xlim(-16,18)
ax.set_ylim(60,90)
for j,(plantas,rings) in enumerate(datos):
    t,u=np.asarray(rings[0]).T
    if t.min()>18 or t.max()<-16 or u.min()>90 or u.max()<60: continue
    for ring in rings:
        ax.plot(*np.asarray(ring).T,color=(tinta if j==591 else '#b4aaa1'),lw=1.6 if j==591 else .7)
ax.scatter(x,y,c=[color(i) for i in c],s=2,lw=0)
ax.scatter(x[banda],y[banda],s=16,facecolor='none',edgecolor=tinta,lw=.4)
ax.plot(e,n,c=tinta,ls='--',lw=1)
ax.annotate('Parte_0591',xy=(-2,78),xytext=(-14,87),arrowprops=dict(arrowstyle='->',color=tinta),bbox=dict(facecolor=papel,pad=3,edgecolor='none'),fontsize=10)
ax.set_xlabel('Este local (m)')
ax.set_ylabel('Norte local (m)')
bx.set_xlim(150,182)
bx.set_ylim(974,992)
bx.set_xticks(np.arange(150,183,4))
bx.axvspan(163.5,169,color='#ca9944',alpha=.16,lw=0)
bx.scatter(distancia[banda],z[banda],c=[color(i) for i in c[banda]],s=14,lw=0)
bx.plot(d,g,lw=1.4,color=color(2))
bx.annotate('Cubierta',xy=(166,988.6),xytext=(152,990),arrowprops=dict(arrowstyle='->',color=tinta),fontsize=11)
bx.text(166.25,982.3,'Altura libre\nsin medir',fontsize=10,ha='center',color=tinta)
bx.set_xlabel('Distancia horizontal sobre el eje (m)')
bx.set_ylabel('Cota (m)')
fig.text(.063,.742,'Planta   /   Huellas catastrales y eje',size=12,weight='bold')
fig.text(.445,.742,'Sección longitudinal   /   Puntos hasta 1,25 m del eje',size=12,weight='bold')
fig.text(.06,.109,'Faltan retornos de suelo suficientes del metro 163,50 al 169,00. Las cotas del pavimento y del intradós necesitan una medición en calle.',size=10.4)
fig.text(.06,.065,'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es    ·    © Junta de Castilla y León / ITACyL    ·    Cartografía gratuita en www.jcyl.es',size=8.5)
fig.text(.06,.044,'Dirección General del Catastro, INSPIRE Buildings 40227    ·    Eje © OpenStreetMap contributors, ODbL 1.0    ·    Origen local E 437250, N 4572050.',size=8.5)
fig.savefig(BASE/'Azogue.png',dpi=140)
