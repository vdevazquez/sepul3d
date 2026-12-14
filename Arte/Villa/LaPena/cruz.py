"""Motivo de pavimento según máximos de luminancia en la ortofoto del IGN.
Las proporciones del pie, la banda y el aparejo se contrastan con la referencia 36.
Se conservan las lecturas métricas y no las imágenes consultadas."""
from ajuste import *
from PIL import Image
from scipy import ndimage as nd
from scipy.special import expit
from scipy.signal import find_peaks
def fotometria():
    it=a/'Referencias/IGN/Villa/NO3016.jpg'
    ort=np.asarray(Image.open(it))
    xx,yy=np.meshgrid(np.arange(2626,2669),np.arange(992,1037))
    p=np.stack([-752+(xx+.5)*.25,752-(yy+.5)*.25],axis=-1)
    xy=aLocal(p)
    i=(xy[:,:,0]>6)&(xy[:,:,0]<12)&(xy[:,:,1]>-11)&(xy[:,:,1]<-2.25)
    luz=ort[yy,xx].mean(2)
    u,v=xy.transpose(2,0,1)
    def simular(q):
        x,y,alpha,l,top,bot,medio,b,k,t,oscuro,claro,pen=q
        U,V=u-x,v-y;co=np.cos(alpha);si=np.sin(alpha)
        A=np.abs(U*co-V*si);B=V*co+U*si
        e=medio+(b-medio)*np.clip((-B-k)/(t-k),0,1)
        E=np.minimum(l-A,medio-np.abs(B))
        F=np.minimum(e-A,np.minimum(top-B,bot+B))
        return oscuro+(claro-oscuro)*nd.gaussian_filter(np.maximum(expit(E/pen),expit(F/pen)),.384)
    ini=np.array([8.847,-4.413,.217,1.661,1.26,4.804,.283,.536,3.073,3.855,178,236,.066])
    desv=np.array([.173,.14,.047,.155,.14,.144,.052,.109,.213,.231,11,8,.028])
    def error(q):
        return np.r_[(simular(q)-luz)[i]/5.7,(ini-q)/desv]
    sol=least_squares(error,ini,bounds=(ini-desv*2,ini+desv*2),x_scale='jac',loss='soft_l1')
    assert sol.success
    q=sol.x
    x,y,a0,l,top,bot,medio,b,k,t,oscuro,claro,pen=q
    apoyos=i&(luz>211)
    obs=simular(q)>211
    iou=(obs&apoyos).sum()/(obs|apoyos).sum()
    print(q.round(5),round(iou,4),int(apoyos.sum()))
    datos=dict(archivo=it.name,sha256=sha(it),cm=25,lectura_en_metros=['U','V','inclinación hacia U en radianes','semiancho de brazo','punta norte','base sur','semiancho de banda','semiancho del pie','inicio ensanche','fin ensanche'],
        ajuste=q[:10].round(6).tolist(),fotometria=q[10:].round(5).tolist(),pixeles_claros=int(apoyos.sum()),IoU_umbral_211=round(float(iou),5),error_8bits=stats(abs(simular(q)-luz)[i]))
    return datos
