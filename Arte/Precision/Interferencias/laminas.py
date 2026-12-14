"""Láminas de contraste de la Subida y el Trigo. No modifica la ortofoto ni el juego."""
from examinar import D,leer,v,dom,ejes,sha,SUELO,PIE,PIE_A
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon
import shapely as sh
import csv
meta=leer(D/'Control.json')
assert sha(SUELO)==meta['sha256_suelo']
papel='#fbf8f0'; tinta='#202e36'; verde='#00695e'; arcilla='#aa431f'; azul='#485486'
linea='#d5cec2'
plt.rcParams.update({'text.color':tinta,'font.family':'DejaVu Sans','axes.labelcolor':tinta,'xtick.color':tinta,'ytick.color':tinta})
x,y,z,c,ext=np.loadtxt(D/'Observaciones.csv',delimiter=';',skiprows=1).T
def filas(n):
    with (D/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=';'))
def iniciar(titulo,sub):
    fig=plt.figure(figsize=(16,9.5),facecolor=papel)
    fig.text(.05,.936,'SEPÚLVEDA    /    CONTROL DE CONTACTOS                                   '+sub,size=11,weight='bold',color=verde)
    fig.text(.048,.878,titulo,size=26,weight='bold',fontfamily='DejaVu Serif')
    return fig
def remate(fig):
    fig.text(.05,.054,'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es    ·    © Junta de Castilla y León / ITACyL    ·    Cartografía gratuita en www.jcyl.es',size=8.5)
    fig.text(.05,.034,'Dirección General del Catastro, INSPIRE Buildings    ·    Eje © OpenStreetMap contributors, ODbL 1.0    ·    Origen local E 437250 N 4572050, cota 900 m, ETRS89 huso 30.',size=8.5)
def paño(fig,bbox):
    ax=fig.add_axes(bbox,facecolor=papel)
    ax.spines[['left','top','right']].set_visible(False)
    ax.tick_params(length=0,pad=6,labelsize=9.7)
    ax.grid(axis='both',color=linea,lw=.55)
    ax.set_axisbelow(True)
    ax.ticklabel_format(useOffset=False)
    return ax
def planta(ax,xmin,xmax,ymin,ymax):
    ax.set(xlim=(xmin,xmax),ylim=(ymin,ymax))
    ax.set_aspect('equal')
    ax.set_xlabel('Este local (m)')
    ax.set_ylabel('Norte local (m)')
    reg=sh.box(xmin,ymin,xmax,ymax)
    for pol in v:
        if not pol.intersects(reg):continue
        ax.add_patch(Polygon(pol.exterior.coords,facecolor='#e5ded2',edgecolor='#aba294',lw=.8))
