"""Dos perfiles de referencia, sin reproducir fotos de terceros."""
from plano import *
import matplotlib as mpl
from matplotlib.lines import Line2D
from perfil import cara,niveles,abscisas,fin,s0,banda,alto
mar='#264952';ocre='#974422';gris='#48545a';papel='#f8f6ee';ver='#007361'
mpl.rcParams.update({'font.family':'DejaVu Sans','axes.edgecolor':'#adb8b4','axes.labelcolor':gris,'xtick.color':gris,'ytick.color':gris,'axes.axisbelow':True})
def titulo(fig,titulo,bajada,x=0.058):
    fig.text(x,.945,titulo,fontsize=21,weight='bold',color=mar)
    fig.text(x,.904,bajada,fontsize=11,color=gris)
def creditos(fig,x=.058):
    fig.text(x,.029,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es   •   IGN y © Junta de Castilla y León · ITACyL   •   www.jcyl.es',size=8.9,color=gris)
def lamina():
    fig=plt.figure(figsize=(14.6,8.7),facecolor=papel)
    titulo(fig,'Santos Justo y Pastor    /    Dos niveles junto al jardín','El zócalo es una hipótesis. El vuelo registra una franja estrecha por encima de la calle y otra más alta, confundida con la copa.')
    grid=fig.add_gridspec(2,1,left=.079,right=.963,top=.831,bottom=.189,hspace=.11,height_ratios=[2.8,1])
    a=fig.add_subplot(grid[0]);b=fig.add_subplot(grid[1],sharex=a)
    a.tick_params(labelbottom=False)
    for ax in (a,b):
        ax.grid(alpha=.28)
        ax.axvspan(fin,19.28,color='#d9ded9',alpha=.59)
        ax.axvline(fin,color=gris,ls=(0,(3,3)))
    tags=[]
    for k,color,label in [(2,'#15749a','2 · suelo'),(3,'#e69f00','3 · baja'),(4,ocre,'4 · media'),(5,'#68926f','5 · alta')]:
        h=(c==k)&(abs(d)<.45)&(s>0)&(s<19.28)&(z<84.2)
        tags.append(a.scatter(s[h],z[h],color=color,s=15,label=label,alpha=.86))
        b.scatter(s[h],d[h],color=color,s=13)
    j=np.linspace(0,19.28,400)
    tags+=a.plot(j,tri(estacion(j,0),dem),c=mar,lw=1.55,label='Rasante')
    tags+=a.plot([s0,abscisas[1],fin],niveles,c=ver,lw=2.5,label='Ensayo de zócalo')
    a.scatter(s[banda],z[banda],s=57,facecolors='none',edgecolors='#161f25',lw=.8,zorder=5)
    b.scatter(s[banda],d[banda],s=47,facecolors='none',edgecolors='#161f25',lw=.8,zorder=5)
    a.set_ylabel('Altura sobre 900 m  ·  m')
    b.set_ylabel('Distancia a linde  ·  m')
    b.set_xlabel('Recorrido hacia el Museo desde el primer quiebro del linde  ·  m')
    b.set_xticks(np.arange(0,20,1))
    a.set_xlim(-.43,19.28);a.set_ylim(78.76,84.18)
    b.set_ylim(-.51,.51)
    b.axhline(0,ls=(0,(3,3)),lw=.9,c=gris)
    b.plot([s0,abscisas[1],fin],[.20,.13,.13],c=ver,lw=1.7)
    a.text(13.70,81.18,'5,85 m sin continuidad\nprobada en esta franja',weight='bold',color=mar)
    a.legend(handles=tags,loc='lower center',bbox_to_anchor=(.5,1),ncol=6,frameon=False)
    fig.text(.058,.097,'Los círculos señalan 27 pulsos entre 980,875 y 981,123 m. Quince vuelven a tocar el suelo. El ensayo preserva todos esos apoyos.',size=10.3,color=mar)
    fig.text(.058,.062,'La clasificación automática puede confundir vegetación y fábrica. Linde parcial derivado de DGC INSPIRE CP. Sin carácter oficial.',size=9.4,color=gris)
    creditos(fig)
    fig.savefig(T/'Hipotesis.png',dpi=110);plt.close(fig)
def jamba():
    fig=plt.figure(figsize=(14.5,9.0),facecolor=papel)
    titulo(fig,'Puerta del Azogue    /    El pie de la jamba','Mismo paso, iluminación y cámara en el juego. Dos lecturas de suelo que sobresalían ahora dejan ver la fábrica del arco.')
    grid=fig.add_gridspec(2,2,left=.067,right=.964,top=.844,bottom=.187,wspace=.075,hspace=.32,height_ratios=[1.10,.83])
    for l,(image,label)in enumerate([('AL5580','A   ·   Interpolación anterior'),('AM5580','B   ·   Borde de ensayo y alcance del adoquín')]):
        q=fig.add_subplot(grid[0,l])
        q.imshow(np.array(Image.open(T/(image+'.jpg'))),interpolation='nearest')
        q.set_xlim(218,495);q.set_ylim(433,290);q.axis('off')
        q.set_title(label,loc='left',fontsize=12,color=mar,weight='bold',pad=9)
        for i,(x,y)in enumerate([(297,375),(355,320)]):
            q.scatter(x,y,s=227,facecolors='none',edgecolors='#fff2af',lw=1.4)
            q.annotate(str(i+1),(x,y),xytext=(-22,-3),textcoords='offset points',color='#fff2af',size=11,weight='bold')
    data=np.loadtxt(D/'Seccion.csv',delimiter=';',skiprows=1)
    q=fig.add_subplot(grid[1,:]);q.grid(alpha=.25)
    q.fill_between(data[:,0],data[:,3]+900,data[:,4]+900,color='#c46b4a',alpha=.19)
    q.plot(data[:,0],data[:,3]+900,lw=2.2,color=ocre,label='Jamba anterior')
    q.plot(data[:,0],data[:,4]+900,lw=2.2,color=ver,label='Jamba de ensayo')
    q.plot(data[:,0],data[:,5]+900,lw=1.8,color=mar,label='Borde físico intacto',ls=(0,(4,2)))
    q.set_ylim(977.28,978.21);q.set_xlim(0,data[-1,0])
    q.set_ylabel('Cota  ·  m')
    q.set_xlabel('Desde la boca del arco hacia el Museo, junto a la cara izquierda  ·  m')
    q.legend(loc='upper left',ncol=3,frameon=False)
    fig.text(.058,.087,'Frente visible corregido ≈ 1 m²     •     24 vértices de unión     •     9 nudos interpolados     •     116.261 cotas del paso sin cambios',size=10.4,color=mar)
    fig.text(.058,.057,'Juego web, paso 5.580 de 60 Hz, 93,00 s. Hipótesis geométrica. La bóveda oculta el suelo al vuelo. DGC INSPIRE, elaboración propia sin carácter oficial.',size=9.2,color=gris)
    creditos(fig)
    fig.savefig(T/'Jamba.png',dpi=108);plt.close(fig)
if __name__=='__main__':lamina();jamba()