def foto(d,directorio):
    ref=next(f for f in leer(ruta/'Referencias.json')['commons'] if f['id']==36)
    img=directorio/'36_0.jpg'
    assert sha(img)==ref['sha256']
    Y=np.asarray(Image.open(img)).mean(2)
    u,v,alpha,l,top,bot,an,b,k,t=d['ajuste']
    # Lectura local de una ampliación de inspección de la vista, 882 px de ancho.
    desde=np.array([[-an,top],[an,top],[-l,an],[-l,-an],[l,an],[l,-an],[-an,-k],[an,-k],[-b,-t],[b,-t],[-b,-bot],[b,-bot]])
    px=np.array([[360,62],[448,62],[121,94],[103,116],[666,95],[692,117],[282,306],[454,307],[152,387],[566,389],[73,531],[596,534]])
    hacia=px*(1813/882)+[287,1940]
    def proy(P,q):
        H=np.r_[q,1].reshape(3,3)
        p=np.c_[P,np.ones(len(P))]@H.T
        return p[:,:2]/p[:,2:]
    def e(q):return (proy(desde,q)-hacia).ravel()
    q=least_squares(e,[300,0,1100,0,-170,1920,0,.03],x_scale='jac',loss='soft_l1',f_scale=12,max_nfev=1000).x
    print('H',q.round(5),e(q).round(1))
    # Siete lecturas de tres lados en la mitad derecha de la vista. Se reconstruye
    # la dirección de las hiladas antes de consultar la frecuencia transversal.
    manual=np.array([[[416,177],[532,168],[575,203],[451,216]],[[353,302],[479,291],[515,331],[391,344]],
        [[609,252],[699,239],[770,274],[675,289]],[[464,470],[593,454],[645,502],[516,521]],
        [[205,407],[281,403],[321,443],[229,456]],[[153,292],[224,286],[260,333],[174,340]],
        [[514,348],[623,331],[688,368],[552,387]]])*(903/882)+[1355,2467]
    inv=np.linalg.inv(np.r_[q,1].reshape(3,3))
    X=np.dstack([manual,np.ones(manual.shape[:2])])@inv.T
    X=X[:,:,:2]/X[:,:,2:]
    H=X[:,1]-X[:,0]
    pendiente=np.median(np.arctan2(H[:,1],H[:,0]))
    longitudes=np.linalg.norm(np.diff(X,axis=1),axis=2)
    print('M',np.median(longitudes,axis=0),pendiente)
    lect=[]
    def tomas(nombre,a,b,c,h):
        x,y=np.meshgrid(np.arange(a,b,.005),np.arange(c,h,.005))
        P=np.column_stack([x.ravel(),y.ravel()])
        giro=np.array([[np.cos(pendiente),np.sin(pendiente)],[-np.sin(pendiente),np.cos(pendiente)]])
        P=(P-P.mean(0))@giro+P.mean(0)
        p=proy(P,q)
        L=nd.map_coordinates(Y,[p[:,1],p[:,0]],order=1,mode='nearest').reshape(x.shape)
        for t in range(2):
            A=L if t==0 else L.T
            grad=nd.gaussian_filter1d(A,1.15,order=1,axis=1)
            Z=np.abs(grad)-nd.gaussian_filter1d(np.abs(grad),9,axis=1)
            espectro=(abs(np.fft.rfft(Z*np.hanning(Z.shape[1]),n=4096,axis=1))**2).mean(axis=0)
            peaks=find_peaks(espectro)[0]
            m=peaks[(peaks>20.48/.31)&(peaks<20.48/.085)]
            m=m[(-espectro[m]).argsort()][:4]
            ratios=espectro[m]/np.median(espectro[66:240])
            print(nombre,'xy'[t],(20.48/m).round(4),ratios.round(2))
            lect.append(dict(zona=nombre,rectangulo_m=[a,b,c,h],eje='xy'[t],picos_m=(20.48/m).round(4).tolist(),potencia_relativa=ratios.round(2).tolist()))
    tomas('Oeste alto',-1.339,-.414,-2.496,-.449)
    tomas('Este alto',.449,1.309,-2.372,-.421)
    tomas('Oeste bajo',-1.135,-.647,-4.616,-2.379)
    tomas('Este bajo',.787,1.361,-4.609,-2.38)
    return dict(vista=36,puntos_adoquines_px=manual.round(2).tolist(),aristas_m=longitudes.round(5).tolist(),giro_rad=float(round(pendiente,6)),control_px=hacia.round(3).tolist(),banda_m=desde.round(4).tolist(),H=q.round(9).tolist(),residuo_px=stats(np.linalg.norm(e(q).reshape(-1,2),axis=1)),lecturas=lect)
if __name__=='__main__':
    d=fotometria()
    d['lectura_foto']=foto(d,Path(sys.argv[1]))
    d['limites']='Los puntos de la ortofoto no resuelven los cantos. El umbral solo indica el ajuste a píxeles luminosos de la misma imagen, sin valor predictivo. La lectura espectral y los colores son aproximaciones. El ancho de junta, el despiece de piedra y los límites de la plaza quedan pendientes de medición.'
    escribir((Path(sys.argv[2])if len(sys.argv)>2 else ruta)/'Cruz.json',d)