def alcance():
    fig=iniciar('Dónde falta suelo observado junto a las fachadas','PNOA   13 SEP 2025   /   CLASE 2')
    fig.legend([Line2D([],[],c=verde,lw=0,marker='o',ms=5),Line2D([],[],c=arcilla,lw=0,marker='s',ms=6),
        Line2D([],[],c=azul,lw=1.5,ls='--'),Line2D([],[],c=tinta,lw=1)],
        ['Suelo exterior a huellas','A más de 1,50 m de suelo observado','Eje OSM','Límite del estudio'],
        bbox_to_anchor=(.04,.82),loc='center left',ncols=4,frameon=False,columnspacing=2,fontsize=11)
    regiones=[
        ('Subida',[.066,.314,.493,.438],(-64,26,-3,46),[(.5,8),(6,4),(10,2.4),(1,7)]),
        ('Trigo',[.622,.314,.334,.47],(5,43,-52,-27),[(3,2)])]
    for nombre,bbox,limites,desplazar in regiones:
        ax=paño(fig,bbox)
        planta(ax,*limites)
        reg=dom[nombre]
        ax.plot(*np.array(ejes[nombre].coords).T,lw=1.35,c=azul,ls='--',zorder=4)
        for pol in sh.get_parts(reg):
            ax.plot(*np.array(pol.exterior.coords).T,c=tinta,lw=.84)
            for anillo in pol.interiors:ax.plot(*np.array(anillo.coords).T,c=tinta,lw=.6)
        en=(ext==1)&sh.contains_xy(reg,x,y)
        ax.scatter(x[en],y[en],c=verde,s=4 if nombre=='Subida' else 6,lw=0)
        sin=np.loadtxt(D/(nombre+'_sin_apoyo.csv'),delimiter=';',skiprows=1)
        ax.scatter(*sin[:,:2].T,c=arcilla,s=.65 if nombre=='Subida' else 1.55,marker='s',lw=0)
        for i,k in enumerate([i for i in filas('Lagunas.csv') if i['zona']==nombre]):
            px,py=float(k['x']),float(k['y'])
            dx,dy=desplazar[i]
            ax.annotate(nombre[0]+str(i+1),(px,py),xytext=(px+dx,py+dy),ha='center',va='center',
              bbox=dict(boxstyle='circle,pad=.24',facecolor=arcilla,edgecolor=papel),color=papel,size=9.5,weight='bold',
              arrowprops=dict(arrowstyle='-',lw=1,color=arcilla),zorder=8)
        if nombre=='Subida':
            ax.annotate('Parte_0530',(-4.16,19.84),xytext=(6,26),size=10,ha='center',weight='bold',
                arrowprops=dict(arrowstyle='->',lw=1.1,color=tinta),bbox=dict(facecolor=papel,pad=2,edgecolor='none'))
            ax.text(-60,31.8,'Fin',size=10,weight='bold',color=azul)
            ax.text(23.1,4.35,'Inicio',size=10,weight='bold',color=azul,ha='center')
        else:
            ax.text(30,-27.9,'Parte_0542',size=10,weight='bold',ha='center')
            ax.text(35.9,-48.9,'Parte_0551',size=10,weight='bold',ha='center')
            ax.text(16.7,-36,'Cárcel',size=10,rotation=43,ha='center',va='center')
    fig.text(.05,.773,'01    Subida El Salvador',size=13,weight='bold')
    fig.text(.619,.773,'02    Plaza del Trigo',size=13,weight='bold')
    fig.text(.05,.238,'5,41 m²    /    Subida',size=15,color=verde,weight='bold')
    fig.text(.05,.17,'La mayor laguna está junto a Parte_0531. En un radio de 1,50 m\nse registran 43 retornos clasificados como vegetación.',size=11,linespacing=1.5)
    fig.text(.619,.238,'5,47 m²    /    Trigo',size=15,color=verde,weight='bold')
    fig.text(.619,.17,'A la salida de la plaza faltan retornos de suelo.\nLa distancia al más cercano llega a 2,99 m.',size=11,linespacing=1.5)
    fig.text(.05,.108,'Áreas aproximadas en una retícula de 10 cm. Se excluyeron los edificios, el mobiliario modelado del Trigo y la franja ya estudiada de la cárcel.',size=10)
    remate(fig)
    fig.savefig(D/'Apoyo.png',dpi=135)
