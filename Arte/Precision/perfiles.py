"""Genera perfiles comparativos desde Contraste_rasante.csv y el recorte de 2 m."""
import argparse, csv, json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

DESTINO=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('mdt02',type=Path)
args=parser.parse_args()
raster=np.asarray(Image.open(args.mdt02))
assert raster.shape==(750,750) and raster.min()>900 and raster.max()<1100
with (DESTINO/'Contraste_rasante.csv').open(encoding='utf-8-sig',newline='') as f:
    filas=list(csv.DictReader(f,delimiter=';'))
tinta='#202e36'
rojo='#a94a28'
ocre='#a07021'
azul='#63749b'
verde='#026b64'
papel='#fbf8f0'
plt.rcParams.update({'text.color':tinta,'font.family':'DejaVu Sans','axes.labelcolor':tinta,'xtick.color':tinta,'ytick.color':tinta})
fig=plt.figure(figsize=(14,9),facecolor=papel)
fig.text(.065,.941,"SEPÚLVEDA    /    CONTROL DE RASANTE                                    PNOA   13 SEP 2025      •      ETRS89   HUSO 30",size=11,weight='bold',color=verde)
fig.text(.064,.882,"Dónde cambia el suelo bajo los pies",size=26,weight='bold',fontfamily='DejaVu Serif')
fig.legend([Line2D([],[],color=c,lw=w,ls=s) for c,w,s in [(verde,2.4,'-'),(azul,1.7,'-'),(rojo,1.8,'--')]],
   ['Mediana local de suelo LiDAR 2025','Terreno ITACyL  ·  2 m','Terreno IGN  ·  5 m'],
   ncols=3,loc='center left',bbox_to_anchor=(.057,.836),frameon=False,fontsize=11,handlelength=3,columnspacing=3.5)
salida={}
for tramo,titulo,base in [('Inicio','01    Plaza del Trigo, Plaza de España, Barbacana y Puerta del Azogue',.526),('Subida','02    Subida El Salvador',.191)]:
    f=[q for q in filas if q['tramo']==tramo]
    def obtener(k):
        return np.array([float(i[k] or 'nan') for i in f])
    s,x,y,z5,z=[obtener(k) for k in ['distancia_eje_m','X_local','Y_local','MDT05_m','p50_m']]
    z2=map_coordinates(raster,np.vstack(((750-y)/2-.5,(750+x)/2-.5)),order=1)
    dz=np.abs(z2-z)
    salida[tramo]=dict(n=int(np.isfinite(z).sum()),mediana_delta_abs_m=round(float(np.nanmedian(dz)),3),
        p95_delta_abs_m=round(float(np.nanpercentile(dz,95)),3),max_delta_abs_m=round(float(np.nanmax(dz)),3))
    ax=fig.add_axes([.09,base,.85,.218],facecolor=papel)
    fig.text(.065,base+.242,titulo,size=13,weight='bold')
    fig.text(.94,base+.242,f'{np.isfinite(z).sum()} de {len(s)} muestras con apoyo',size=10,ha='right',color=verde)
    ax.grid(which='major',axis='both',color='#d5cec2',lw=.55)
    ax.set_axisbelow(True)
    ax.spines[['left','top','right']].set_visible(False)
    ax.tick_params(length=0,pad=6)
    ax.set_xlim(0,s[-1])
    ax.plot(s,z5,c=rojo,lw=1.8,ls='--')
    ax.plot(s,z2,c=azul,lw=1.7)
    ax.fill_between(s,obtener('p05_m'),obtener('p95_m'),color=verde,alpha=.15)
    ax.plot(s,z,c=verde,lw=2.1)
    ax.set_xlabel("Distancia horizontal sobre el eje (m)",labelpad=5)
    ax.set_ylabel("Cota (m)",labelpad=9)
    ax.ticklabel_format(useOffset=False)
    if tramo=='Inicio':
        ax.set_ylim(974.9,980.65)
        ax.axvspan(163.5,169,color=ocre,alpha=.16,lw=0)
        ax.annotate("Azogue   /   sin apoyo",xy=(166,979.3),xytext=(150,980.03),arrowprops=dict(arrowstyle='-',color=ocre),color='#805815',ha='center',size=10)
        ax.annotate("−2,28 m respecto al MDT05",xy=(132.5,975.862),xytext=(107,975.15),arrowprops=dict(arrowstyle='-',color=verde),ha='center',color=verde,size=10)
    else:
        ax.text(.018,.85,"+20,85 m entre la primera y la última muestra con apoyo",transform=ax.transAxes,color=verde,size=11,weight='bold')
fig.text(.065,.104,'La banda verde abarca del percentil 5 al 95 de los retornos de suelo a 0,75 m del eje. El perfil no permite contar peldaños.',size=10.4)
fig.text(.065,.066,'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es    ·    © Junta de Castilla y León / ITACyL    ·    Cartografía gratuita en www.jcyl.es',size=8.5)
fig.text(.065,.046,'MDT05 IGN / SCNE    ·    Ejes © OpenStreetMap contributors, ODbL 1.0    ·    Las discrepancias entre fuentes no acreditan precisión absoluta.',size=8.5)
fig.savefig(DESTINO/'Perfiles.png',dpi=150)
(DESTINO/'Comparacion_2m.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida)
