"""Lámina de comparación del terreno. Las observaciones de 2018 se reducen a envolvente y residuos por bloque."""
from ensayo import *
from optica import eje
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter,MultipleLocator
def pintar(q):
    a,_=reaccion(q)
    j=leer(carpeta/'Ensayo.json')
    r=leer(carpeta/'Nodos_prueba.json')
    dem=suelo.copy()
    for fi,col,old,new in r['nodos']:
        assert abs(dem[fi,col]-old)<1.e-6
        dem[fi,col]=new
    ink='#302f2d';muted='#6a6a62';teal='#006758';orange='#be5126';paper='#fcfaf5';grid='#ddd9cd';pale='#d8dfd5'
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'axes.facecolor':paper,'axes.edgecolor':grid,'axes.spines.top':False,'axes.spines.right':False,'font.size':10.5})
    fig=plt.figure(figsize=(15.6,10.),facecolor=paper,dpi=125)
    fig.text(.058,.953,'SEPÚLVEDA    /    LOS FUEROS   ·   0490                                         GEOMETRÍA DE ESTUDIO     02',fontsize=10.3,weight='bold',color=teal)
    fig.text(.058,.900,'La calzada frente al portón',fontsize=29,weight='bold')
    fig.text(.058,.864,'El vuelo de septiembre de 2018 cubre 13 m de calzada que quedaron en sombra en 2025. El ensayo conserva la caída hacia poniente.',color=muted,fontsize=12.)
    fig.text(.937,.940,'ESTUDIO   /   SIN ACTIVAR',fontsize=9.8,weight='bold',ha='right',color=orange)
    # Mapa con orientación norte arriba y escala métrica igual en X e Y.
    ax=fig.add_axes([.058,.458,.512,.350])
    ax.set_xlim(-55.,-31.);ax.set_ylim(-57.89,-47.34);ax.set_aspect('equal',adjustable='box')
    ax.set_axis_off()
    road=vial(-54.,-31.,[0.])[0]
    ax.fill(*np.array(P[490][1][0]).T,facecolor='#ece2cf',edgecolor=muted,lw=1)
    ax.fill(*np.vstack((L,B[::-1])).T,facecolor='#b7aaa1',edgecolor=muted,lw=.7)
    ax.text(-51.5,-49.1,'0490   /   nº 5 de Conde',fontsize=10.4,weight='bold')
    ax.text(-40.4,-56.35,'Pretil de estudio',fontsize=10,color=muted,rotation=24)
    u,xyz=eje(490)
    pa=np.array([xyz(s,0.)[:2]for s in np.linspace(11.19,14.49,74)])
    ax.plot(*pa.T,color=ink,lw=5,solid_capstyle='butt')
    ax.annotate('Portón',xy=pa[33],xytext=(-43.,-47.69),arrowprops={'arrowstyle':'-','color':ink},weight='bold',ha='center',color=ink)
    edge=np.array(sh.MultiPoint(a[:,:2]).convex_hull.exterior.coords)
    ij=np.argwhere(suelo!=dem)
    dg=dem[tuple(ij.T)]-suelo[tuple(ij.T)]
    cmap=LinearSegmentedColormap.from_list('patina',['#e9e2c8','#9fcfc1','#00776d','#003933'])
    dots=ax.scatter(*xy(ij).T,c=dg*100,s=101,cmap=cmap,norm=Normalize(0,72),marker='s',lw=0)
    ax.plot(*edge.T,color=orange,lw=2)
    ax.plot(*road.T,color=ink,lw=1.45,dashes=(3.2,2.2))
    ax.text(-52.8,-56.78,'Eje OSM',fontsize=9.6,color=ink,rotation=13)
    ax.annotate('N',xy=(-33.2,-48.5),xytext=(-33.2,-50.26),ha='center',weight='bold',arrowprops={'arrowstyle':'-|>','color':ink})
    ax.plot([-36,-33],[-57.13]*2,lw=2,color=ink)
    ax.text(-34.5,-56.82,'3 m',fontsize=10,ha='center')
    
    bar=fig.add_axes([.06,.414,.225,.010])
    cb=fig.colorbar(dots,cax=bar,orientation='horizontal',ticks=[0,18,36,54,72])
    cb.ax.tick_params(labelsize=9.0,length=2);cb.outline.set_visible(False)
    fig.text(.060,.435,'Incremento ensayado · cm',fontsize=9.7,color=muted)
    fig.add_artist(Line2D([.315,.344],[.423,.423],transform=fig.transFigure,color=orange,lw=2.0))
    fig.text(.351,.419,'Envolvente de los 39 ecos de 2018',fontsize=10.,color=ink)
    fig.text(.602,.793,'CUÁNTO CAMBIA EL AJUSTE',fontsize=10.4,color=teal,weight='bold')
    fig.text(.602,.750,'Error absoluto en los 39 apoyos',fontsize=16.4,weight='bold')
    for pos,txt in zip([.602,.842,.935],['Comprobación','Mediana','P95']):
        fig.text(pos,.707,txt,ha='left' if pos==.602 else 'right',fontsize=10.1,color=muted)
    for pos,label,key,color in [(.667,'Terreno de partida','antes',ink),(.629,'Ensayo ajustado','ajuste',teal),(.591,'Retirada por tramos de 2 m','retirada_en_bloques',ink)]:
        v=j['muestra'][key]['error_abs_p50_p95_m']
        fig.text(.602,pos,label,fontsize=11.6,color=color)
        for xx,vv in zip([.842,.935],v):
            fig.text(xx,pos,('%.1f cm'%(vv*100)).replace('.',','),ha='right',fontsize=11.6,color=color,weight='bold')
    fig.add_artist(Line2D([.602,.935],[.562,.562],transform=fig.transFigure,color=grid,lw=1))
    fig.text(.602,.519,'229 nodos    /    70,75 m²    /    +70,6 cm máx.',fontsize=12.,weight='bold')
    fig.text(.602,.475,'Se conservan los 673 apoyos de suelo de 2025 en 15 m,\nel contacto con el pretil y el pie de la fachada.',fontsize=10.55,color=muted,linespacing=1.45)
    fig.text(.602,.403,'137 nodos quedan fuera de la envolvente de los ecos.\nLa transición y el umbral aún requieren una medición.',fontsize=10.55,color=orange,linespacing=1.45)
    lab=fig.add_axes([.091,.119,.843,.190])
    lab.set_ylim(74.82,76.68);lab.set_xlim(-53.,-35.)
    lab.set_yticks([75,75.5,76,76.5])
    lab.yaxis.set_major_formatter(FuncFormatter(lambda x,i:('%.1f'%(900+x)).replace('.',',')))
    lab.set_xticks(np.arange(-53.,-34.,2.));lab.tick_params(length=0,pad=8)
    lab.set_ylabel('Cota · m',labelpad=9)
    lab.set_xlabel('X local · m desde E 437 250     /     ETRS89 · UTM 30N',labelpad=8,fontsize=9.8)
    lab.grid(axis='y',color=grid,alpha=.88)
    w=vial(-53.,-34.98,[0.])[0]
    lab.fill_between(w[:,0],tri(w,suelo),tri(w,dem),color=pale)
    for tag,color,s in [('Partida',ink,suelo),('Ensayo',teal,dem)]:
        lab.plot(w[:,0],tri(w,s),color=color,lw=2.5,label=tag)
    lab.legend(loc='upper left',frameon=False,ncol=2,fontsize=10)
    fig.text(.060,.338,'Perfil longitudinal sobre el eje cartografiado',fontsize=15.,weight='bold')
    fig.text(.935,.338,'Alturas ampliadas para hacer visible la diferencia',ha='right',fontsize=9.5,color=muted)
    fig.text(.058,.025,'Obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es.  Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es.  © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',fontsize=8.0,color=muted)
    fig.text(.058,.010,'DGC 40227.  © colaboradores de OpenStreetMap · ODbL 1.0.  Posición del vano interpretada en Sepúlveda, Segovia.jpg, de Michael Jean, Wikimedia Commons, CC BY-SA 3.0.',fontsize=8.0,color=muted)
    fig.savefig(carpeta/'Calzada.png',dpi=125,facecolor=paper)
    plt.close(fig)
if __name__=='__main__':pintar(leerq(sys.argv[1:]))
