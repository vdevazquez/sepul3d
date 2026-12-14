"""Lámina y secciones numéricas del control local, a partir de las salidas comprobadas."""
from terreno import D,P,B,read,sha,c2,c3,x,y,z,regular,alturas
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
from matplotlib.patches import Polygon
from matplotlib import patheffects as pe
from shapely import union_all
from shapely.geometry import Polygon as Poligono
m=read('Motor.json');ctrl=read('Control.json');pie=read('Pie0817.json')
assert m['integrado'] and m['huellas']['Pie0817.json']==ctrl['sha256_malla']==sha('Pie0817.json')
with (D/'Paso.csv').open() as f:pasos=list(csv.DictReader(f,delimiter=';'))
def track(variante,actor):
 q=[v for v in pasos if v['variante']==variante and v['actor']==actor and int(v['paso'])<5300]
 return np.array([[float(v[k]) for k in ('x','y','pk','z','pendiente','en_recorte')] for v in q])
vieja=track('antes','traza');nueva=track('ensayo','peaton0');media=track('ensayo','traza')
v=np.array(pie['vertices']);previo='#AF4927';hoy='#066B5E';tinta='#172F36';gris='#52666D';papel='#FAFAF7';azul='#2067A9';ocre='#AC7A09';guia='#DBDFDA'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.labelcolor':gris,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#A6B4AE','xtick.color':gris,'ytick.color':gris,'text.color':tinta,'axes.titlesize':13,'axes.titleweight':'bold','font.size':10.2,
    'axes.titlelocation':'left','axes.titlepad':11,'axes.facecolor':papel,'axes.formatter.useoffset':False,'axes.axisbelow':True})
fig=plt.figure(figsize=(15.4,10.8),dpi=140,facecolor=papel)
def texto(u,w,s,**kwargs):fig.text(u,w,s,transform=fig.transFigure,**kwargs)
def numero(n):return ('%g'%n).replace('.',',').replace('-','−')
fmt=FuncFormatter(lambda x,pos:numero(x))
def eje(ax):
 ax.xaxis.set_major_formatter(fmt);ax.yaxis.set_major_formatter(fmt)
 ax.grid(color=guia,linewidth=.7,alpha=.86)
def trazo(c,l,label,**kw):return Line2D([],[],color=c,lw=l,label=label,**kw)
def punto(c,s,label):return Line2D([],[],marker=s,ls='none',mfc=c,mec='white',ms=8,label=label)
def clave(h):return ('%.1f'%(100*h)).replace('.',',')+' %'
texto(.044,.95,'BARBACANA  2     /     CONTROL DE RASANTE                                  14  DIC  2026',color=hoy,fontweight='bold',fontsize=10)
texto(.044,.897,'Dos niveles junto al pie de la terraza',fontweight='bold',fontsize=26)
texto(.044,.86,'El paseo se mantiene al oeste. La forma del enlace al sur del murete aún requiere medición en calle.',color=gris,fontsize=13.1)
fig.add_artist(Line2D([.044,.957],[.836,.836],transform=fig.transFigure,color='#AEBDB7',lw=.8))
pl=fig.add_axes([.055,.186,.305,.574]);eje(pl)
pl.set_xlim(48.45,52.4);pl.set_ylim(-2.8,4.35);pl.set_aspect('equal')
pl.set_title('Planta y sentido del paseo')
pl.set_xlabel('X local · m');pl.set_ylabel('Y local · m')
pl.xaxis.set_major_locator(MultipleLocator(1))
pl.yaxis.set_major_locator(MultipleLocator(1))
pl.add_patch(Polygon(v[ctrl['contorno'],:2],closed=True,facecolor='#DDEDE6',edgecolor='#64978F',lw=1,alpha=.60))
pl.add_patch(Polygon(np.concatenate((v[ctrl['bajo'],:2],v[ctrl['alto'][::-1],:2])),closed=True,color='#E4D9C2',lw=.1,alpha=.8))
pol=union_all([Poligono(p['puntos']) for p in B])
pl.add_patch(Polygon(np.asarray(pol.exterior.coords),facecolor='#BFC7C6',edgecolor='#778789',lw=1.1))
pl.text(51.5,3.54,'Terraza\nde ensayo',ha='center',va='center',color=tinta,fontsize=10,fontweight='bold')
for q,row in [(c2,azul),(c3,ocre)]:
 sel=q&(x>48.5)&(x<52.39)&(y>-2.79)&(y<4.3)
 pl.scatter(x[sel],y[sel],s=22 if row==azul else 35,c=row,marker='o' if row==azul else 'D',edgecolors='white',lw=.65,zorder=3,alpha=.86)
