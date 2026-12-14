"""Lectura radiométrica independiente de la curva, la fachada y la llegada al Trigo."""
from base import *
from scipy.interpolate import CubicSpline
P0=leer(D/'Perfil.json')
L,B,H,pk=[np.array(P0[k])for k in ['calle','exterior','z_remate','pk']]
eco=np.concatenate([np.loadtxt(D/(str(k)+'.csv'),skiprows=1,delimiter=';')for k in [4573,4572]])
x,y,z,c=eco[:,:4].T
intensidad=eco[:,10]
ala=sh.LineString(L)
pt=sh.points(x,y)
u=sh.line_locate_point(ala,pt)
v=sh.distance(pt,ala)*np.sign(y-np.interp(x,L[:,0],L[:,1]))
proy=np.interp(u,pk,H)
rasante=np.interp(x,[-22,-10,-5,5,12,20,26],[77.32,77.86,77.94,77.65,77.39,77.26,77.28])
from scipy.ndimage import map_coordinates
from PIL import Image
orto=A/'Referencias/IGN/PNOA_2023_07_25cm.jpg'
rgb=np.asarray(Image.open(orto),dtype=float)
def muestrear(q):
    a,b=q[...,0],q[...,1]
    return np.moveaxis([map_coordinates(t,[(225.-b)*4-.5,(225.+a)*4-.5],order=1)for t in np.moveaxis(rgb,2,0)],0,-1)
def perfil(k):
    p=L-B
    n=p/np.linalg.norm(p,axis=1)[:,None]
    q=L[:,None,:]+k[None,:,None]*n[:,None,:]
    return q,muestrear(q)
def radiometria():
    k=np.arange(-1.,6.751,.125)
    q,color=perfil(k)
    b=np.mean(color,axis=2)
    for a,w in zip([0.,8.,16.,24.,30.,36.],[8.,16.,24.,30.,36.,47.]):
        m=(u>=a)&(u<w)&(v>-.1)&(v<5.5)&((c==2)|(c==3)|(c==4))&(abs(proy-z-.84)<.3)
        print('pk',a,w,'n',int(m.sum()))
        bloque=np.median(b[(pk>=a)&(pk<w)],axis=0)
        print('orto -1 a +5.5',' '.join(str(int(t))for t in bloque[::2][:27]))
        for title,r in [('lidar',np.mean(eco[:,11:14],axis=1)/256.),('intens',intensidad/100.)]:
            print(title,' '.join(str(int(np.median(r[h])))if h.any() else '-' for h in [m&(v>i)&(v<=i+.25)for i in np.arange(0.,5.45,.25)]))
if __name__=='__main__':radiometria()
def corte():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(3,1,figsize=(15,8.8),sharex=True,sharey=True)
    fig.subplots_adjust(top=.966,bottom=.075,hspace=.126,left=.047,right=.99)
    k=np.arange(-1.5,6.501,.05)
    xy,col=perfil(k)
    s=np.linspace(0,pk[-1],600)
    arr=np.moveaxis([[np.interp(s,pk,canal)for canal in fila.T]for fila in col.transpose(1,0,2)],1,2)
    axs[0].imshow(np.clip(arr,0,255).astype(np.uint8),extent=(0,s[-1],k[0],k[-1]),origin='lower',aspect='auto')
    m=(v>-.4)&(v<6.5)&(u>.01)&(u<pk[-1]-.02)&(abs(proy-z-.84)<.32)&(c<5)
    axs[1].scatter(u[m],v[m],c=intensidad[m],s=13,cmap='inferno',vmin=2500,vmax=11450)
    axs[2].scatter(u[m],v[m],c=eco[m,11:14]/65535.,s=17)
    for ax,label in zip(axs,['PNOA MA 2023 · recorte por normales al pretil','Intensidad 2025 · claro sobre 9800','RGB asociado 2025']):
        ax.set_facecolor('#19242d')
        ax.set_ylabel(label,fontsize=9)
        ax.set_xticks(np.arange(0,47,1));ax.set_yticks(np.arange(-1,7,.5))
        ax.grid(alpha=.18)
        ax.tick_params(labelsize=8)
        ax.axhline(0,color='#47ddd8',lw=.8)
        ax.set_xlim(0,pk[-1]);ax.set_ylim(-.55,6.45)
    fig.text(.047,.018,'Obra derivada de PNOA MA 2023 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. www.jcyl.es. Ejes © OpenStreetMap contributors.')
    fig.savefig(D/'Lectura.png',dpi=86)
def plano():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(2,1,figsize=(16,9.2),sharex=True,sharey=True)
    fig.subplots_adjust(top=.972,bottom=.072,hspace=.066,left=.046,right=.98)
    axs[0].imshow(rgb.astype(np.uint8),extent=(-225,225,-225,225))
    m=(c<5)&(abs(z-rasante)<.32)
    axs[1].set_facecolor('#242328')
    axs[1].scatter(x[m],y[m],c=intensidad[m],s=21,cmap='inferno',vmin=2500,vmax=11100)
    for ax in axs:
        ax.plot(*L.T,'#3ddace',lw=1.)
        ax.plot(*B.T,'#3ddace',lw=.35)
        ax.plot(*calle.T,'w--',lw=.75)
        for a in leer(G/'firmes.json'):
            if not a['id'].startswith('T'):continue
            q=np.array(a['puntos']);ax.plot(*np.vstack([q,q[:1]]).T,lw=.8)
        ax.set_aspect('equal')
        ax.set_xticks(np.arange(-10,28,1));ax.set_yticks(np.arange(-52,-35,1))
        ax.tick_params(labelsize=7)
        ax.grid(alpha=.19)
        ax.set_xlim(-9,27.5);ax.set_ylim(-48.5,-38.5)
    fig.text(.047,.018,'Obra derivada de PNOA MA 2023 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. www.jcyl.es. Ejes © OpenStreetMap contributors.')
    fig.savefig(D/'Lectura_Plan.png',dpi=77)
