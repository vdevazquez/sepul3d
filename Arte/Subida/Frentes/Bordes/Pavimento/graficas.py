"""Figuras métricas obtenidas de los controles. No se superponen a fotografías."""
from canal import Nube,Datos,Canal,EJE,TRAMOS,leer,R,CubicSpline,np
from matplotlib import pyplot as plt
import matplotlib
matplotlib.use('Agg')
plt.rcParams.update({'font.size':10.2,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
   'axes.labelcolor':'#263e40','axes.edgecolor':'#a4b3b2','xtick.color':'#344541','ytick.color':'#344541',
   'axes.titleweight':'bold','text.color':'#203831','axes.facecolor':'#faf9f4','axes.titlecolor':'#203831','figure.facecolor':'#faf9f4'})
verde='#1d645d';azul='#296488';tierra='#a85b24';gris='#698887'
def remate(f,nota,nombre):
    f.text(.068,.045,nota,fontsize=9.6,color='#38443d')
    f.text(.068,.02,'LiDAR-PNOA-cob3 2025 · scne.es CC BY 4.0 · © Junta de Castilla y León, ITACyL · www.jcyl.es',fontsize=8.3,color='#566963')
    f.savefig(R/(nombre+'.png'),dpi=150,metadata={'Title':nombre});plt.close(f)
def estilo(a,titulo):
    a.set_title(titulo,loc='left',pad=12);a.set_axisbelow(True);a.grid(color='#e2e2dc',lw=.8)
def canal(nube):
    d=Datos(Nube(nube));reg=leer(R/'Canal.json')['series']
    A=np.array(leer(R/'Bandas_estudio.json')['datos']);s,e=EJE.se(A[:,1:3])
    f=plt.figure(figsize=(12,7.65));g=f.add_gridspec(2,2,left=.07,right=.96,bottom=.145,top=.825,hspace=.52,wspace=.24)
    f.text(.068,.94,'El Salvador  /  El cambio de pendiente transversal',size=21,weight='bold')
    f.text(.068,.902,'A la izquierda del eje, la coordenada lateral es positiva. Los tramos A y B tienen apoyo independiente.',size=11)
    a=f.add_subplot(g[0,:]);estilo(a,'Centro del drenaje y límites del acabado visual')
    a.fill_between(s,e+A[:,3],e+A[:,4],color='#9bc8be',alpha=.45,label='Empedrado central estimado')
    a.plot(s,e,color=verde,lw=1.8,label='Centro del acabado ES01')
    a.axhline(0,color='#313d45',lw=1.25,ls='--',label='Eje registrado en OSM')
    a.axvspan(69,75,color='#efe0bc',alpha=.47,label='Enlace interpolado')
    for v in reg.values():
        p=np.array(v['muestras']);a.plot(p[:,0],p[:,1],color=tierra,lw=1.4,ls=':',label='Mínimo ajustado'if p[0,0]<70 else None)
    a.set(xlim=(52,87),ylim=(-1.6,3.3),ylabel='Distancia lateral (m)',xlabel='Distancia desde el inicio de la Subida (m)')
    a.legend(loc='lower left',frameon=False,ncol=5,fontsize=8.6)
    for i,k in enumerate(['A','B']):
        v=reg[k];q=Canal(d,TRAMOS[k]);a=f.add_subplot(g[1,i])
        altura=CubicSpline(v['altura_nudos'],v['altura_z'],bc_type='natural')(q.s)
        cen=CubicSpline(v['centro_nudos'],v['centro_e'],bc_type='natural')(q.s)
        x=q.e-cen;y=q.z-altura
        a.scatter(x,y*100,s=10,alpha=.52,lw=0,color=verde)
        h=np.linspace(-2.1,2.1,200);z=v['a']*h+v['b']*np.sqrt(h*h+.00001)
        a.plot(h,z*100,color=tierra,lw=2)
        a.axvline(0,ls=':',lw=1.1,color=gris)
        p=v['ventana'];estilo(a,f"{k}  ·  {p[0]:.0f} a {p[1]:.0f} m   /   {len(q.s)} ecos")
        a.set(xlim=(-2.05,2.05),ylim=(-10,36),xlabel='Distancia al mínimo ajustado (m)',ylabel='Altura relativa al mínimo (cm)')
        a.text(.04,.90,'Error absoluto mediano de %.1f cm'%(100*v['ajuste']['v']['mediana_absoluta_m']),transform=a.transAxes,fontsize=9)
    remate(f,'La cota se ha normalizado por sección. Se modifica el acabado visual. La geometría y el paso permanecen iguales. Eje © OSM, ODbL 1.0.','Secciones')