for tr,co in [(vieja,previo),(nueva,hoy)]:
 pl.plot(*tr[:,:2].T,color=co,lw=2.4,zorder=6,path_effects=[pe.Stroke(linewidth=4,foreground=papel),pe.Normal()])
 i=np.argmin(abs(tr[:,1]-(-1.5 if co==previo else -1.02)))
 pl.annotate('',tr[i+9,:2],tr[i,:2],arrowprops=dict(arrowstyle='-|>',mutation_scale=15,lw=2,color=co),zorder=8)
for yp,tag in [(.33,'A'),(-1.095,'B')]:
 pl.axhline(yp,color=gris,linewidth=1,zorder=4,ls=(0,(4,4)))
 pl.text(48.56,yp,tag,color='white',va='center',ha='center',zorder=8,fontsize=9,fontweight='bold',bbox=dict(boxstyle='circle,pad=.25',fc=tinta,ec='none'))
pl.scatter([50.27],[.33],s=78,color=previo,ec=papel,lw=1.1,zorder=8)
pl.annotate('PK 70,97',xy=(50.27,.33),xytext=(48.68,1.10),color=previo,weight='bold',fontsize=10,
            arrowprops=dict(arrowstyle='-',lw=1.3,color=previo),bbox=dict(facecolor=papel,alpha=.91,edgecolor='none',pad=2.3),zorder=9)
