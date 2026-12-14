"""Secciones de observación sobre la vía y ortofotografía, en metros."""
from base import *
eco=np.concatenate([np.loadtxt(D/(str(k)+'.csv'),skiprows=1,delimiter=';')for k in [4573,4572]])
x,y,z,c=eco[:,:4].T
s,d=proyectar(eco[:,:2]).T
angle=np.array(eco[:,9]);intensidad=eco[:,10]
def mediana(s0):
    m=(abs(s-s0)<1.3)&(abs(d)<.88)&(c==2)
    return np.median(z[m])if np.any(m)else np.nan
x1=np.arange(-30,17,.3)
z1=np.array([mediana(v)for v in x1])
mad=np.isfinite(z1)
rasante=np.interp(s,x1[mad],z1[mad])
h=z-rasante
def figura():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    A0=np.array(Image.open(A/'Referencias/IGN/PNOA_2023_07_25cm.jpg'))
    fig,axs=plt.subplots(2,1,figsize=(16,12),sharex=True,sharey=True)
    fig.subplots_adjust(top=.968,bottom=.068,hspace=.05,left=.043,right=.975)
    axs[0].imshow(A0,extent=(-225,225,-225,225))
    axs[1].set_facecolor('#19242d')
    for ax in axs:
        ax.set_xlim(-18,23);ax.set_ylim(-51,-36.5)
        ax.plot(*calle.T,'w--',lw=.85)
        ax.set_aspect('equal')
        ax.set_xticks(np.arange(-17,24,1));ax.set_yticks(np.arange(-51,-36,1))
        ax.grid(alpha=.14)
        ax.tick_params(labelsize=8)
    for mask,k,label in [((c==2)&(h<-.4),'#2b7fa0','2 bajo'),((c==2)&(h>=-.4),'#80cddd','2'),((c!=2)&(h<.35),'#aebcbc','bajo'),((c!=2)&(h>=.35)&(h<1.3),'#f8a00a','0,35–1,30'),((c!=2)&(h>=1.3),'#87503b','alto')]:
        axs[1].scatter(x[mask],y[mask],s=9,c=k,label=label)
    axs[1].legend(loc='lower right',ncol=5)
    fig.text(.05,.02,'PNOA MA 2023 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. www.jcyl.es. Ejes © OpenStreetMap contributors.')
    fig.savefig(D/'Consulta.png',dpi=93)
if __name__=='__main__':
 print('eje',s0,calle.tolist())
 for l in np.arange(-23,13.25,1):
    m=(s>l-.5)&(s<=l+.5)
    C=m&(c==2)&(abs(h)<.4)
    print(l,round(mediana(l),2), (round(max(d[C]),2)if C.any()else -100),[*[','.join(str(round(q,2)) for q in (d[i],h[i],int(c[i]))) for i in np.flatnonzero(m&(h>.34)&(h<1.32)&(d>1)&(d<7))]])
 figura()
