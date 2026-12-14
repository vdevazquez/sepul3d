"""Láminas de contraste en planta, sección y proyección. No altera los JPEG de referencia."""
from soporte import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.lines import Line2D

papel='#f9f6ec';tinta='#202e32';suave='#566468';rojo='#ae4727';verde='#04665d';azul='#2165a0'
oro='#fdd074';hierro='#e0ded4'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':tinta,'axes.labelcolor':suave,'xtick.color':suave,
                     'ytick.color':suave,'axes.edgecolor':hierro,'axes.facecolor':papel,'figure.facecolor':papel,
                     'axes.spines.right':False,'axes.spines.top':False,'axes.titlelocation':'left','axes.titlepad':13,'legend.frameon':False})
eco=np.loadtxt(D/'Ecos_corredor.csv',delimiter=';',skiprows=1)[:,1:]
datosC=leer(D/'Contraste.json')
def lamina(num,titulo,linea):
    fig=plt.figure(figsize=(15,10))
    fig.text(.05,.95,'SEPÚLVEDA    /    EL PESO DEL AGUA     •     CONTROL DE TERRENO',color=verde,size=10,weight='bold')
    fig.text(.95,.95,f'14 DIC 2026     /     {num:02d}   —   03',ha='right',size=10,weight='bold',color=suave)
    fig.text(.05,.895,titulo,size=25,weight='bold')
    fig.text(.05,.861,linea,size=12,color=suave)
    fig.add_artist(Line2D([.05,.95],[.073,.073],transform=fig.transFigure,color=hierro,lw=1))
    fig.text(.05,.048,'E = X + 437 250     N = Y + 4 572 050     H = Z + 900 m      •      ETRS89 / UTM 30N     •     LiDAR-PNOA-cob3 2022–2025    CC BY 4.0    scne.es',size=9,color=suave)
    fig.text(.05,.026,'IGN y © Junta de Castilla y León · ITACyL    •    Cartografía disponible gratuitamente en www.jcyl.es    •    Huellas DGC INSPIRE, sin carácter oficial    •    Ejes © OpenStreetMap, ODbL 1.0',size=8.5,color=suave)
    return fig
def foco(ax,a,b,label='',c=oro):
    ax.scatter(*a,s=45,facecolor='none',edgecolor=c,lw=1.5,zorder=6)
    if label:
        ax.annotate(label,a,xytext=b,textcoords='data',size=9.6,weight='bold',color=papel,ha='center',va='center',
                    arrowprops=dict(arrowstyle='-',color=c,shrinkB=5,shrinkA=2,lw=1.3),bbox=dict(facecolor=tinta,edgecolor='none',pad=4))
def captura(fig,rect,n,lim,titulo):
    ax=fig.add_axes(rect)
    ax.imshow(plt.imread(D/(n+'.jpg')),interpolation='nearest')
    ax.set_xlim(lim[:2]);ax.set_ylim(lim[2:])
    ax.set_axis_off()
    ax.set_title(titulo,loc='left',size=12,weight='bold',color=tinta,pad=10)
    return ax
def grafico(fig,rect,titulo,equis='X local · m',ordenada='Z local · m'):
    ax=fig.add_axes(rect)
    ax.set_title(titulo,size=12,weight='bold',color=tinta)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v:g}'.replace('.',',')))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v:g}'.replace('.',',')))
    ax.set_ylabel(ordenada,labelpad=7);ax.set_xlabel(equis,labelpad=5)
    ax.grid(color=hierro,lw=.6,zorder=0);ax.set_axisbelow(True)
    return ax
def guardar_fig(fig,nombre):
    fig.savefig(D/(nombre+'.png'),dpi=120)
    plt.close(fig)