pl.annotate('N',(48.79,4.1),(48.79,3.44),va='center',ha='center',fontweight='bold',color=gris,arrowprops=dict(arrowstyle='-|>',lw=1,color=gris),bbox=dict(facecolor=papel,edgecolor='none',pad=3))
fig.legend(handles=[trazo(previo,2.4,'Paseo anterior'),trazo(hoy,2.4,'Paseo actual'),punto(azul,'o','Suelo · clase 2'),punto(ocre,'D','Clase 3')],loc='center',bbox_to_anchor=(.207,.11),ncol=2,frameon=False,handlelength=1.9,columnspacing=1.25,fontsize=10)
ax1=fig.add_axes([.403,.627,.547,.13]);ax2=fig.add_axes([.403,.404,.547,.13])
fig.legend(handles=[trazo(previo,2,'Malla de 50 cm'),trazo(hoy,2.2,'Malla con el recorte'),punto(azul,'o','Suelo'),punto(ocre,'D','Clase 3')],ncol=4,loc='center',bbox_to_anchor=(.68,.806),frameon=False,fontsize=10.4,columnspacing=1.9)
with (D/'Secciones.csv').open('w',newline='') as f:
 out=csv.writer(f,delimiter=';',lineterminator='\n');out.writerow(['corte','x','y','z_anterior','z_ensayo','cambio','en_recorte'])
 for ax,yy,tit,n in [(ax1,.33,'A    A la altura del giro anterior', 'A'),(ax2,-1.095,'B    Dos retornos de suelo a distinta cota','B')]:
  eje(ax);ax.set_title(tit,pad=8,fontsize=12)
  ax.text(1,1.075,'Y = '+numero(yy)+' m',ha='right',transform=ax.transAxes,color=gris)
  ax.set_xlim(49.55,51.95);ax.set_ylim(78.05,79.025)
  ax.set_ylabel('Z local · m');ax.yaxis.set_major_locator(MultipleLocator(.25));ax.xaxis.set_major_locator(MultipleLocator(.25))
  ax.text(1.007,-.1,'X · m',color=gris,transform=ax.transAxes,fontsize=9)
  X=np.arange(4955,5196)/100.
  Q=np.c_[X,np.full(len(X),yy)];h0=regular(Q);h1,k=alturas(Q,pie)
  for xx,h,hp,b in zip(X,h0,h1,k):out.writerow([n,xx,yy,round(h,6),round(hp,6),round(hp-h,6),int(b)])
  ax.plot(X,h0,c=previo,lw=2.2);ax.plot(X,h1,c=hoy,lw=2.5)
  for q,row in [(c2,azul),(c3,ocre)]:
   sel=q&(x>=49.55)&(x<=51.95)&(abs(y-yy)<=.25)
   ax.scatter(x[sel],z[sel],s=55 if row==azul else 43,c=row,marker='o' if row==azul else 'D',edgecolors='white',lw=.8,zorder=5)
  if n=='A':
   h=m['punto_inicial']
   ax.plot([50.27]*2,[h['z_anterior'],h['z_ensayo']],color=gris,lw=1.3,marker='_',ms=10,mew=1.2)
   ax.annotate(numero(round((h['z_ensayo']-h['z_anterior'])*100,1))+' cm',(50.27,78.25),(50.04,78.54),color=tinta,fontweight='bold',ha='center',arrowprops=dict(arrowstyle='-',color=gris,lw=1))
   ax.text(51.56,78.26,'Ecos proyectados a ±25 cm',ha='center',color=gris,fontsize=9)
  else:
   ax.annotate('36,2 cm en 80,6 cm de planta',(50.98,78.57),(50.44,78.88),color=tinta,fontweight='bold',ha='center',arrowprops=dict(arrowstyle='-',color=gris,lw=1))
ax3=fig.add_axes([.403,.143,.547,.145]);eje(ax3)
ax3.set_title('Pendiente bajo el peatón 0 al pasar por el recorte',fontsize=12,pad=9)
for tr,co,lw,ls in [(vieja,previo,2,'-'),(media,'#948275',1.8,'--'),(nueva,hoy,2.4,'-')]:
 q=tr[tr[:,5]==1]
 ax3.plot(q[:,2],q[:,4]*100,c=co,lw=lw,ls=ls)
ax3.set_xlim(73,67.6);ax3.set_ylim(0,59);ax3.yaxis.set_major_locator(MultipleLocator(15));ax3.set_ylabel('Pendiente · %')
ax3.text(1.008,-.1,'PK · m',color=gris,transform=ax3.transAxes,fontsize=9)
def pico(q):return clave(max(q[q[:,5]==1,4]))
fig.legend(handles=[trazo(previo,2,'Anterior  '+pico(vieja)),trazo('#948275',1.6,'Solo suelo  '+pico(media),ls='--'),trazo(hoy,2.3,'Suelo y paseo  '+pico(nueva))],loc='center',bbox_to_anchor=(.67,.094),ncol=3,fontsize=10,frameon=False,columnspacing=2.2)
fig.add_artist(Line2D([.044,.957],[.065,.065],transform=fig.transFigure,color='#AEBDB7',lw=.8))
texto(.044,.041,'EPSG 25830  ·  Origen 437250 E, 4572050 N, 900 m  ·  Vuelo 13/09/2025  ·  Cortes ±0,25 m  ·  Simulación del motor web a 60 Hz, Elvira quieta en PK 78.',fontsize=9,color=gris)
texto(.044,.020,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es  ·  © Junta de Castilla y León, ITACyL  ·  Eje © OpenStreetMap contributors, ODbL 1.0.',fontsize=9,color=gris)
fig.savefig(D/'Terraza.png',dpi=140,metadata={'Title':'Barbacana 2 · pie de la terraza','Software':'Matplotlib'})
