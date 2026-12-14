"""Planta georreferenciada y cuantificación de las pruebas, sin imágenes de fondo."""
from ramaje import *
import gzip
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
marfil='#F8F5EC';tinta='#202E2E';musgo='#687F53';lago='#0C6E72';piel='#BA582F';claro='#ABA798';arena='#E9E0C9'
def numero(v,dec=0):return ('%.*f'%(dec,v)).replace('.',',')
def ejecutar():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelcolor':tinta,'text.color':tinta,'xtick.color':tinta,'ytick.color':tinta})
    f=plt.figure(figsize=(14,8.48),facecolor=marfil)
    a=f.add_axes([.068,.194,.474,.63],facecolor='#F5F1E7')
    a.set_aspect('equal')
    f.text(.048,.931,'SEPÚLVEDA     /     EL PESO DEL AGUA                                            SUBIDA EL SALVADOR      ·      MARGEN DERECHO',weight='bold',size=10,color=lago)
    f.text(.048,.869,'El paso bajo las copas',family='DejaVu Serif',weight='bold',size=25)
    f.text(.579,.869,'Comprobación de la cámara',family='DejaVu Serif',weight='bold',size=18)
    R=leer(LAD/'Rayos.json')['0'];info=leer(LAD/'Validacion.json')
    V=leer(LAD/'Vistas.json');RAM=leer(LAD/'Ramaje.json')
    def masa(geom,color,borde):
        for g in (geom.geoms if hasattr(geom,'geoms')else[geom]):
            x,y=np.array(g.exterior.coords).T
            a.fill(x,y,color=color,ec=borde,lw=.85)
    masa(RUTA,arena,'#B3A581');masa(CASA,'#D6D0BE','#8E897A')
    masa(ALTILLO,'#AE9F85','#817660')
    # Cada punto es un centro de agrupación de la nube. El tamaño no se interpreta como diámetro de tronco.
    v=np.asarray(RAM['copas']);a.scatter(*v[:,:2].T,s=21,fc=musgo,lw=0,alpha=.25,zorder=2,rasterized=True)
    viejo=json.load(gzip.open(TMP/'Camaras_muro.json.gz'))
    nuevo=json.load(gzip.open(TMP/'Camaras_protegida.json.gz'))
    t=np.array(nuevo)
    p=t[(t[:,0]>=16)&(t[:,1]>14)]
    for i in np.unique(p[:,0]):
        q=p[p[:,0]==i]
        a.plot(*q[:,5:7].T,c=lago,lw=.55,alpha=.21,zorder=2,rasterized=True)
    x=t[t[:,0]==0]
    a.plot(*x[:,2:4].T,c=tinta,alpha=.86,lw=1.6,ls=(1,(4,2)),zorder=4)
    a.scatter(*np.unique(p[:,2:4],axis=0).T,c='#1B595E',s=9,zorder=5)
    for h in leer(LAD/'prismas_ladera.json'):
        x,y=np.array(h['puntos']).T
        a.fill(x,y,color=piel,ec='#8D432D',lw=.48,zorder=5)
    etiq=[(4.5,-4.),(1,-5.7),(-5.3,-4.75)]
    for v,(dx,dy)in zip(V,etiq):
        p=v['origen'][:2]
        a.scatter(*p,s=50,ec=marfil,c=tinta,zorder=6)
        a.annotate(v['id']+'   '+v['clave'],xy=p,xytext=(p[0]+dx,p[1]+dy),ha='center',va='center',fontsize=8.5,weight='bold',color=marfil,zorder=7,bbox=dict(facecolor=tinta,pad=3.15,edgecolor='none'),arrowprops=dict(arrowstyle='-',color=tinta,lw=.9))
    a.annotate('14,53 m en planta',xy=(-46.4,35.35),xytext=(-41.3,42.4),ha='center',size=9.7,weight='bold',color=piel,bbox=dict(facecolor=marfil,pad=1.8,edgecolor='none',alpha=.92),arrowprops=dict(arrowstyle='->',color=piel,lw=1.3,connectionstyle='arc3,rad=.15'),zorder=10)
    a.annotate('',xy=(-35.6,45.55),xytext=(-35.6,43.5),arrowprops=dict(arrowstyle='-|>',mutation_scale=12,color=tinta,lw=1.5))
    a.text(-35.6,45.65,'N',ha='center',va='bottom',weight='bold',size=9)
    a.plot([-41.5,-36.5],[26.8,26.8],lw=2.2,c=tinta)
    a.text(-39,27.15,'5 m',ha='center',weight='bold',size=9)
    a.set_xlim(-61.8,-34.2);a.set_ylim(25.3,46.6)
    a.set_xticks(np.arange(-60,-34,5));a.set_yticks(np.arange(27,47,5))
    a.xaxis.set_major_formatter(FuncFormatter(lambda n,_:str(int(n+437250))))
    a.yaxis.set_major_formatter(FuncFormatter(lambda n,_:str(int(n+4572050))))
    a.tick_params(labelsize=8,length=2.5,pad=4)
    for s in a.spines.values():s.set_color(claro)
    a.grid(ls=':',c=claro,lw=.55,alpha=.5)
    a.set_axisbelow(True)
    iconos=[Patch(fc=piel,label='Murete de ensayo'),Line2D([],[],c=tinta,ls='--',label='Marcha'),Line2D([],[],c=lago,label='Giros de lente'),Line2D([],[],c=musgo,marker='o',ms=5,lw=0,label='Copas')]
    a.legend(handles=iconos,loc='upper center',bbox_to_anchor=(.50,-.051),frameon=False,ncol=4,fontsize=8.75,handlelength=1.65,columnspacing=1.8)
    f.text(.071,.098,'ETRS89 / UTM 30N    ·    metros     /     El ascenso avanza hacia el noroeste.',size=9,color='#57574D')
    # Tabla de incidencia y desplazamiento. Los valores se leen de la batería real.
    xx=.579
    f.text(xx,.813,'56.242 fotogramas a 60 Hz en 16 marchas y 112 giros.',size=10.6)
    f.text(xx,.78,'Se conservó la misma trayectoria de Elvira en cada repetición.',size=9.9)
    def dato(x,y,valor,tam=10,**kw):f.text(x,y,valor,size=tam,**kw)
    dato(xx,.714,'Con murete y copas',9,weight='bold')
    for xx0,txt in [(.865,'Anterior'),(.947,'Ajustada')]:dato(xx0,.714,txt,9,weight='bold',ha='right')
    cuenta=lambda modo,k:sum(R['Camaras_'+modo+a]['total'][k] for a in ('','_adicional'))
    filas=[('Follaje entre lente y torso','foliage_ante_actor'),('Contacto a menos de 10 cm¹','cerca_lente'),('Cruce entre dos fotogramas','entre_fotogramas'),('Cuerpo visible durante el paseo','paseo'),('Salto máximo al girar en el sitio','giros_parada'),('Salto máximo al girar andando','giros_andando'),('Saltos de más de 50 cm al girar²','saltos')]
    for j,(rot,k)in enumerate(filas):
        y=.663-j*.050
        f.add_artist(Line2D([xx,.95],[y+.033,y+.033],transform=f.transFigure,lw=.55,c='#D6CEBB'))
        dato(xx,y,rot,9.3)
        for t,x,c in [('muro',.865,tinta),('protegida',.947,lago)]:
            h=info[t]['grupos']
            if k=='paseo':v=numero(100*h[k]['cuerpo_mostrado']/h[k]['cuadros'])+' %'
            elif k.startswith('giros'):v=numero(h[k]['paso'][-1],2)+' m'
            elif k=='saltos':v=str(sum(h[w]['mas_50_cm'] for w in ['giros_parada','giros_andando']))
            else:v=format(cuenta(t,k),',').replace(',','.')
            dato(x,y,v,10,weight='bold',ha='right',color=c)
    dato(xx,.302,'Coste de la cámara al girar sobre el sitio',11,weight='bold',color=lago)
    hs=info['protegida']['coste']['giro']
    dato(xx,.255,numero(hs['anterior']['tiempo_us'][0])+' → '+numero(hs['indice']['tiempo_us'][0])+' µs',17,weight='bold')
    dato(.716,.26,'Mediana al filtrar muros por cercanía.',9.5)
    dato(xx,.222,'Node 24.22.3  ·  AMD EPYC 9V74 compartido  ·  sin dibujar la escena.',8.8)
    dato(xx,.164,'¹ Seis sondas de 10 cm desde la lente, con la máscara de las hojas.',8.45)
    dato(xx,.132,'² Conteo de transiciones consecutivas en giros, no de sesiones.',8.45)
    dato(xx,.1,'La cámara puede pasar al hombro durante los giros extremos.',8.45)
    f.text(.048,.052,'Alineación provisional por LiDAR PNOA de 2025 y 2018. CC BY 4.0 scne.es, © Junta de Castilla y León · ITACyL. Catastro y © colaboradores de OpenStreetMap. Pendiente de comprobación en calle.',size=8.25,color='#56574E')
    f.savefig(SALIDA/'Plano_camara.png',dpi=115)
    f.savefig(SALIDA/'Plano_camara.pdf',dpi=156,metadata={'Title':'Subida El Salvador · El paso bajo las copas'})
if __name__=='__main__':ejecutar()
