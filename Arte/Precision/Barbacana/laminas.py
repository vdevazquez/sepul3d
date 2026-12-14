"""Láminas de contraste espacial. Las distancias de cada eje se expresan en metros."""
from contraste import D, O, T, N, L, ficha, xy, u, w, z, c, ndvi, leer, terreno, sha
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon
from matplotlib.colors import ListedColormap
from matplotlib.ticker import MultipleLocator
BASE=D.parents[2]/'BaseOriginal'/'Base_Sepulveda'
IGN=D.parents[1]/'Referencias'/'IGN'
ORTO=IGN/'PNOA_2023_07_25cm.jpg'
datos=leer(D/'Contraste.json')
assert datos['sha256_suelo2025']==sha
ct=leer(D/'Control.json')
papel='#fbf8f0'; tinta='#202e36'; verde='#00695e'; arcilla='#a9411e'; azul='#485486'
ocre='#bc8221'; gris='#86899a'; linea='#d5cec2'; rojo='#c0362c'
clases={1:gris,2:verde,3:'#a9bf43',4:'#cc9432',5:'#865414'}
color=np.array([clases[int(q)] for q in c])
plt.rcParams.update({'text.color':tinta,'font.family':'DejaVu Sans','axes.labelcolor':tinta,'xtick.color':tinta,'ytick.color':tinta})
def iniciar(titulo,sub):
    fig=plt.figure(figsize=(16,10),facecolor=papel)
    fig.text(.046,.941,'SEPÚLVEDA    /    CALLE DE LA BARBACANA                                      '+sub,size=11,weight='bold',color=verde)
    fig.text(.045,.887,titulo,size=26,weight='bold',fontfamily='DejaVu Serif')
    return fig
def remate(fig):
    fig.text(.046,.051,'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es    ·    © Junta de Castilla y León / ITACyL    ·    Cartografía gratuita en www.jcyl.es',size=8.5)
    fig.text(.046,.032,'Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es    ·    Dirección General del Catastro, INSPIRE Buildings    ·    Eje © OpenStreetMap contributors, ODbL 1.0',size=8.5)
def paño(fig,bbox):
    ax=fig.add_axes(bbox,facecolor=papel)
    ax.spines[['left','top','right']].set_visible(False)
    ax.tick_params(length=0,pad=6,labelsize=9.7)
    ax.grid(axis='both',color=linea,lw=.55)
    ax.set_axisbelow(True)
    ax.ticklabel_format(useOffset=False)
    return ax
