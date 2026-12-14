"""Lámina original de diagnóstico de paso, basada únicamente en observaciones autorizadas."""
from contraste import *
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.ops import unary_union
AZUL='#173e4b';TEJA='#a44831';PAPEL='#f7f5ef';GRIS='#dbdcd7';VERDE='#538470';OCRA='#efc66c';TINTA='#1f3031'
def pol(ax,co,fc=None,ec=AZUL,lw=1.,z=2,**kw):
    ax.fill(*np.asarray(co).T,fc=fc or'none',ec=ec,lw=lw,zorder=z,**kw)
def borde(ax,co,**kw):ax.plot(*np.asarray(co).T,**kw)
def orto(ax,xlim,ylim,piezas,etiquetas):
    ax.set_facecolor('#fbfaf6');ax.set(xlim=xlim,ylim=ylim,aspect=1)
    ax.grid(which='major',axis='both',color='#d9dbd2',lw=.49,zorder=0)
    ax.set_axisbelow(True);ax.tick_params(colors='#505d59',labelsize=8,length=2)
    for sp in ax.spines.values():sp.set_edgecolor('#cbc9ba')
    for i,pt in zip(piezas,etiquetas):
        pol(ax,M.huella(i),fc=GRIS,ec='#8e9791',lw=.8)
        ax.text(*pt,str(i).zfill(4),fontsize=8,color='#415151',ha='center',weight='bold',zorder=11)
    borde(ax,M.eje,color=TEJA,lw=1.5,zorder=7)
def escala(ax,x,y,t):
    ax.plot([x,x+t],[y,y],c=AZUL,lw=1.5,zorder=15)
    for k in [x,x+t]:ax.plot([k,k],[y-.09,y+.09],c=AZUL,lw=1,zorder=15)
    ax.text(x+t*.5,y+.19,f'{t} m',ha='center',color=AZUL,fontsize=8,zorder=15)
