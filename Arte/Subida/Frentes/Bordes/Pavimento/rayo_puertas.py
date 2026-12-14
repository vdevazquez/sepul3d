"""Cruza los píxeles del juego con los triángulos del GLB y el suelo de geo.js.
La lectura no incluye los otros edificios, vegetación u objetos móviles.
"""
from portales import *
from sitio import A
def toma():
    pp=json.loads((R/'Vistas_portico.json').read_text())
    pk=json.loads((R/'Prueba_Three_nativo.json').read_text())
    assert pp['sha256']==pk['copia_html_sha256']
    assert pp['sha_glb']==sha256(ARCHIVO.read_bytes()).hexdigest()
    lista={i['nombre']:i['pose']for i in pp['tomas']}
    lista.update({i['id']:i['pose'] for i in pk['tomadas']})
    w,h=pp['tamano']
    assert [w,h]==pk['tamano']
    foco=.5*h/np.tan(.5*np.deg2rad(pp['camara']))
    muestras={'Levante':[(650,461,'punta gris'),(645,479,'dorso'),(503,510,'contacto'),(369,540,'margen izquierdo'),(446,426,'base reja'),(685,377,'banda')],
              'Reja_E':[(473,535,'bajo reja'),(956,427,'costado'),(344,330,'zocalo')],
              'Suelo_O':[(501,275,'umbral'),(575,400,'acera'),(635,330,'esquina'),(367,295,'apoyo')],
              'PI47':[(478,273,'punta gris'),(378,297,'frente reja'),(480,294,'dorso bajo'),
                       (600,224,'banda inferior'),(578,81,'vano sur'),(765,79,'vano oriental'),(681,312,'pie pilastra')]}
    rayos=[]
    for id,tomas in muestras.items():
        x,y,z,a,b=lista[id]
        sa,ca,sb,cb=np.sin(a),np.cos(a),np.sin(b),np.cos(b)
        for i,j,titulo in tomas:
            u,v=(i+.5-w*.5)/foco,(h*.5-j-.5)/foco
            frente=np.array([sa*cb,ca*cb,sb])
            vv=frente+u*np.array([ca,-sa,0])+v*np.array([-sa*sb,-ca*sb,cb])
            rayos.append(dict(id=id,nombre=titulo,pixel=[i,j],cam=[x,y,z],v=vv.tolist()))
    return pp,rayos
def edificio(T,o,v):
    a=T[:,0];e=T[:,1]-a;f=T[:,2]-a;d=o-a
    cruz=np.cross(v,f);den=np.einsum('ij,ij->i',cruz,e)
    mask=abs(den)>1.e-11
    dx=np.where(mask,den,1.)
    x=np.einsum('ij,ij->i',cruz,d)/dx
    y=np.cross(d,e)
    z=y@v/dx
    t=np.einsum('ij,ij->i',y,f)/dx
    ok=mask&(x>=0)&(z>=0)&(x+z<=1.)&(t>.052)
    return float(t[ok].min())if ok.any()else np.inf
def evaluar(w):
    pp,rayos=toma()
    suelo=json.loads(subprocess.run(['node','rayo_puertas.mjs'],input=json.dumps(rayos),cwd=R,text=True,check=True,capture_output=True).stdout)
    T=np.concatenate([t for t,k in A.lote(ARCHIVO,[],False)])
    out=[]
    for i,j in zip(rayos,suelo):
        a=np.array(i['cam']);v=np.array(i['v'])
        t=edificio(T,a,v)
        g=j['t'] if j else np.inf
        assert np.isfinite(min(t,g))
        p=a+min(t,g)*v
        cuerpo=t<g
        r=dict(vista=i['id'],nombre=i['nombre'],pixel=i['pixel'],tipo='templo' if cuerpo else 'suelo',xyz=p.round(4))
        if not cuerpo:
            d=norma(w.xy-p[:2])
            u=(w.c==2);k=np.argmin(d+np.where(u,0.,999.))
            alto=abs(w.z-p[2])<.6
            r.update(grados=q(j['grado']),obstaculo=j['obstaculo'],
                distancia_a_suelo_m=q(d[k]),eco_mas_proximo=w.v[k,:3].round(5),suelo_menos_eco_m=q(p[2]-w.z[k]),
                radio_50cm=w.clase((d<.50)&alto),radio_100cm=w.clase((d<1.)&alto))
        print(i['id'],r['nombre'],r['tipo'],p.round(3),r.get('grados'),r.get('distancia_a_suelo_m'),r.get('obstaculo'))
        out.append(r)
    return dict(sha_html=pp['sha256'],sha_glb=pp['sha_glb'],alcance='Rayos desde la cámara registrada de AN3. Solo geometría del templo y suelo. Ángulo local de la malla por derivada central de 1 cm. Los radios observan ecos con diferencia de altura menor de 60 cm.',muestras=out)
if __name__=='__main__':
    f=evaluar(Nube(sys.argv[1]))
    if '--guardar'in sys.argv:guardar('Rayos_portico.json',f)
