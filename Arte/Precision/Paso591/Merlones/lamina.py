"""Alzado frente a los retornos del escarpe, con datos posteriores reservados."""
from analizar import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
CAB='#143c45';CAP='#475453';A='#a04822';B='#23769b';GR='#faf9f3'
q=json.loads((D/'Alzado.json').read_text())
destino=D.parents[3]/'Pruebas/Precision/Paso591'
def figura():
    fig,axs=plt.subplots(2,1,figsize=(15,8.45),facecolor=GR,sharex=True,gridspec_kw={'height_ratios':[2.1,.95]})
    fig.subplots_adjust(left=.068,right=.967,top=.823,bottom=.19,hspace=.165)
    fig.text(.054,.937,'Barbacana    /    El perfil sobre la muralla',weight='bold',fontsize=22,color=CAB)
    fig.text(.054,.897,'Hay doce grupos de ecos altos antes de 0585. La última pieza se corta al terminar la malla de terreno verificada.',fontsize=11,color=CAP)
    a,h=axs
    for ax in axs:
        ax.axvspan(21.5,22.565,color='#dfded1')
        ax.axvspan(22.565,29,color='#e6ece8')
        ax.axvline(21.5,ls='--',lw=1,color=CAP)
        ax.axvline(22.565,ls='--',lw=1,color=CAP)
        ax.grid(axis='y',alpha=.22)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
        ax.spines[['bottom','left']].set_color('#859598')
        ax.tick_params(labelsize=9.5,colors=CAP)
    a.set_xlim(0,29)
    a.set_ylim(985.61,988.64)
    huellas=np.array([v['coronacion'] for v in ficha['secciones']if v['integrar']])
    a.plot(np.arange(.5,22,1),900+huellas[:,2],lw=1.35,c='#31464f',label='Coronación de apoyo')
    a.text(22.85,988.38,'Control reservado   ·   0585',weight='bold',size=10,color=CAP)
    for seg in q['segmentos']:
        r0,r1=seg['a'],seg['b']
        v=seg['z']
        ca=np.interp([r0,r1],np.arange(.5,22,1),huellas[:,2])
        a.fill_between([r0,r1],ca+900,v+900,color='#c8b69c',alpha=.62,linewidth=0)
        a.plot([r0,r1],[v+900]*2,lw=1.45,c=CAB)
        if seg['tipo']=='alto':a.text((r0+r1)/2,v+900+.227,seg['id'][1:],size=9,color=CAB,ha='center',weight='bold')
    mascara=ancha&(z<88.45)
    a.scatter(u[mascara],900+z[mascara],s=10,alpha=.4,color='#86877e',label='Otros retornos')
    for ax,data in [(a,900+z),(h,w)]:
        for grupo,tinte,nombre in [(estrecha,A,'Banda alta'),(b,B,'Banda inferior')]:
            ax.scatter(u[grupo],data[grupo],s=22,color=tinte,alpha=.94,edgecolor='white',lw=.45,label=nombre)
    h.set_ylim(-.16,1.25)
    h.set_xticks(range(30))
    for centro in model:h.axvline(centro,c='#84886c',lw=.75,zorder=0,alpha=.7)
    a.set_ylabel('Cota  ·  m',color=CAP);h.set_ylabel('W hacia el oeste  ·  m',color=CAP)
    h.set_xlabel('Distancia U desde el origen del estudio, en dirección al Azogue  ·  m',color=CAP)
    a.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=4,frameon=False,fontsize=10)
    fig.text(.054,.103,'Paso de ajuste 1,856 m    ·    Al reservar cada grupo por turno, el error máximo de su centro es de 6,6 cm. Las aristas se estiman por separado.',fontsize=10.2,color=CAB)
    fig.text(.054,.068,'La repetición sirve para contrastar el ritmo del alzado. El modelo se limita al tramo de apoyo entre U = 0,5 y 21,5 m. Elaboración propia, sin carácter oficial.',fontsize=9.3,color=CAP)
    fig.text(.054,.035,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es   •   IGN y © Junta de Castilla y León · ITACyL   •   www.jcyl.es   •   DGC INSPIRE BU',fontsize=9.1,color=CAP)
    fig.savefig(destino/'Remate.png',dpi=104);plt.close(fig)
if __name__=='__main__':figura()