def azogue():
    fig=lamina(1,'Azogue   /   El resalte junto al pabellón izquierdo','La esquina queda en sombra para el láser. El ensayo conserva todos los ecos de suelo y estima la pendiente desde la calle.')
    for i,s in enumerate(['Referencia','Integrado']):
        ax=captura(fig,[.05+.463*i,.544,.437,.245],s+'2600',[42,632,430,210],('01    Fotograma 2600   ·   referencia','02    Misma cámara   ·   ajuste de 13 nudos')[i])
        foco(ax,[205,316],[126,258],('Suelo','Fachada')[i])
        foco(ax,[405,337],[431,385],'A05')
    fig.text(.05,.508,'El rayo del píxel (205, 316) cambia de suelo a pared. La losa A05 conserva su contorno. Elvira está a 153,24 m del inicio.',size=11,color=suave)
    ax=grafico(fig,[.082,.159,.372,.266],'03    Planta   ·   banda de 6 m²',ordenada='Y local · m')
    for k in (583,584):
        u,v=f[k].exterior.xy
        ax.fill(u,v,color='#d9d5c9',ec='#878679',lw=1,zorder=1)
    for i,j in pieza['celdas']:
        x,y=xy(i,j)
        ax.add_patch(plt.Rectangle((x,y-.5),.5,.5,fc='#e9b698',ec=rojo,lw=.65,alpha=.55,zorder=2))
    t=np.array([xy(i,j) for i,j in np.argwhere(cambio)])
    ax.scatter(*t.T,marker='x',s=28,c=rojo,lw=1.7,zorder=4)
    ax.scatter(rx,ry,marker='o',s=14,c=azul,edgecolor='white',lw=.5,zorder=5)
    ax.plot([3.07,8.35],[66.87]*2,lw=1.45,color=verde,ls='--',zorder=3)
    ax.text(1.11,68.12,'0583',ha='center',weight='bold',color=suave);ax.text(2.06,65.1,'0584',ha='center',weight='bold',color=suave)
    ax.text(6.6,66.98,'A',weight='bold',color=verde)
    ax.annotate('2,09 m',[5.151,66.67],xytext=[4.3,67.43],color=azul,size=10,weight='bold',ha='center',arrowprops=dict(arrowstyle='-',color=azul))
    ax.scatter([3.07],[66.87],s=22,color=tinta,zorder=6)
    ax.set_aspect('equal');ax.set_xlim(-.35,8.7);ax.set_ylim(64.25,69.55)
    ax=grafico(fig,[.546,.159,.394,.266],'04    Sección A   ·   Y = 66,87 m')
    x=np.arange(3.07,7.306,.005);p=np.c_[x,np.full(len(x),66.87)]
    a,b=tri(p,dem),tri(p,m)
    ax.fill_between(x,a,b,color=rojo,alpha=.12)
    ax.plot(x,a,color=rojo,lw=2.1,label='Referencia')
    ax.plot(x,b,color=verde,lw=2.6,label='Ensayo')
    t=(abs(ry-66.87)<=.23)&(rx<7.31)
    ax.scatter(rx[t],rz[t],c=azul,s=31,edgecolor='white',lw=.6,zorder=5,label='Clase 2   ± 23 cm')
    ax.annotate('',(3.12,a[0]),(3.12,b[0]),arrowprops=dict(arrowstyle='<->',color=tinta,lw=1.25))
    ax.text(3.35,77.06,'−95 cm',weight='bold',color=rojo,size=12)
    ax.text(3.35,76.94,'En la esquina',color=suave)
    ax.legend(loc='upper right',fontsize=9.8)
    ax.set_xlim(2.99,7.3);ax.set_ylim(76,77.39)
    fig.text(.05,.095,'El ajuste no mide la altura al pie de la pared. El eco de suelo más próximo a la esquina dista 2,09 m. La comprobación de campo sigue pendiente.',size=10.6,color=suave)
    guardar_fig(fig,'PieAzogue')

def barbacana():
    fig=lamina(2,'Barbacana   /   Qué se ve al fondo de la calle','Los rayos distinguen la pared en primer término, el pavimento, el talud y la cubierta de 0585. La vista corresponde al fotograma 1350.')
    a=captura(fig,[.05,.425,.465,.357],'Referencia1350',[0,915,567,0],'01    Cámara de juego   ·   PK 84,40 m')
    foco(a,[150,440],[167,289],'0537')
    foco(a,[650,178],[548,105],'Pavimento')
    a.add_patch(plt.Rectangle((707,58),118,94,fill=False,lw=1.6,ec=oro))
    a=captura(fig,[.54,.425,.41,.357],'Referencia1350',[690,845,164,74],'02    Encuentro del talud y la casa   ·   ampliación')
    for p,q,l in [([755,124],[721,113],'Talud'),([766,126],[746,150],'Piedra'),([774,100],[803,85],'Teja')]:foco(a,p,q,l)
    fig.text(.05,.392,'03    Perfiles transversales con pendientes locales mayores del 60 %',weight='bold',size=12)
    fig.text(.05,.363,'Entre la terraza y la salida del arco se analizaron 2.594 perfiles. Las alturas a ambos lados de los muros pueden pertenecer a niveles distintos.',size=10.5,color=suave)
    ax=fig.add_axes([.09,.176,.84,.132])
    for y,motivo in [(1,'Izquierda'),(-1,'Derecha')]:
        ax.axhline(y,color=hierro,lw=2)
        for t in datos('Banda'):
            if not t['lado'] or int(t['lado'])!=-y:continue
            u,v=float(t['pk0']),float(t['pk1'])
            mark=rojo if t['id']in ('B05','B06','B07','B08')else verde
            ax.plot([u,v],[y,y],color=mark,solid_capstyle='round',lw=7)
            if v==u:ax.scatter(u,y,s=49,c=mark,zorder=4)
    for k,y,name in [(70.5,-1,'Terraza'),(107,1,'Talud sur'),(129.9,1,'Talud norte'),(144.9,1,'0584'),(155,1,'Esquina'),(149,-1,'Bajada'),(169,-1,'Jamba'),(182,1,'Jardín')]:
        ax.text(k,y*1.41,name,size=9.2,ha='center',va='center',weight='bold',color=rojo if name=='Esquina'else tinta)
    ax.set_xlim(57,188);ax.set_ylim(-2.01,2.01);ax.set_yticks([-1,1],['Derecha','Izquierda']);ax.set_xticks(np.arange(60,188,10))
    ax.grid(axis='x',color=hierro,ls=':',lw=.8)
    ax.set_xlabel('Distancia siguiendo el eje del juego · m',labelpad=5)
    fig.text(.05,.097,'En rojo, los 25 perfiles que dejan de superar el umbral en la esquina. Los 222 restantes se conservan para inspección, sin rebajar el terreno.',size=10.6,color=suave)
    guardar_fig(fig,'Barbacana')

