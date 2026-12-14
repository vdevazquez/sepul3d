"""Orientar la textura sobre el GLB histórico sin mover vértices o caras.
Una cubierta tiene muchos triángulos de interpolación. Las pendientes de
una misma superficie se agrupan para no girar la textura en cada tesela.
La inferencia solo expone un material provisional, sin valor de inventario.
"""
from sectores import *
import datos
sys.path.insert(0,str(casa/'Faldones'))
from tintos import Foto,tinte,pixeles
from generar import tono
from collections import Counter
import base64
def color(i,obtener,foto):
    p=huella(i);pts,rgb,lin=obtener(p,.29)
    cen=pixeles(p)
    if len(cen)<8:cen=pixeles(p,.19)
    c,x,v,k=tinte(foto.extraer(cen))
    l,y,w,j=tinte(rgb)
    return dict(orto=c.astype(int).tolist(),retorno=l.astype(int).tolist(),puntos=[len(cen),len(rgb)],
        calido=[round(h,3)for h in (x,y)],verde=[round(h,3)for h in (v,w)],desviacion=[round(h,3)for h in (k,j)])
def proyecto(va,d,S,coef):
    # Cada plano candidato propone una orientación y cota en los centroides.
    # El peso de voto es área horizontal, no número de caras.
    centro=va.mean(1);n=len(d);t=np.c_[centro[:,:2],np.ones(n)]
    def estimar(G):
        residuo=abs(t@G.T-centro[:,2:3])
        ang=np.linalg.norm(d[:,None,:]-G[None,:,:2],axis=2)
        return ang,residuo
    def pred(g):
        return np.einsum('tvm,m->tv',va[:,:,:2],g[:2])+g[2]-va[:,:,2]
    def ajustar(pesos):
        w=np.sqrt(np.maximum(0,pesos))
        a,b=va[:,:,:2].reshape(-1,2),va[:,:,2].reshape(-1)
        w=np.repeat(w,3)
        return np.linalg.lstsq(np.c_[a,np.ones(len(a))]*w[:,None],b*w,rcond=1e-11)[0]
    PL=np.c_[d,centro[:,2]-np.sum(centro[:,:2]*d,axis=1)]
    m=np.linalg.norm(d,axis=1)
    G=PL[(m>.125)&(m<1.04)&(S>.01)]
    planos=[];controles=[]
    tipo=np.zeros(n,dtype=np.uint8)
    if not len(G) or coef<.12:return planos,tipo,controles
    ang,residuo=estimar(G)
    mapa=np.maximum(0,1.-(ang/.242)**2)*np.maximum(0,1.-(residuo/.193)**2)
    libres=np.ones(n,bool)
    for _ in range(24):
        votos=(S*libres)@mapa
        k=np.argmax(votos)
        if votos[k]<max(.886,.0062*S.sum()):break
        g=G[k]
        for j in range(4):
            r=np.sqrt(np.mean(pred(g)**2,axis=1));a=np.linalg.norm(d-g[:2],axis=1)
            pesos=S*libres*np.maximum(0,1-(a/.288)**2)*np.maximum(0,1-(r/.187)**2)
            if sum(pesos)<.73:break
            g=ajustar(pesos)
        r=np.sqrt(np.mean(pred(g)**2,axis=1));a=np.linalg.norm(d-g[:2],axis=1)
        toma=libres&(r<.179)&(a<.295)
        if sum(S[toma])<1 or sum(toma)<3:
            mapa[:,k]=0;continue
        libres[toma]=False
        pendiente=np.linalg.norm(g[:2])
        if .14<pendiente<1.06:planos.append(g)
    if not planos:return [],tipo,[]
    A,R=estimar(np.array(planos))
    Q=np.stack([np.max(abs(pred(g)),axis=1)for g in planos],axis=1)
    coste=(R/.128)**2+(A/.27)**2+(Q/.251)**2
    # En la transición se evita teñir medianeras o falsas caras de chimenea.
    ganadores=np.argmin(coste,axis=1)
    grupos=[]
    for j,g in enumerate(planos):
        sel=(ganadores==j)&(A[:,j]<.356)&(R[:,j]<.248)&(Q[:,j]<.382)&(m<1.11)
        area=sum(S[sel])
        if area<.95 or sum(sel)<3:continue
        z=np.linalg.norm(g[:2])
        peso=coef*np.clip((z-.137)/.065,0.,1.)*np.clip((1.12-z)/.179,0.,1.)*min(1.,area/2.)
        if peso<=.12:continue
        grupos.append([round(g[0]*1e5),round(g[1]*1e5),round(peso*1000)])
        tipo[sel]=len(grupos)
        controles.append(dict(area_m2=round(float(area),5),interseccion_z=round(float(g[2]),5),
            caras=int(sum(sel)),dif_centro_m=stats(R[sel,j]),dif_pendiente=stats(A[sel,j])))
    return grupos,tipo,controles
def extraer_xyz(x):
    f=x.reshape(-1,3,9).astype(float)
    t=f[f[:,0,4]>.0001]
    assert np.array_equal(t,f[:len(t)])
    n=t[:,0,3:6]*[1,1,-1]
    d=-n[:,[0,2]]/n[:,1:2]
    v=t[:,:,[0,2,1]]*[1,-1,1]
    S=.5*np.linalg.det(v[:,1:,:2]-v[:,:1,:2])
    assert S.min()>0
    return v,d,S
def levantar(archivo,destino):
    destino.mkdir(exist_ok=True,parents=True)
    foto=Foto()
    p=leer_muestras(archivo);eco=datos.construir(p)
    cabecera=leer(casa/'Casco/Control.json')
    ids=set(leer(casa/'Casco/partes.json'))
    assert cabecera['sha256']==sha(casa/'Casco/Casco_2025.glb')
    resumen=Counter();detalle=[];lotes={};sup=0;tejas=0
    for nombre,i,x in sectores():
        if i not in ids:continue
        assert cabecera['sha256_caras_con_normales_y_color'][str(i)]==hashlib.sha256(x.tobytes()).hexdigest()
        v,d,S=extraer_xyz(x)
        assert abs(sum(S)-huella(i).area)<.00039
        a=color(i,eco,foto);rgb,calido=tono(a)
        pendiente,clave,controles=proyecto(v,d,S,calido)
        assert len(clave)==len(v)
        superficies=S[clave>0].sum()
        sup+=sum(S);tejas+=superficies
        resumen.update(dict(partes=1,caras=len(x)//3,cara_cubierta=len(v),caras_teja=int(sum(clave>0)),
             planos=len(pendiente),partes_teja=int(bool(pendiente))))
        detalle.append(dict(id=i,sector=nombre,lecturas=a,area_m2=round(sum(S),5),teja_m2=round(superficies,5),
          planos=controles,rgb=rgb,coef=round(calido,3)))
        lotes[i]=[len(x)//3,len(v),rgb,pendiente,base64.b64encode(clave).decode('ascii')]
    assert resumen['partes']==cabecera['partes'] and resumen['caras']==cabecera['triangulos'] and set(lotes)==ids
    (destino/'Tonos.json').write_text(json.dumps(lotes,sort_keys=True,separators=(',',':'))+'\n')
    informe=dict(resumen,archivo=cabecera['archivo'],geometria=cabecera['sha256'],superficie_m2=round(sup,3),teja_m2=round(tejas,3),sha256=sha(destino/'Tonos.json'))
    escribir(destino/'Orientaciones.json',dict(informe,detalle=detalle))
    print(informe)
if __name__=='__main__':
    levantar(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else casa/'Casco')