def frente():
    fig=iniciar('La muesca junto a Parte_0530','MALLA REGULAR    /    ANTES DEL AJUSTE')
    a=paño(fig,[.07,.277,.344,.47])
    b=paño(fig,[.507,.277,.44,.47])
    planta(a,-6.8,-1.0,16.9,21.5)
    an=np.array(v[530].exterior.coords)
    a.plot(*an[:2].T,c=arcilla,lw=1.7)
    tang=an[1]-an[0]
    normal=np.array([-tang[1],tang[0]])/np.linalg.norm(tang)
    a.plot(*(an[:2]+normal*.5).T,c=verde,lw=1.8)
    bajo=(c==2)&(z<92.5)
    alto=(c==2)&(z>=92.5)
    a.scatter(x[bajo],y[bajo],c=azul,s=31,lw=.45,edgecolor=papel)
    a.scatter(x[alto],y[alto],c=verde,s=27,lw=.45,edgecolor=papel)
    a.text(-2.87,17.74,'●   991,32 a 991,53 m',size=9.7,color=azul)
    a.text(-2.87,17.46,'●   993,26 a 994,09 m',size=9.7,color=verde)
    a.scatter([-4],[20],marker='D',s=55,edgecolor=papel,c=arcilla,zorder=4)
    a.annotate('Nodo interior',(-4,20),xytext=(-2.7,19.2),arrowprops=dict(arrowstyle='->',color=arcilla),size=10,color=arcilla)
    a.annotate('991,40 m',(-3.816,20.49),xytext=(-2.62,21.12),arrowprops=dict(arrowstyle='->',color=azul),size=10,color=azul)
    a.annotate('993,85 m',(-4.604,19.609),xytext=(-6.66,19.15),arrowprops=dict(arrowstyle='->',color=verde),
        size=10,color=verde,bbox=dict(facecolor=papel,pad=2,edgecolor='none'))
    a.text(-2.87,18.16,'Parte_0530',size=11,weight='bold')
    d=np.loadtxt(D/'Contacto_0530.csv',delimiter=';',skiprows=1)
    for j,k,name,ls in [(3,arcilla,'Sobre fachada','-'),(6,azul,'A 27,5 cm','--'),(7,verde,'A 50 cm','-')]:
        b.plot(d[:,0],d[:,j],lw=2,c=k,label=name,ls=ls)
    b.set(xlim=(0,5.25),ylim=(992.65,994.10),xlabel='Distancia desde el extremo sur de esta fachada (m)',ylabel='Cota de la malla (m)')
    b.set_xticks(np.arange(0,5.25,.5))
    b.xaxis.set_major_formatter(lambda x,_:f'{x:.1f}'.replace('.',','))
    b.yaxis.set_major_formatter(lambda x,_:f'{x:.1f}'.replace('.',','))
    b.legend(loc='lower left',frameon=False,fontsize=11)
    b.annotate('',xy=(4.70,993.81),xytext=(4.70,992.81),arrowprops=dict(arrowstyle='<->',color=tinta,lw=1.5))
    b.annotate('1,006 m',xy=(4.70,993.18),xytext=(3.25,993.14),arrowprops=dict(arrowstyle='-',color=tinta),weight='bold',size=11)
    fig.text(.05,.792,'01    Retornos de suelo a ambos lados de la esquina',size=12.4,weight='bold')
    fig.text(.485,.792,'02    Tres perfiles de la misma malla',size=12.4,weight='bold')
    fig.text(.05,.179,'El nodo situado 21,65 cm dentro de la huella interviene en triángulos con dos retornos bajos de clase suelo. Al exterior aparecen cotas unos 2,4 m más altas.',size=11)
    fig.text(.05,.133,'La malla interpola entre ambas alturas. Para conocer el encuentro hacen falta perfiles de campo a los dos lados de la esquina. La prueba conserva la referencia inicial.',size=10.4)
    remate(fig)
    fig.savefig(D/'Contacto_0530.png',dpi=135)