def med(v):return f'{float(v):.2f}'.replace('.',',')
def linea2(v):return np.array([s[v] for s in L])
def marcador(col,marker='o',ms=6):return Line2D([],[],c=col,lw=0,marker=marker,ms=ms)
def plantas():
    fig=iniciar('Un frente casi vertical entre dos rasantes','ORTOFOTO   JUL 2023     /     LiDAR   13 SEP 2025')
    ax=paño(fig,[.053,.202,.283,.58])
    bx=paño(fig,[.367,.202,.283,.58])
    cx=paño(fig,[.697,.384,.26,.399])
    fig.text(.046,.829,'01    Ortofoto de 25 cm',size=12.5,weight='bold')
    fig.text(.362,.829,'02    Retornos por altura',size=12.5,weight='bold')
    fig.text(.689,.829,'03    Proyección del frente',size=12.5,weight='bold')
    red=np.array([q[2] for q in leer(BASE/'Calles_OSM.json') if q[5]=='32451172'][0])
    edificios=leer(BASE/'Volumenes_Catastro.json')
    pp=leer(D/'PNOA_ficha.json')['features'][0]['properties']
    assert pp['Fecha']=='2023-07' and float(pp['Resolucion'])==.25
    # Del archivo de mundo se obtienen los centros del primer y último píxel.
    a,b0,c0,d,e,f=np.loadtxt(ORTO.with_suffix('.jgw'))
    assert b0==c0==0
    img=plt.imread(ORTO)
    l,r=e-437250-a/2,e-437250+(img.shape[1]-.5)*a
    h,g=f-4572050-d/2,f-4572050+(img.shape[0]-.5)*d
    ax.imshow(img,extent=(l,r,g,h),interpolation='none')
    ax.grid(False)
    for k,q in enumerate([ax,bx]):
        q.set_aspect('equal')
        q.set_xlim(4,32)
        q.set_ylim(21,57)
        q.set_xlabel('Este local (m)')
        if k==0:q.set_ylabel('Norte local (m)')
        q.set_xticks(np.arange(5,32,5))
        q.plot(*red.T,lw=1.2,c='white' if k==0 else tinta,ls='--',zorder=4)
        q.annotate('N',xy=(30.3,55.8),xytext=(30.3,52.8),ha='center',color=tinta if k else 'white',weight='bold',
            arrowprops=dict(arrowstyle='-|>',lw=1.2,color=tinta if k else 'white'),size=10)
        anillo=edificios[585][1][0]
        q.add_patch(Polygon(anillo,facecolor='#e7733b28',edgecolor='#f1a37c' if k==0 else arcilla,lw=1.3,hatch='///',zorder=3))
        q.text(17.2,54.2,'Parte_0585',color=arcilla,size=10,weight='bold',bbox=dict(facecolor=papel,edgecolor='none',pad=2),zorder=5)
        q.annotate('',xy=(10.7,50),xytext=(17.2,54.2),arrowprops=dict(arrowstyle='-',lw=1.1,color=arcilla if k else '#f0a884'),zorder=4)
        q.plot(*linea2('pie')[:,:2].T,c='#50ffe5' if k==0 else verde,lw=1.7,zorder=4)
        q.plot(*linea2('coronacion')[:,:2].T,c='#ffbf4a' if k==0 else arcilla,lw=2.1,zorder=4)
        q.plot([5.4,10.4],[22.5,22.5],c='white' if k==0 else tinta,lw=2.2)
        q.text(7.9,23,'5 m',ha='center',size=9,weight='bold',color='white' if k==0 else tinta)
        for tag,i in zip('ABC',[3,10,19]):
            v=L[i]['u']
            pp=O+v*T
            q.plot(*np.stack([pp+N*3.4,pp-N*6.25]).T,c='white' if k==0 else tinta,lw=.9,zorder=4)
            q.text(*(pp-N*7.1),tag,ha='center',va='center',color=papel,weight='bold',size=9,
                bbox=dict(boxstyle='circle,pad=.24',facecolor=tinta,edgecolor=papel,lw=.6),zorder=5)
    p=bx.scatter(*xy.T,c=z+900,s=10,cmap='viridis',vmin=975.8,vmax=988,lw=0,zorder=2)
    fig.colorbar(p,cax=fig.add_axes([.39,.14,.245,.013]),orientation='horizontal',ticks=[976,980,984,988])
    fig.text(.365,.112,'Cota (m)',size=9)
    fig.legend([Line2D([],[],c=q,lw=2.6) for q in ['#16b6a2','#cf841f']],['Pie de la pendiente','Coronación'],frameon=False,
               bbox_to_anchor=(.046,.145),loc='center left',ncols=2,fontsize=10,columnspacing=1.1)
    f=(u>=0)&(u<22.565)&(w>-1.5)&(w<1.5)
    cx.scatter(u[f],z[f]+900,c=color[f],s=12,lw=0)
    cx.set_xlim(0,22.565)
    cx.set_ylim(975,989)
    cx.set_xlabel('Distancia a lo largo del frente, u (m)')
    cx.set_ylabel('Cota (m)')
    for k,tipo,cor in [('pie','-',verde),('arranque',':',tinta),('coronacion','-',arcilla),('banda','--',ocre)]:
        cx.plot([a['u'] for a in L],linea2(k)[:,2]+900,c=cor,lw=1.2,ls=tipo)
    cx.axhspan(980.40,985.80,color=verde,alpha=.065,lw=0)
    fig.text(.692,.298,'94 de 97',size=19,weight='bold',color=verde)
    fig.text(.692,.262,'retornos entre las cotas 980,40 y 985,80 m\nquedan a 25 cm o menos del plano ajustado.',size=10.4,linespacing=1.42)
    fig.text(.692,.204,'10,07 m',size=19,weight='bold',color=verde)
    fig.text(.692,.169,'de desnivel mediano entre el eje de la calle\ny el borde de la plataforma alta.',size=10.4,linespacing=1.42)
    fig.text(.046,.082,'El rayado señala el cruce con una huella catastral. En la vista longitudinal, los colores corresponden a las clases de la lámina de secciones.',size=10.4)
    remate(fig)
    fig.savefig(D/'Barbacana.png',dpi=145)
