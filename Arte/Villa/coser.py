"""Una superficie métrica continua para el montaje. No interpola las cuestas.
Ejecutar tras puente.mjs con Python y NumPy. Los índices de caras se agrupan
por procedencia. Las dos máscaras de techo son solo una operación visual.
"""
import json,numpy as np,sys,hashlib,time
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Geometria'))
import terreno
def leer(p):return json.loads(Path(p).read_bytes())
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def salvar(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def central(v,f,m):
    r=np.abs(v[:,:2]).max(axis=1)
    keep=(r[f]<=152.5).all(axis=1)
    f=f[keep];m=m[keep]
    # Retirar cada celda exactamente una vez. Las costuras de las dos
    # aceras de Alfonso VI llegan a la misma retícula urbana original.
    bandas=[leer(src/z/'Calzada.json') for z in ('Ortigales','Pares')]
    celdas=[tuple(p)for b in bandas for p in b['celdas']]
    assert len(set(celdas))==len(celdas)
    i,j=np.array(celdas,int).T
    retiro=np.zeros((610,610),bool)
    retiro[i,j]=True
    x,y=np.mean(v[f,:2],axis=1,dtype=float).T
    u,w=np.floor(305-2*y).astype(int),np.floor(305+2*x).astype(int)
    validas=(u>=0)&(w>=0)&(u<610)&(w<610)
    guarda=np.ones(len(f),bool)
    guarda[validas]=~retiro[u[validas],w[validas]]
    assert (~guarda).sum()==2*len(i)
    pts=[];caras=[];h=len(v)
    for b in bandas:
        p=np.asarray(b['vertices'],dtype='<f4')
        t=np.asarray(b['triangulos'],dtype='<i4')
        assert t[:,:3].min()>=0 and t[:,:3].max()<len(p)
        pts.append(p);caras.append(t+[h,h,h,0]);h+=len(p)
    p=np.concatenate(pts)
    t=np.concatenate(caras).astype('<i4')
    return np.r_[v,p],np.r_[f[guarda],t[:,:3]],np.r_[m[guarda],t[:,3]]
def extraer(d,n):
    v=np.fromfile(d/(n+'.xyz'),'<f4').reshape(-1,3)
    f=np.fromfile(d/(n+'.tri'),'<i4').reshape(-1,3)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    return v,f,np.zeros(len(f),'<i4')
def costura(v,f,m):
    # La retícula interior llega cada 50 cm y la exterior cada 125.
    # Incorporar todos sus extremos sin cambiar ninguna arista compartida.
    # Para un triángulo con dos lados en el borde se usa un abanico al baricentro.
    a=152.5
    exterior=(np.max(np.abs(v[:,:2]),axis=1)==a)
    marcados=np.flatnonzero(exterior[f].sum(axis=1)>=2)
    extra=[];caras=[];tipos=[]
    cambios=[]
    aristas=0
    def nuevo(p):
        extra.append(p)
        return len(v)+len(extra)-1
    for i in marcados:
        q=f[i]
        t=v[q].astype(float)
        perfil=[]
        for k in range(3):
            perfil.append(q[k])
            if not (exterior[q[k]] and exterior[q[(k+1)%3]]):continue
            u,w=t[k],t[(k+1)%3]
            for j in [0,1]:
                if abs(u[j])!=a or w[j]!=u[j]:continue
                l,r=round(u[1-j]*4),round(w[1-j]*4)
                for b in range(l+np.sign(r-l),r,np.sign(r-l)):
                    if b%2==0 or b%5==0:
                        perfil.append(nuevo(u+(w-u)*((b-l)/(r-l))))
                        aristas+=1
        if len(perfil)<4:continue
        cambios.append(i)
        c=nuevo(np.mean(t,axis=0))
        for b,p in zip(perfil,perfil[1:]+perfil[:1]):
            caras.append((b,p,c));tipos.append(m[i])
    if not extra:return (v,f,m),0
    keep=np.ones(len(f),bool);keep[cambios]=False
    v=np.r_[v,np.asarray(extra,dtype='<f4')]
    f=np.r_[f[keep],np.asarray(caras,dtype='<i4')]
    m=np.r_[m[keep],np.asarray(tipos,dtype='<i4')]
    return (v,f,m),aristas
def compartir(lotes):
    P=[];F=[];M=[];nv=0
    for v,f,m in lotes:
        P.append(v);F.append(f+nv);M.append(m)
        nv+=len(v)
    v=np.concatenate(P).astype('<f4',copy=False);v[v==0]=0
    f=np.concatenate(F).astype('<i4',copy=False)
    m=np.concatenate(M).astype('<i4',copy=False)
    used=np.zeros(len(v),bool);used[f.ravel()]=True
    ids=np.flatnonzero(used)
    # Las coordenadas de planta no se redondean ni se agrupan por tolerancia.
    # Una sola cota por cada planta, salvo dos caras verticales si existieran.
    keys=np.ascontiguousarray(v[ids,:2]).view('<u8').ravel()
    _,k,inv=np.unique(keys,return_index=True,return_inverse=True)
    inv=inv.ravel();p=v[ids[k]]
    err=np.abs(v[ids,2]-p[inv,2])
    if err.max()>.00002:
        malas=np.flatnonzero(err>.00002)
        print('Diferencias',len(malas),v[ids[malas[:6]]],p[inv[malas[:6]]],flush=True)
    assert err.max()<.00002
    select=np.zeros(len(v),np.int32)
    select[ids]=inv
    return (p,select[f],m),dict(duplicados=len(ids)-len(p),desfase_maximo_m=float(err.max()))
def control(v,f,r=2497.5,huecos=None):
    # Una arista y su opuesta solo pueden aparecer una vez. Los bordes
    # de la sección exterior quedan abiertos a propósito.
    p=v[:,:2].astype(float)
    q=p[f[:,0]];u=p[f[:,1]]-q;w=p[f[:,2]]-q
    sup=(u[:,0]*w[:,1]-u[:,1]*w[:,0])*.5
    area=float(sup.sum())
    print('Malla',len(v),len(f),area,float(sup.min()),flush=True)
    assert sup.min()>0
    del u,w,q,p
    n=len(v)
    ar=np.concatenate([f[:,j].astype(np.int64)*n+f[:,(j+1)%3]for j in range(3)])
    # La suma codifica ambos sentidos y deja bit libre para la dirección.
    i=ar//n;j=ar%n
    clave=(np.minimum(i,j)*n+np.maximum(i,j))*2+(i<j)
    del i,j,ar
    clave.sort()
    assert np.all(clave[1:]!=clave[:-1])
    pares=((clave[:-1]^1)==clave[1:])
    sin=clave[~(np.r_[pares,False]|np.r_[False,pares])]//2
    i,j=sin//n,sin%n
    radio=np.max(np.abs(v[:,:2]),axis=1)
    borde=(radio[i]==r)&(radio[j]==r)
    vacios=len(i)-int(borde.sum())
    if vacios:
        muestras=np.c_[v[i[~borde]],v[j[~borde]]]
        print('Aristas de recorte',vacios,flush=True)
        assert huecos is not None
        # Cada lado abierto de la visual debe quedar dentro de un triángulo
        # realmente retirado bajo las dos cubiertas. Se prueban ambos extremos.
        hp,hf=huecos
        contorno=hp[hf,:2].astype(float)
        paso=np.roll(contorno,-1,axis=1)-contorno
        ok=np.ones((len(muestras),len(hf)),bool)
        for t in (0,3):
            ds=muestras[:,None,None,t:t+2]-contorno
            lado=ds[:,:,:,1]*paso[:,:,0]-ds[:,:,:,0]*paso[:,:,1]
            ok&=(lado>-.000012).all(axis=2)
        assert ok.any(axis=1).all(),muestras[~ok.any(axis=1)][:4]
    if huecos is None:assert vacios==0 and abs(area-(2*r)**2)<.00001
    jr={}
    for d,objetivo in [(152.5,2928),(747.5,4784)]:
        cnt=0
        for k in range(3):
            a=f[:,k];b=f[:,(k+1)%3]
            candidatos=(radio[a]==d)&(radio[b]==d)
            aa=v[a[candidatos],:2];bb=v[b[candidatos],:2]
            cnt+=int(((aa==bb)&(np.abs(aa)==d)).any(axis=1).sum())
        assert cnt==2*objetivo,(d,cnt,objetivo)
        jr[str(d)]=cnt//2
    return dict(vertices=len(v),triangulos=len(f),area_m2=area,area_minima_m2=float(sup.min()),
        pares_por_perimetro=jr,contorno=int(borde.sum()),interiores_sin_pareja=vacios,comprobados_en_recorte_de_tejado=vacios)
def preparar(d):
    d=Path(d)
    info=leer(d/'Puente.json')
    for k,h in info['archivos'].items():assert sha(d/k)==h,k
    ctrl=dict(puente=info,formato='E menos 437250, N menos 4572050, cota menos 900. Metros. Los abanicos de triángulos del borde solo subdividen los planos del original. Se muestran dos recortes de techo con los mismos contornos que el navegador.')
    v,f,meta,labels=terreno.terrain()
    c0,n=costura(*central(v,f,labels))
    e,a=costura(*extraer(d,'Exterior'))
    b=extraer(d,'Cuenca')
    print('Borde',n,a,flush=True)
    ctrl['nuevos_vertices_de_borde']=[n,a]
    superficies,t=compartir([c0,e,b])
    ctrl['fisica']=dict(**t,**control(*superficies[:2]))
    del superficies,c0
    v1,f1,m,backup=terreno.presentacion(v,f,meta,labels)
    del v,f
    c,n1=costura(*central(v1,f1,m))
    assert n==n1
    ctrl['oculta']=meta['presentacion']
    lotes=[c,e,b]
    (p,q,mat),ajuste=compartir(lotes)
    ctrl['capas']={k:len(l[1])for k,l in zip(['Centro','Villa','Cuenca'],lotes)}
    ctrl['visible']=dict(**ajuste,**control(p,q,huecos=backup))
    assert abs(ctrl['fisica']['area_m2']-ctrl['oculta']['area_oculta_total_m2']-ctrl['visible']['area_m2'])<.00005
    archivos={}
    for nombre,contenido in [('XYZ',p),('Triangulos',q),('Tipos',mat),('FisicaXYZ',backup[0]),('FisicaTri',backup[1])]:
        path=d/('Lienzo_'+nombre+'.bin')
        contenido.astype('<f4' if 'XYZ'in nombre else '<i4').tofile(path)
        archivos[path.name]=sha(path)
    ctrl['archivos']=archivos
    salvar(d/'Lienzo.json',ctrl)
    print(ctrl['fisica'],ctrl['visible'])
if __name__=='__main__':preparar(sys.argv[1])