def comparar():
    datos=leer(D/'Prueba_web.json')
    cp=leer(D.parents[1]/'Subida'/'contraste_0530.json')['parcelas']['cadena_colindante']
    integrado=leer(D/'Control_integrado.json')
    assert datos['sha256'][PIE.name]==integrado['sha256_pie0530']==sha(PIE)
    fig=iniciar('Qué cambia junto a la fachada 0530','SUBIDA EL SALVADOR   /   ENSAYOS A Y B')
    fig.text(.05,.817,'01    Cota del terreno al pie de F0530-00-000',size=13,weight='bold')
    fig.text(.57,.817,'02    Los primeros 2,20 m de la linde',size=13,weight='bold')
    a=paño(fig,[.092,.344,.414,.42])
    b=paño(fig,[.592,.344,.343,.42])
    for sufijo,color,titulo in [('',arcilla,'Malla de 50 cm'),('_integrado',verde,'B integrado')]:
        d=np.loadtxt(D/('Contacto_0530'+sufijo+'.csv'),delimiter=';',skiprows=1)
        a.plot(d[:,0],d[:,3],lw=2.3,c=color,label=titulo)
        a.plot(d[:,0],d[:,7],lw=1.6,c=color,ls='--')
    a.set(xlim=(3.0,5.25),ylim=(992.66,994.03),xlabel='Distancia desde el extremo sur de la fachada (m)',ylabel='Cota del terreno (m)')
    a.legend(loc='lower left',frameon=False,fontsize=11)
    a.annotate('',(4.70,993.8109),(4.70,992.8082),arrowprops=dict(arrowstyle='<->',color=tinta,lw=1.4))
    a.annotate('+1,003 m en la fachada',xy=(4.70,993.24),xytext=(3.39,993.19),arrowprops=dict(arrowstyle='-',color=tinta),weight='bold',size=11)
    a.text(3.045,993.95,'Trazo continuo en fachada   /   Discontinuo a 50 cm',size=10)
    planta(b,-6.61,-2.62,19.3,22.26)
    i,j=np.array(leer(PIE)['celdas']).T
    x=j/2-152.5
    y=152.5-i/2
    corte=sh.union_all(sh.box(x,y-.5,x+.5,y))
    iz=sh.intersection(corte,sh.LineString([(-7,19.73),(0,19.73)])).bounds[0]
    b.add_patch(Polygon(corte.exterior.coords,facecolor=verde,alpha=.09,lw=0))
    b.plot(*np.array(corte.exterior.coords).T,color=verde,lw=1.1,ls='--')
    o=np.asarray(cp[1])
    vdir=np.asarray(cp[2])-o
    t=vdir/np.linalg.norm(vdir)
    n=np.array([-t[1],t[0]])
    b.plot(*np.array([o,o+t*2.35]).T,color=azul,lw=1.5)
    b.text(-3.87,19.89,'Parte_0530',weight='bold',size=10)
    b.text(-4.06,21.05,'Linde',size=10,color=azul)
    b.annotate('',xy=o+t*.68,xytext=(-4.09,21.09),arrowprops=dict(arrowstyle='-',lw=1.1,color=azul))
    ensayos=datos['antecedente']['control_linde'][1]['pruebas']
    for e in ensayos:
        if e['modo']=='marcha' or e['sentido']==-1:continue
        trayectoria=np.array([o+t*q+n*e['distancia_m'] for q in [.45,2.2]])
        b.plot(*trayectoria.T,lw=.6,c=tinta,alpha=.5)
    xy=np.array([e['freno']['xy'] for e in ensayos if e['freno']])
    if len(xy):b.scatter(*xy.T,c=arcilla,s=31,zorder=5,edgecolor=papel,lw=.45)
    b.text(-3.79,22.035,'●  Bloqueo en A' if len(xy) else 'Carreras completas',size=10,weight='bold',color=arcilla if len(xy) else verde)
    b.text(-6.48,19.45,'B integrado',size=10,weight='bold',color=verde)
    b.annotate('',xy=(iz,19.73),xytext=(-5.82,19.54),arrowprops=dict(arrowstyle='-',lw=1.1,color=verde))
    for p in (a,b):
        for eje in (p.xaxis,p.yaxis):eje.set_major_formatter(lambda x,_:f'{x:.2f}'.replace('.',','))
    fig.text(.05,.222,'Fachada    /    De 7 a 0 bloqueos en 14 carreras',size=13.3,color=verde,weight='bold')
    fig.text(.05,.164,'Se probaron siete distancias a la fachada en ambos sentidos.\nEl cambio de cota en medio metro pasa de 100,6 a 3,8 cm en d = 4,70 m.',size=10.6,linespacing=1.5)
    prev=datos['referencia']['control_linde'][1]['bloqueos']['carrera']
    actual=datos['control_linde'][1]['bloqueos']['carrera']
    fig.text(.57,.222,f'Linde    /    De {prev} a {actual} bloqueos en 20 carreras',size=13.3,color=verde,weight='bold')
    fig.text(.57,.164,'El primer ensayo A aún dejaba 13 bloqueos en carrera.\nEl ensayo B completa todos estos pasos a pie y en carrera.',size=10.6,linespacing=1.5)
    fig.text(.05,.104,'Control de simulación a 60 Hz. La línea de parcela orienta el ensayo. La posición real del muro y el ancho transitable siguen pendientes de medición.',size=10)
    remate(fig)
    fig.savefig(D/'Comparacion_0530.png',dpi=135)
