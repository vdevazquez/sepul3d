"""Láminas de contraste de la Subida y el Trigo. No modifica la ortofoto ni el juego."""
from examinar import D,leer,v,dom,ejes,sha,SUELO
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
    fig=iniciar('La muesca junto a Parte_0530','SUBIDA EL SALVADOR    /    F0530-00-000')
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
    fig.text(.05,.133,'La malla interpola entre ambas alturas. Para conocer el encuentro hacen falta perfiles de campo a los dos lados de la esquina. La prueba conserva el terreno intacto.',size=10.4)
    remate(fig)
    fig.savefig(D/'Contacto_0530.png',dpi=135)
if __name__=='__main__':
    alcance()
    frente()
