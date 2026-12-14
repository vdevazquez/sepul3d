"""Láminas de contraste en planta y perfil. Las ilustraciones se trazan con observaciones numéricas, sin incorporar fotos ni nubes brutas."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Rectangle,Polygon
from perfil import medir,estimar as zperfil
from canto import *
from datetime import datetime,timezone
marfil='#F8F5EC';tinta='#202E2E';musgo='#687F53';lago='#0C6E72';piel='#BA582F';claro='#ABA798';arena='#E9E0C9'
fino='#D8D5C9';neutro='#5B625F';verde='#DCE7DE'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':tinta,'axes.labelcolor':neutro,'axes.facecolor':marfil,'figure.facecolor':marfil,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.grid':True,'grid.alpha':.64,'grid.color':fino,'xtick.color':neutro,'ytick.color':neutro,'axes.axisbelow':True,'pdf.fonttype':42})
p=leer(SAL/'Perfil_recta.json');f=leer(SAL/'Trazos.json');h=leer(SAL/'Perspectiva.json')
tt=leer(SAL/'Terraza.json');ap=leer(SAL/'Apoyo_jardin.json');g=leer(SAL/'Jardin.json')
corte=leer(SAL/'Canto.json')
vuelo25,vuelo18=[situar(Vuelo(k))for k in (25,18)]
def esp(x,c=2):return f'{x:.{c}f}'.replace('.',',').replace('-','−')
def pagina(n,titulo,sub):
    fig=plt.figure(figsize=(16,9.45))
    def texto(x,y,s,fs=11,c=tinta,peso='regular',**kw):
        fig.text(x,y,s,size=fs,color=c,weight=peso,**kw)
    def cajon(x,y,w,h,tone):fig.add_artist(Rectangle((x,y),w,h,transform=fig.transFigure,facecolor=tone,edgecolor='none',zorder=-1))
    cajon(.045,.911,.012,.056,piel)
    texto(.069,.946,'SEPÚLVEDA      /      SUBIDA EL SALVADOR      /      ESTUDIO DE LA ESCALERA ALTA',11,lago,'bold')
    texto(.069,.911,titulo,21,tinta,'bold')
    texto(.952,.924,f'0{n}   /   03',12,piel,'bold',ha='right')
    texto(.045,.865,sub,12,neutro)
    cajon(.045,.074,.91,.002,fino)
    texto(.045,.049,'ETRS89 / UTM 30N    ·    Obra derivada de LiDAR-PNOA-cob3 2022–2025 y cob2 2017, CC BY 4.0 scne.es    ·    © Junta de Castilla y León / ITACyL    ·    www.jcyl.es',9,neutro)
    texto(.045,.025,'Catastro 40227, sin carácter oficial    ·    © Colaboradores de OpenStreetMap, ODbL 1.0    ·    Observaciones sobre fotos de Pelayo2 y Wamba Wambez, CC BY-SA 3.0, adaptación CC BY-SA 4.0',9,neutro)
    return fig,texto,cajon
def guardar(fig,pdf,n):
    pdf.savefig(fig)
    if n==1:fig.savefig(SAL/'Seccion.png',dpi=123)
    plt.close(fig)
def ejes(fig,caja,nx=1,ny=1):
    a=fig.add_axes(caja)
    a.tick_params(axis='both',length=0,pad=6,labelsize=10)
    if nx>=0:a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:esp(x,nx)))
    if ny>=0:a.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:esp(y,ny)))
    return a
def ejes_pasillo():
    w=medir(vuelo25);v=medir(vuelo18)
    return w,v
def hipotesis(ax,n,tono):
    m=p['modulos'][str(n)]
    x=np.arange(m['n']+1)*m['huella']+m['s_inferior']
    y=np.arange(m['n']+1)*m['contrahuella']+m['z_inferior']+900
    a=np.r_[x[0]-.13,np.repeat(x[:-1],2),x[-2]+.16];b=np.repeat(y,2)
    ax.plot(a,b,color=tono,lw=2.1 if n==10 else 1.1,zorder=3,label=f'{n} divisiones')
def seccion(pdf):
    fig,tx,cajon=pagina(1,'El perfil sube 2,00 m en 2,92 m de avance','La pendiente central alcanza el 68,6 %. La nube permite localizar dos cambios de rasante. No distingue con seguridad las tabicas.')
    a=ejes(fig,[.086,.242,.552,.502],1,1)
    Q=np.array(p['ajuste_2025']['coeficientes'])
    k=p['modulos']['10']['k']
    t=np.linspace(87.,93.1,682)
    def z(t,e=0.):return zperfil(t,e,Q,.25)
    for x in [88.198749,91.120293]:a.axvline(x,ymax=.725 if x<90 else 1.,color=claro,ls='--',lw=1)
    for n,tono in [(9,musgo),(10,lago),(11,piel)]:hipotesis(a,n,tono)
    a.plot(t,z(t)+900,color=tinta,lw=1.5,ls='--',label='Ajuste 2025',zorder=4)
    for w,ano,marca,color in zip(ejes_pasillo(),[2025,2018],['o','^'],[tinta,piel]):
        tt0=w.s-k*w.e
        # Llevar las muestras al eje preservando su residuo vertical individual.
        zz=w.z-z(w.s,w.e)+z(tt0)+900
        a.scatter(tt0,zz,s=20 if ano==2025 else 44,marker=marca,edgecolors=marfil,linewidths=.58,c=color,alpha=.84,label=f'{ano} · {len(w.s)} ecos',zorder=5)
    a.set_xlim(87,93.1);a.set_ylim(1005.,1007.93)
    a.set_xticks(np.arange(87.,93.1,.5))
    a.set_ylabel('Cota ortométrica de trabajo (m)',labelpad=9)
    a.set_xlabel('Distancia en planta desde el Teatro (m) · T = S − 0,12914 E',labelpad=10)
    a.legend(frameon=False,loc='upper left',ncols=2,fontsize=9.6)
    tx(.07,.788,'01   PERFIL LONGITUDINAL',12,lago,'bold')
    tx(.07,.112,'Los puntos se proyectan al eje conservando el error de cada retorno. La pendiente se mantiene en las tres alternativas.',10,neutro)
    cajon(.672,.217,.28,.59,verde)
    tx(.692,.765,'Tres hipótesis de reparto',14,tinta,'bold')
    tx(.692,.719,'Serie',10,neutro,'bold');tx(.816,.719,'Huella',10,neutro,'bold',ha='right');tx(.929,.719,'Contrahuella',10,neutro,'bold',ha='right')
    for j,(n,c)in enumerate([(9,musgo),(10,lago),(11,piel)]):
        m=p['modulos'][str(n)];y=.669-j*.053
        tx(.692,y,f'{n}',14,c,'bold')
        tx(.816,y,esp(100*m['huella'])+' cm',12,tinta,ha='right')
        tx(.929,y,esp(100*m['contrahuella'])+' cm',12,tinta,ha='right')
    tx(.692,.504,'Prueba por omisión de bandas',12,tinta,'bold')
    tx(.692,.463,'Al retirar grupos de 50 cm por separado,',11)
    tx(.692,.431,'los dos cambios de pendiente delimitan',11)
    tx(.692,.399,'estos intervalos de sensibilidad.',11)
    tx(.692,.338,'Avance',11,lago,'bold');tx(.929,.338,'2,89 a 3,01 m',13,tinta,'bold',ha='right')
    tx(.692,.287,'Desnivel',11,lago,'bold');tx(.929,.287,'1,98 a 2,06 m',13,tinta,'bold',ha='right')
    tx(.672,.159,'El vuelo de 2018 aporta solo tres muestras por',10,neutro)
    tx(.672,.130,'encima del tramo. Su ajuste es menos estable.',10,neutro)
    guardar(fig,pdf,1)
def fotos(pdf):
    fig,tx,cajon=pagina(2,'Nueve cantos oscuros y una línea clara en la parte alta','Se midieron los originales. Las líneas siguientes proceden de bandas de lectura, sin calcar la foto como textura.')
    a=ejes(fig,[.075,.326,.44,.402],0,0)
    for i,registro in enumerate(f['F30']['filas']):
        x,y,c,d,e=np.array(registro['lecturas']).T
        ok=e==1
        color=piel if i==0 else lago if i<10 else claro
        a.scatter(x[ok],y[ok],color=color,s=12,alpha=.82)
        u=np.linspace(min(x[ok]),max(x[ok]),170)
        v=np.polynomial.polynomial.polyval((u-210.)/100.,registro['polinomio'])
        a.plot(u,v,color=color,lw=1.15)
    a.set_ylim(899,774);a.set_xlabel('Píxel horizontal · toma de 2002',labelpad=10)
    a.set_ylabel('Píxel vertical',labelpad=8)
    tx(.062,.783,'02   COHERENCIA DE LA SECUENCIA',12,lago,'bold')
    tx(.075,.226,'Borde claro posible',10,piel,'bold')
    tx(.208,.226,'Nueve líneas estables',10,lago,'bold')
    tx(.364,.226,'Tramo inferior curvo',10,neutro,'bold')
    tx(.075,.166,'Ajustar solo las nueve líneas permite predecir la superior con 0,19 px de error.',10,neutro)
    tx(.075,.137,'Dos líneas inferiores se apartan 1,73 y 0,83 px y sus extremos ya se curvan.',10,neutro)
    tx(.56,.783,'03   ERROR DE PROYECCIÓN',12,lago,'bold')
    tx(.56,.738,'Media cuadrática del desajuste vertical por fila (px)',11,neutro)
    for j,(k,leyenda)in enumerate([('F30','2002 · Pelayo2   /   ancho 1024 px'),('F4','2010 · Wamba Wambez   /   ancho equivalente 960 px')]):
        a=ejes(fig,[.596,.495-j*.252,.329,.133],0,0)
        a.set_xlim(0,18)
        a.set_xticks([0,4,8,12,16])
        a.set_yticks([0,1,2],labels=['9','10','11']);a.invert_yaxis()
        d=h['comparacion_'+k]
        for i,n in enumerate([9,10,11]):
            q=d[str(n)]
            a.barh(i,q['rms_medianas'],.61,color=[musgo,lago,piel][i])
            a.text(q['rms_medianas']+.20,i,esp(q['rms_medianas'],1),va='center',fontsize=10,color=tinta)
        tx(.56,.657-j*.252,leyenda,10,tinta,'bold')
    tx(.56,.158,'La serie de diez ajusta mejor las dos vistas a la vez. Si se permite desplazar',10,neutro)
    tx(.56,.130,'la imagen verticalmente, la de nueve mejora en la toma lejana.',10,neutro)
    guardar(fig,pdf,2)
def terreno(pdf):
    fig,tx,cajon=pagina(3,'El muro que separa el atrio del jardín','La línea del Catastro orienta el corte. La coronación se ajusta con retornos elevados y las cotas del jardín se contrastan con los dos vuelos.')
    a=ejes(fig,[.084,.269,.559,.47],0,1)
    a.set_xlim(1.7,18.3);a.set_ylim(104.55+900,111+900)
    a.axvspan(10.1,17.3,color=arena,alpha=.52)
    secciones=np.array(tt['diseño']['secciones'])
    q=secciones[:,0]
    a.plot(q,secciones[:,3]+900,c=lago,lw=2.4,label='Coronación de estudio')
    a.plot(q,secciones[:,4]+900,c=tinta,lw=1.5,ls='--',label='Apoyo del atrio')
    a.plot(q,aplicar(np.maximum(q,4),np.full_like(q,.56),g)+900,c=musgo,lw=1.8,label='Ajuste exterior')
    for w,ano,c in [(vuelo25,2025,tinta),(vuelo18,2018,piel)]:
        p=datos_terreno(w)
        a.scatter(p[:,0],p[:,2]+900,c=c,s=14,alpha=.57,edgecolors=marfil,lw=.3,label=f'Suelo {ano}')
    a.scatter([11.12654],[1010.024],color=piel,s=54,zorder=5)
    a.annotate('Un eco alto',xy=(11.12654,1010.024),xytext=(8.33,1010.37),arrowprops=dict(arrowstyle='-',color=piel),fontsize=10,color=piel)
    a.set_xlabel('Q · distancia desde el extremo sur de la alineación parcelaria (m)',labelpad=11)
    a.set_ylabel('Cota ortométrica de trabajo (m)',labelpad=9)
    a.legend(loc='upper left',frameon=False,fontsize=9.3,ncols=2)
    tx(.068,.786,'04   PERFIL DE LA CORONACIÓN Y EL JARDÍN',12,lago,'bold')
    tx(.068,.157,'La zona sombreada abarca el hueco bajo árboles. Se representan las cotas de los retornos de suelo a distinta distancia del muro.',10,neutro)
    tx(.068,.127,'La posición del remate se apoya en una sola observación alta. La esfera y su base se pueden ocultar.',10,neutro)
    cajon(.674,.217,.279,.59,verde)
    tx(.694,.762,'Paño de 15,20 m en estudio',13,tinta,'bold')
    tx(.694,.711,'Retornos a menos de 10,5 cm de la línea',10,neutro)
    tx(.694,.662,'Vuelo de 2025',11);tx(.929,.662,'37 de 50',13,lago,'bold',ha='right')
    tx(.694,.617,'Vuelo de 2018',11);tx(.929,.617,'8 de 15',13,lago,'bold',ha='right')
    tx(.694,.551,'Control del terreno bajo las copas',11,tinta,'bold')
    tx(.694,.51,'Diferencia absoluta mediana entre el suelo',10,neutro)
    tx(.694,.479,'de trabajo y 30 observaciones de 2018',10,neutro)
    tx(.694,.423,'Antes',11);tx(.929,.423,esp(ap['anterior']['antes']['hueco']['mediana_abs_m']*100,1)+' cm',13,piel,'bold',ha='right')
    tx(.694,.377,'Tras el ajuste',11);tx(.929,.377,esp(ap['anterior']['despues']['hueco']['mediana_abs_m']*100,1)+' cm',13,lago,'bold',ha='right')
    tx(.694,.318,'Estas observaciones también intervienen',10,neutro)
    tx(.694,.285,'en el ajuste. La cota real sigue pendiente',10,neutro)
    tx(.694,.252,'de verificación sobre el terreno.',10,neutro)
    tx(.674,.157,'El ensayo conserva las cotas interpoladas en los',10,neutro)
    tx(.674,.127,'18.950 ecos clasificados como suelo en la malla de 2025.',10,neutro)
    guardar(fig,pdf,3)
if __name__=='__main__':
    with PdfPages(SAL/'Tres_lecturas.pdf',metadata={'Title':'El Salvador · La escalera alta','Author':'SEPÚLVEDA — EL PESO DEL AGUA','CreationDate':None,'ModDate':None})as pdf:
        seccion(pdf);fotos(pdf);terreno(pdf)