def linde():
    datos=leer(D/'Prueba_web.json')
    cp=np.array(leer(D.parents[1]/'Subida'/'contraste_0530.json')['parcelas']['cadena_colindante'][1:])
    fig=iniciar('Movimiento junto a la linde y límite del ensayo','SUBIDA EL SALVADOR    /    PRUEBA DE MOVIMIENTO')
    fig.text(.05,.817,'01    Las dos superficies ensayadas',size=13,weight='bold')
    fig.text(.544,.817,'02    Límite del recorrido tras el giro',size=13,weight='bold')
    a=paño(fig,[.052,.318,.43,.456])
    b=paño(fig,[.571,.318,.385,.456])
    planta(a,-13.75,.65,18,30.2)
    planta(b,-10.65,-8.13,27.34,29.24)
    ap=np.loadtxt(D/'Apoyos_0530.csv',delimiter=';',skiprows=1)
    g=datos['diagnostico_giro']
    par=g['segundo_tramo'][1]
    recta=g['recta_hasta_950']
    for ax in (a,b):
        for pie,color in [(PIE,verde),(PIE_A,azul)]:
            i,j=np.array(leer(pie)['celdas']).T
            x=j/2-152.5
            y=152.5-i/2
            cont=sh.union_all(sh.box(x,y-.5,x+.5,y)).exterior.coords
            ax.add_patch(Polygon(cont,facecolor=color,lw=0,alpha=.12))
            ax.plot(*np.array(cont).T,color=color,lw=1.15)
        ax.plot(*cp.T,c=tinta,ls='--',lw=1.4)
        ax.scatter(*ap[:,:2].T,s=14 if ax==a else 30,c=verde,lw=.5,edgecolor=papel,zorder=3)
        for q,forma,color in [(recta,'o',arcilla),(par,'D',azul)]:
            xy=np.array([p['freno']['xy'] for p in q['pruebas'] if p['freno'] and p['modo']=='marcha'])
            ax.scatter(*xy.T,s=16 if ax==a else 40,c=color,marker=forma,lw=.65,edgecolor=papel,zorder=4)
        for eje in (ax.xaxis,ax.yaxis):
            eje.set_major_formatter(lambda x,_:f'{x:.1f}'.replace('.',','))
    b.yaxis.set_major_formatter(lambda x,_:f'{x:.2f}'.replace('.',','))
    a.plot(*np.array(ejes['Subida'].coords).T,c=azul,lw=1.2,ls='-.')
    a.text(-13.42,19.2,'Eje OSM',color=azul,fontsize=10)
    a.annotate('',xy=(-11.25,22.0),xytext=(-12.55,19.60),arrowprops=dict(arrowstyle='->',lw=.8,color=azul))
    a.annotate('Giro de parcela',xy=cp[1],xytext=(-5.8,28.5),size=10,weight='bold',arrowprops=dict(arrowstyle='-',lw=1,color=tinta))
    a.text(-3.52,20.80,'A',size=13,color=azul,weight='bold')
    a.text(-7.12,26.01,'B',size=13,color=verde,weight='bold')
    a.text(-3.62,19.69,'Parte_0530',size=10,weight='bold')
    a.text(-5.4,29.43,'●   Apoyos LiDAR',size=10.4,color=verde,weight='bold')
    b.text(-10.56,29.076,'●   Rumbo inicial',size=10.2,color=arcilla,weight='bold')
    b.text(-9.05,29.076,'◆   Segundo tramo',size=10.2,color=azul,weight='bold')
    b.text(-9.44,27.52,'Lado de la calle',color=verde,size=11,weight='bold')
    b.annotate('Linde',xy=(-8.61,28.075),xytext=(-8.55,28.36),size=10,arrowprops=dict(arrowstyle='-',lw=1,color=tinta))
    fig.text(.05,.211,'A    25 celdas y 15 apoyos      /      B    104 celdas y 55 apoyos',size=12.8,color=verde,weight='bold')
    fig.text(.05,.157,'El ensayo B utiliza 26 m² de terreno. Los dos niveles siguen\nlas observaciones del vuelo. El eje de la subida queda fuera del recorte.',size=10.6,linespacing=1.5)
    fig.text(.544,.211,'Elvira se detiene a unos 6 m del eje de la calle',size=12.8,color=arcilla,weight='bold')
    fig.text(.544,.157,'El mapa señala los bloqueos a pie al prolongar el rumbo inicial\nhasta 9,50 m y al seguir el segundo tramo de la parcela hasta 3 m.',size=10.6,linespacing=1.5)
    fig.text(.05,.102,'Los controles de movimiento son ensayos del juego. La linde catastral y las trayectorias paralelas no acreditan el paso público.',size=10)
    remate(fig)
    fig.savefig(D/'Linde_0530.png',dpi=135)
if __name__=='__main__':
    alcance()
    frente()
    comparar()
    linde()