def terraza():
    T=leer(R/'Terraza.json');P=leer(R/'Contencion.json')['paño']
    sec=np.array(P['secciones'])
    s,e,z,d,c,h,r,m,grupo=np.loadtxt(R/'Terraza.csv.gz',skiprows=1,delimiter=',').T
    f=plt.figure(figsize=(12,7.65));g=f.add_gridspec(2,2,left=.07,right=.96,bottom=.145,top=.825,hspace=.51,wspace=.24)
    f.text(.068,.94,'El Salvador  /  La terraza oriental',size=21,weight='bold')
    f.text(.068,.902,'La distancia sigue el lindero hacia el noroeste. La ladera visible en PI26 coincide con un hueco de observación.',size=11)
    a=f.add_subplot(g[0,:]);estilo(a,'Dos superficies de apoyo y un hueco de retornos en la inferior')
    a.axvspan(10.054,16.8865,color='#e9d7ac',alpha=.75,label='Hueco de 6,83 m junto a la copa')
    a.axvspan(sec[0,0],sec[-1,0],color='#afd4ce',alpha=.5,label='Paño de estudio')
    for j,n,b in [(1,'Suelo superior',verde),(2,'Suelo inferior',azul)]:
        k=grupo==j
        a.scatter(s[k],z[k],color=b,label=n,lw=0,s=10,alpha=.7)
    a.axvline(13.118,color=tierra,lw=1.5,ls='--')
    a.text(13.48,106.67,'PI26',size=9,color=tierra)
    a.set(xlim=(0,47.8),ylim=(103.1,112.6),xlabel='Distancia al primer vértice de referencia (m)',ylabel='Cota local (m)')
    a.legend(loc='upper left',ncol=4,fontsize=9,frameon=False)
    a=f.add_subplot(g[1,0]);estilo(a,'El tramo propuesto mide 6,35 m')
    k=(s>=24.7)&(s<=31.5)&(grupo>0)
    a.scatter(s[k],z[k],s=7,color=gris,alpha=.5,lw=0)
    a.plot(sec[:,0],sec[:,2],color=azul,lw=2,label='Pie')
    a.plot(sec[:,0],sec[:,4],color=tierra,lw=2,label='Coronación')
    a.plot(sec[:,0],sec[:,5],color=verde,lw=2,label='Terreno interior')
    obs=np.loadtxt(R/'Apoyos.csv',skiprows=1,delimiter=',')
    a.scatter(obs[:,3],obs[:,2],s=20,facecolors='none',edgecolors=tierra)
    a.set(xlim=(24.6,31.6),ylim=(103.9,111.9),xlabel='Distancia (m)',ylabel='Cota local (m)')
    a.legend(loc='lower center',fontsize=9,frameon=False,ncol=3,bbox_to_anchor=(.50,-.031))
    a=f.add_subplot(g[1,1]);estilo(a,'Catorce apoyos laterales por comprobar')
    a.scatter(obs[:,4],obs[:,5],s=32,facecolors='none',edgecolors=tierra)
    a.plot([np.mean(sec[:,1]),np.mean(sec[:,3])],[np.mean(sec[:,2]-sec[:,5]),np.mean(sec[:,4]-sec[:,5])],color=verde,lw=1.8)
    a.axvline(0,ls=':',color=gris);a.axhline(0,ls=':',color=gris)
    a.set(xlim=(-.35,1.4),ylim=(-5.35,1.3),xlabel='Distancia al lindero (m)',ylabel='Altura sobre la plataforma (m)')
    a.text(.043,.075,'Clases 3 a 5, pendientes de verificación',transform=a.transAxes,fontsize=9)
    remate(f,'La referencia de parcela CP de la Dirección General del Catastro fija el origen horizontal. Las alturas proceden del vuelo. Sumar 900 m a la cota local.','Terraza')
if __name__=='__main__':
    import sys
    canal(sys.argv[1]);terraza()