def alfonso():
    fig=lamina(3,'Alfonso VI   /   Los dos niveles junto al carro','En el lado derecho del Azogue, siete pares de retornos confirman el desnivel. La forma del enlace y el arranque de la puerta siguen abiertos.')
    a=captura(fig,[.05,.497,.427,.295],'Referencia2600',[751,1279,465,222],'01    El umbral oculto de 0556   ·   fotograma 2600')
    foco(a,[1100,330],[1026,276],'Cota alta')
    foco(a,[1140,395],[1071,421],'Cota baja')
    ax=grafico(fig,[.535,.503,.408,.298],'02    Franja próxima al portal   ·   Y = 78,54 m')
    x=np.linspace(7.5,11.3,350)
    ax.plot(x,tri(np.c_[x,np.full(len(x),78.54)],dem),color=suave,lw=2,label='Malla de 50 cm')
    ax.axvspan(9.151,9.916,color=rojo,alpha=.13)
    x,y,z,c=eco.T
    t=(c==2)&(abs(y-78.54)<.21)&(x>7.5)&(x<11.3)
    ax.scatter(x[t],z[t],color=azul,s=43,zorder=5,edgecolor='white',lw=.8,label='Clase 2   ± 21 cm')
    ax.set_xlim(7.5,11.3);ax.set_ylim(75.64,76.96)
    ax.text(9.54,76.86,'Sin eco',ha='center',color=rojo,weight='bold')
    ax.annotate('78,5 cm',(9.83,76.28),(10.32,76.44),color=rojo,weight='bold',arrowprops=dict(arrowstyle='-',color=rojo))
    ax.legend(loc='lower left',fontsize=9)
    ax=grafico(fig,[.09,.167,.378,.205],'03    Puerta   ·   cara exterior del recercado',equis='Distancia al extremo del frente · m')
    u,x,y,z,tr=np.loadtxt(D/'Umbral.csv',skiprows=1,delimiter=';').T
    ax.plot(u,z,color=verde,lw=2.1,label='Terreno del juego')
    ax.fill_between(u,z,75.48,alpha=.13,color=rojo)
    ax.axhline(75.48,color=rojo,ls='--',lw=2)
    ax.text(2.32,75.51,'Umbral provisional',color=rojo,weight='bold',ha='center',va='bottom',size=9)
    ax.set_xlim(u.min()-.015,u.max()+.015);ax.set_ylim(75.35,76.75)
    ax.legend(loc='upper right')
    fig.text(.535,.378,'04    Qué conviene medir',size=12,weight='bold')
    fig.text(.535,.327,'78–84 cm   /   entre dos bandas de suelo',color=verde,size=13,weight='bold')
    fig.text(.535,.281,'La separación horizontal es de 76 a 77 cm. En estas\nsecciones no hay ecos de suelo entre las dos bandas.',size=11,linespacing=1.5,color=suave)
    fig.text(.535,.222,'57 cm   /   sobre el centro del umbral',color=rojo,size=13,weight='bold')
    fig.text(.535,.173,'La vista de 2015 oculta el pie. Antes de modelar el acceso,\nhay que comprobar las jambas y el cambio de nivel.',size=11,linespacing=1.5,color=suave)
    fig.text(.05,.097,'Testigo independiente del ajuste en la esquina. El ensayo deja intactas la puerta y la topografía de la parte oriental.',size=10.6,color=suave)
    guardar_fig(fig,'Alfonso')
if __name__=='__main__':azogue();barbacana();alfonso()
