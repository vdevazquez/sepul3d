"""Una capa versionada y reversible para Three.js, Blender y la visita.
La estructura binaria es compatible con los vértices 1/256 cm del hito 06.
La tabla adjunta separa las medianeras verticales del último triángulo de cubierta.
"""
from contacto import *
from publicar import guardar
import base64,zstandard,struct,csv
def empaquetar(datos):
    entradas=[];posiciones=[];zgt=[];indices=[];entrada_2=[]
    for i,v,t,l,piso,rgb in datos:
        assert len(v)<65535 and len(t)<65535
        # Unidades de 1/256 de centímetro relativas al primer vértice, cuantificado a la misma unidad.
        # La geometría matemática sigue en Mallas.json y se comprueba la cuantificación.
        zgt.append(np.rint(v[:,2]*100).astype('<i2'))
        xy=np.rint(v[:,:2]*25600).astype(np.int32)
        assert np.max(abs(xy/25600-v[:,:2]))<1e-8, (i,np.max(abs(xy/25600-v[:,:2])))
        posiciones.append(np.diff(xy,axis=0,prepend=xy[:1]))
        tri=np.vstack((t,np.c_[l,-np.ones(len(l),dtype=int)]))
        indices.append(tri)
        entradas.append(struct.pack('<HHHHiihhBBB',i,len(v),len(t),len(l),int(xy[0,0]),int(xy[0,1]),int(round(piso*100)),int(np.median(zgt[-1])),*rgb))
        entrada_2.append(zgt[-1]-int(np.median(zgt[-1])))
    cabecera=struct.pack('<HHII',2,len(datos),sum(map(len,zgt)),sum(map(len,indices)))
    flujo=bytearray(cabecera+b''.join(entradas))
    def columnas(q):
        return np.ascontiguousarray(q).view(np.uint8).reshape((len(q),-1)).T.copy().tobytes()
    flujo+=columnas(np.vstack(posiciones).astype('<i4'))
    flujo+=columnas(np.concatenate(entrada_2).astype('<i2'))
    flujo+=columnas(np.vstack(indices).astype('<u2'))

    return bytes(flujo)
def tono(d):
    # La ortofoto y los ecos de ajuste se conservan también sin mezcla en el informe.
    a,b=np.array(d['orto']),np.array(d['retorno'])
    n1,n2=d['puntos'];x,y=d['calido']
    if n1<5 and n2<5:return [175,155,138],0
    if n1<5:a=b.copy()
    if n2<5:b=a.copy()
    u=a*.63+b*.37
    # Tinte de apoyo, con el nivel de luz limitado para reducir sombras duplicadas.
    coef=min(1.,max(0.,(.63*x+.37*y-.29)/.42))
    lum=u@[.299,.587,.114]
    u*=np.clip(lum,119,189)/max(lum,20)
    if n2<5 or n1<12 or max(d['verde'])>.31:coef=0.
    return np.clip(np.rint(u),9,245).astype(int).tolist(),coef
def generar(origen,destino,letras='BDEF'):
    total,estado,audit=participantes(origen,letras)
    coef=leer(origen/'F/Tonos.json')
    contacto=leer(destino/'Contacto.json')
    datos=[];det=[];registro=[];s=Counter();c=Counter();teja=0.;area_total=0.;visibles=0
    excluido={};privadas=regiones()[2]
    control={}
    for i,e in sorted(total.items()):
        p=huella(i);u=audit[i];ver=contacto[str(i)]
        if ver['separacion_m']<.38 or abs(ver['desvio_planta_m2'])>.000028*p.length:
            excluido[i]='Holgura o proyección de planta';continue
        assert i not in privadas
        v,t,l=[np.array(e[k])for k in ('xyz','caras','borde')]
        suelo=min(e['piso'],np.floor((ver['z_min']-.48)*100)/100)
        altas=np.asarray(e['faldon'])
        G=np.asarray(u['planos'])
        assert len(t)==len(altas)and max(altas)<len(G)
        for vert,idx in zip(t,altas):
            assert max(abs(matriz(v[vert])@G[idx]-v[vert,2]))<.022
        z=np.linalg.norm(G[:,:2],axis=1)
        n_paredes=len(e.get('medianeras',[]))
        rgb,calido=tono(coef[str(i)])
        # Teja como hipótesis si coinciden orientación y color.
        hip=calido*np.clip((z-.137)/.065,0.,1.)*np.clip((1.12-z)/.179,0.,1.)
        hip=np.where(hip>.12,hip,0.)
        planos=np.c_[np.rint(G[:,:2]*100000),np.rint(hip*1000)].astype(int).tolist()
        medidas=v[t,:2]
        sup=.5*np.linalg.det(medidas[:,1:]-medidas[:,0:1])
        assert min(sup)>0
        uso=float(sup[np.rint(hip[altas]*1000)>0].sum())
        teja+=uso;area_total+=p.area
        if n_paredes:t=np.vstack([t,np.array(e['medianeras'])])
        datos.append((i,v,t,l,suelo,rgb))
        det.append([i,n_paredes,planos,altas.tolist()])
        control[i]=e
        s[estado[i]]+=p.area;c[estado[i]]+=1
        if uso>0:visibles+=1
        registro.append(dict(id=i,grupo=estado[i],area=round(p.area,4),m2_compatibles_con_teja=round(uso,4),
            planos=len(G),triangulos=len(t)-n_paredes,medianeras=n_paredes,auxiliares=u.get('auxiliares',{}),
            anexos=len(u.get('regla',{}).get('anexos',[])),luz_m=ver['separacion_m'],contactos=ver['pares'],ajuste=coef[str(i)]))
    flujo=empaquetar(datos)
    prueba=decodificar.techos(flujo)
    for i,v,t,l,suelo,rgb in datos:
        w,r,k,z,c0=prueba[i]
        assert np.max(abs(v-w))<1e-8 and np.array_equal(t,r) and np.array_equal(l,k)
        assert abs(z-suelo)<1e-9 and list(c0)==rgb
    def codificar(b):
        z=zstandard.ZstdCompressor(level=18).compress(b)
        assert zstandard.ZstdDecompressor().decompress(z)==b
        return base64.b64encode(z).decode('ascii')
    capa={'Cubiertas':codificar(flujo),'Planos':codificar(json.dumps(det,separators=(',',':')).encode('ascii'))}
    file=destino/'Capa.json'
    file.write_text(json.dumps(capa,separators=(',',':'))+'\n')
    sal=dict(piezas=len(datos),revisadas=c,m2={j:round(h,4)for j,h in s.items()},m2_totales=round(area_total,3),descartes=excluido,
        m2_teja=round(teja,3),partes_con_teja=visibles,planos=sum(x['planos']for x in registro),triangulos=sum(x['triangulos']for x in registro),
        medianeras=sum(x['medianeras']for x in registro),anexos=sum(x['anexos']for x in registro),testigos=sum(contacto[str(i)]['testigos']for i in control),
        holgura_minima=min(x['luz_m']for x in registro),sha256=sha(file),bytes=file.stat().st_size)
    print(sal)
    escribir(destino/'Resumen.json',sal)
    escribir(destino/'Inventario.json',registro)
    escribir(destino/'Mallas.json',list(control.values()))
    escribir(destino/'Indices.json',[r['id']for r in registro])
if __name__=='__main__':generar(*map(Path,sys.argv[1:3]),*sys.argv[3:4])