def lamina(v,save=False):
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':TINTA})
    w=Nube(v);x,y,z,c=w.x,w.y,w.z,w.c
    q=leer('Recinto.json');f=leer('Contraste.json')
    fig=plt.figure(figsize=(14,9.3),facecolor=PAPEL)
    def text(x,y,t,k=11,c=TINTA,weight='normal'):fig.text(x,y,t,size=k,color=c,weight=weight,ha='left')
    text(.055,.939,'SEPÚLVEDA    /    EL PESO DEL AGUA                                        SUBIDA EL SALVADOR    ·    14 XII 2026',10,AZUL,'bold')
    text(.055,.885,'Dónde acaba la calle y qué queda detrás de la tapia',22,AZUL,'bold')
    text(.055,.844,'Geometría de prueba a escala métrica. Norte arriba. Las coordenadas de los ejes están en metros locales.',11)
    text(.055,.777,'01    El cierre ante Eulogio Horcajo',14,AZUL,'bold')
    text(.655,.777,'02    El patio del arranque',14,AZUL,'bold')
    a=fig.add_axes([.055,.292,.546,.449])
    b=fig.add_axes([.655,.292,.296,.449])
    orto(a,(-39.25,-13.35),(17.65,31.9),[504,506,507],[(-38.39,19.65),(-31.9,21.13),(-22.31,18.86)])
    pol(a,q['bolsa_segregada'],fc='#e4eee2',ec='none',z=1)
    m=(x>=-38.4)&(x<=-14)&(y>=19.8)&(y<=29)&(c==2)
    a.scatter(x[m],y[m],s=4,fc='#568496',ec='none',alpha=.5,zorder=3)
    m=(w.s>=2.4)&(w.s<24.85)&(w.e>-2.4)&(w.e<1.6)&(w.r==1)&(w.c>=4)&(w.c<=5)
    a.scatter(x[m],y[m],s=10,fc=VERDE,ec='none',alpha=.52,zorder=5)
    pol(a,q['cierre_bruto'],fc=OCRA,ec='#a76c19',lw=.8,z=6)
    borde(a,w.P.l,c='#334341',dashes=[3,3],lw=.95,zorder=7)
    for j in [0,1]:
        p=f['PV37']['puntos'][j];xx,yy=p['xyz'][:2]
        a.scatter(xx,yy,s=35,fc='white',ec=TEJA,lw=1.4,zorder=10)
        a.text(xx-.01,yy-.76,p['id'],fontsize=9,color=TEJA,weight='bold',ha='center',zorder=11)
    x0=np.array([p['xyz'][:2]for p in f['PV37']['puntos'][4:]])
    a.scatter(*x0.T,s=25,marker='x',lw=1.7,c='#672d66',zorder=11)
    a.annotate('Tres frenadas',xy=x0[0],xytext=(-29.72,22.64),fontsize=8,color='#672d66',arrowprops=dict(arrowstyle='->',lw=.8,color='#672d66'),zorder=12)
    a.text(-34.7,30.77,'Eje de la Subida',color=TEJA,fontsize=8,rotation=-2)
    a.text(-25.5,24.5,'Interior',color='#305948',size=8,weight='bold',zorder=12,bbox=dict(facecolor='#e4eee2',alpha=.79,pad=1,ec='none'))
    escala(a,-38.85,18.37,3)
    orto(b,(-1.85,11.85),(-.94,12.41),[512],[(2.15,.42)])
    for i in [514,515]:pol(b,M.huella(i),fc='#dda88a',ec=TEJA,lw=.9,alpha=.72,z=3)
    q1=unary_union([Polygon(t['puntos'])for t in leer('prismas_patio.json')])
    pol(b,np.array(q1.exterior.coords),fc=OCRA,ec='#9f6413',lw=.7,z=4)
    for i in [514,515]:
        m=contains_xy(Polygon(M.huella(i)),x,y)&(c==2)
        b.scatter(x[m],y[m],s=9,fc='#287086',ec='white',lw=.3,zorder=6)
    borde(b,w.Q.l,c='#334341',lw=1,dashes=[3,3],zorder=6)
    b.text(4.54,2.52,'0514',fontsize=8,weight='bold',ha='center',color=AZUL,zorder=8,bbox=dict(facecolor='white',alpha=.8,pad=1,ec='none'))
    b.text(9.16,4.12,'0515',fontsize=8,weight='bold',ha='center',color=TEJA,zorder=8,bbox=dict(facecolor='white',alpha=.8,pad=1,ec='none'))
    b.annotate('Cierre interpretado',xy=(4.8,5.15),xytext=(-.2,8.94),fontsize=8,color=AZUL,arrowprops=dict(arrowstyle='->',lw=.8,color=AZUL),zorder=12)
    b.annotate('Límite actual\ndel juego',xy=(10.37,3.54),xytext=(8.85,.89),fontsize=8,color=TEJA,arrowprops=dict(arrowstyle='->',lw=.8,color=TEJA),zorder=12)
    escala(b,-1.45,-.58,2)
    text(.055,.259,'A y B son las dos crestas que se ven en el descenso. El cierre de estudio aísla',9)
    text(.055,.236,'63,65 m² de interior y cubre otros 13,63 m². El suelo y su pendiente se conservan.',9)
    text(.655,.259,'Las dos huellas reúnen 95 ecos de suelo.',9)
    text(.655,.236,'La hipótesis del patio queda fuera del juego.',9)
    ley=[Line2D([0],[0],color=TEJA,lw=1.5,label='Eje OSM'),Line2D([0],[0],color='#334341',dashes=[3,3],lw=1,label='Lindero CP'),Patch(facecolor=OCRA,edgecolor='#a76c19',label='Tapia de estudio'),Patch(facecolor='#dda88a',edgecolor=TEJA,label='Huellas discutidas'),Line2D([0],[0],ls='none',marker='o',ms=4,c='#287086',label='Suelo, clase 2'),Line2D([0],[0],ls='none',marker='o',ms=5,c=VERDE,label='Primer retorno de clases 4 y 5')]
    fig.legend(handles=ley,ncol=len(ley),loc='lower left',bbox_to_anchor=(.05,.154),frameon=False,fontsize=9)
    text(.055,.124,'ETRS89 / UTM 30 N, EPSG 25830. Sumar 437250 m al este y 4572050 m al norte. Las secciones de cierre y el material son provisionales.',8,AZUL)
    text(.055,.095,'Dirección General del Catastro 40227, BU y CP. Producto derivado sin carácter oficial. © colaboradores de OpenStreetMap, ODbL 1.0.',8,AZUL)
    text(.055,.072,'Obra derivada de LiDAR-PNOA-cob3 2022–2025, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',8,AZUL)
    if save:fig.savefig(B/'Lectura.png',dpi=123)
    plt.close(fig)
if __name__=='__main__':lamina(sys.argv[1],'--guardar'in sys.argv)