def secciones():
    fig=iniciar('Qué mide el vuelo y dónde falla la malla regular','SECCIONES   /   PONIENTE A LA IZQUIERDA')
    simbolos=[marcador(clases[k]) for k in range(1,6)]
    simbolos.extend([Line2D([],[],c=azul,lw=1.7,ls='--'),Line2D([],[],c=arcilla,lw=1.9),marcador(tinta,'D',5)])
    fig.legend(simbolos,['1  Sin clasificar','2  Suelo','3  Vegetación baja','4  Media','5  Alta','Malla de 50 cm','Frente ajustado','Banda alta'],
        ncols=8,columnspacing=1.1,handletextpad=.4,handlelength=1.7,bbox_to_anchor=(.038,.844),loc='center left',frameon=False,fontsize=10.4)
    for h,(i,tag) in enumerate(zip([3,10,19],'ABC')):
        s=L[i]
        u0=s['u']
        ax=paño(fig,[.055+h*.313,.212,.274,.54])
        ax.set_xlim(3.50,-6.25)
        ax.set_ylim(975.25,989.05)
        ax.set_aspect('equal',adjustable='box')
        ax.set_xticks(np.arange(-6,4,1))
        ax.set_xlabel('Transversal W (m)')
        if not h:ax.set_ylabel('Cota (m)')
        fig.text(.069+h*.313,.779,f'{tag}     s = {med(s["s"])} m      /      u = {med(u0)} m',size=12.5,weight='bold')
        f=(abs(u-u0)<=1.10)
        ax.scatter(w[f],z[f]+900,c=color[f],s=25,lw=0,zorder=4)
        W=np.linspace(-6.25,3.5,401)
        ax.plot(W,900+terreno(O+T*u0+N*W[:,None]),c=azul,lw=1.8,ls='--',zorder=3)
        f=np.array([s[k] for k in ['eje','pie','arranque','coronacion','banda']])
        ws=(f[:,:2]-O)@N
        zf=f[:,2]+900
        ax.plot(ws[1:3],zf[1:3],lw=1.5,c=arcilla,ls=':',zorder=5)
        ax.plot(ws[2:4],zf[2:4],lw=2.1,c=arcilla,zorder=5)
        ax.scatter(ws[1:4],zf[1:4],s=37,lw=1.4,edgecolor=arcilla,c=papel,zorder=6)
        ax.scatter(ws[4],zf[4],s=32,lw=.8,marker='D',edgecolor=papel,c=tinta,zorder=6)
        ax.annotate('Eje',xy=(ws[0],zf[0]+.10),xytext=(ws[0],978.4),ha='center',size=9,
            arrowprops=dict(arrowstyle='->',color=tinta),bbox=dict(facecolor=papel,pad=2,edgecolor='none'))
        ax.text(-3.5,987.73,'Δ '+med(zf[3]-zf[0])+' m',ha='center',size=11,color=verde,weight='bold')
    fig.text(.046,.135,'Cada sección reúne los retornos a ±1,10 m. La línea punteada representa el talud inferior, cuyo encuentro con la cara vertical sigue sin medir.',size=11)
    fig.text(.046,.098,'La clasificación automática marca como vegetación muchos puntos del frente. La alineación geométrica es clara. El material y la función del remate siguen abiertos.',size=10.4)
    remate(fig)
    fig.savefig(D/'Secciones.png',dpi=145)
if __name__=='__main__':
    plantas()
    secciones()
