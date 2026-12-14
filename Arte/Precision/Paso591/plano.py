"""Ortofoto y nube independientes, referidas a los lados orientales del recinto."""
from jardin import *
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
orto=A/'Referencias/IGN/PNOA_2023_07_25cm.jpg'
rgb=np.array(Image.open(orto))
base=leer(G/'mobiliario_santos.json')[5:]
vias=[r for r in leer(S/'Calles_OSM.json')if r[-1]in ('31729919','292739247')]
def dibujar():
    fig,axs=plt.subplots(1,2,figsize=(15,10.5),facecolor='#f6f4ea')
    fig.subplots_adjust(left=.055,right=.977,top=.886,bottom=.14,wspace=.136)
    fig.text(.055,.949,'Santos Justo y Pastor    /    El límite del jardín',weight='bold',size=22,color='#203339')
    fig.text(.055,.912,'El recorte de julio de 2023 y los retornos del 13/09/2025 coinciden en la presencia de vegetación al oeste de la calle.',size=11,color='#48545a')
    axs[0].imshow(rgb,extent=(-225,225,-225,225),interpolation='nearest')
    axs[0].set_title('PNOA MA    ·   píxel de 25 cm',loc='left',size=11,weight='bold')
    axs[1].set_facecolor('#202d35')
    axs[1].set_title('Retornos    ·   clasificación automática inicial',loc='left',size=11,weight='bold')
    for k,color,n in [(2,'#83cef7','Suelo'),(3,'#ecb630','Baja'),(4,'#a8cd4d','Media'),(5,'#399773','Alta'),(6,'#ea8661','Edificio')]:
        h=(c==k)
        axs[1].scatter(x[h],y[h],s=7,c=color,label=n,zorder=2)
    for ax in axs:
        for i,r in enumerate(vias):
            q=np.array(r[2]);ax.plot(*q.T,c='#fff',ls=(0,(3,3)),lw=1,alpha=.83,zorder=3)
        for t in base:ax.fill(*np.array(t['puntos']).T,color='#ffc757',zorder=3,alpha=.4)
        ax.plot(*frente.T,color='#ffcf79',lw=1.6,zorder=4)
        for j,t in enumerate([k for k in puntos if k['pixel'] in [[191,385],[318,275],[361,298],[38,249],[92,187],[176,232],[485,235]]]):
            X,Y,Z=t['xyz'];ax.scatter(X,Y,c='#fff',edgecolor='#1c2936',s=46,lw=1,zorder=5)
            ax.annotate(chr(65+j),(X,Y),ha='left',va='center',color='#fff',weight='bold',size=9,xytext=(5,4),textcoords='offset points',bbox=dict(facecolor='#24313a',edgecolor='none',pad=1.6),zorder=6)
        ax.set_xlim(-29.5,-6.5);ax.set_ylim(78.8,104.8);ax.set_aspect('equal')
        ax.set_xlabel('X local · m',size=10);ax.set_ylabel('Y local · m',size=10)
        ax.tick_params(labelsize=9)
    axs[1].legend(loc='upper right',ncol=3,fontsize=8,framealpha=.96,borderpad=.5,handletextpad=.1,columnspacing=.8)
    fig.text(.055,.105,'Segmento ocre   ·   límite catastral de comprobación      /      Blanco discontinuo   ·   ejes OSM      /      Puntos A–G   ·   impactos en la toma de 107,45 s',size=10.4,color='#25353c')
    fig.text(.055,.079,'ETRS89 / UTM 30N    E = X + 437250    N = Y + 4572050     •     DGC INSPIRE CP, producto derivado sin carácter oficial     •     © OpenStreetMap, ODbL 1.0',size=9.4,color='#48545a')
    fig.text(.055,.051,'Obra derivada de PNOA MA 2023 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es    •    IGN y © Junta de Castilla y León · ITACyL    •    www.jcyl.es',size=9.4,color='#48545a')
    fig.savefig(T/'Jardin.png',dpi=102);plt.close(fig)
if __name__=='__main__':dibujar()
