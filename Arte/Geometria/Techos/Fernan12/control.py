"""Control del GLB publicado sin necesidad de nubes ni Blender."""
from pathlib import Path
import numpy as np,hashlib,struct,json
here=Path(__file__).resolve().parent
g=here.parents[1]
def q(a):return np.round(np.percentile(a,[0,5,50,95,100]),5).tolist()
def hash_fichero(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
# glTF exportado por Blender, con transformación de nodos exclusivamente por traslación.
tipos={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
longitudes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def glb(file):
    raw=file.read_bytes()
    magic,version,total,chunk,key=struct.unpack_from('<4sIII4s',raw,0)
    assert magic==b'glTF' and version==2 and total==len(raw) and key==b'JSON'
    header=json.loads(raw[20:20+chunk])
    length,kind=struct.unpack_from('<I4s',raw,20+chunk)
    assert kind==b'BIN\x00'
    start=28+chunk
    def leer_campo(i):
        attr=header['accessors'][i]
        source=header['bufferViews'][attr['bufferView']]
        tipo=np.dtype(tipos[attr['componentType']])
        n=longitudes[attr['type']]
        pos=start+source.get('byteOffset',0)+attr.get('byteOffset',0)
        valores=np.ndarray((attr['count'],n),dtype=tipo,buffer=raw,offset=pos,strides=(source.get('byteStride',n*tipo.itemsize),tipo.itemsize))
        if attr.get('normalized'):valores=valores/np.iinfo(tipo).max
        return valores
    chunks=[]
    for nd in header['nodes']:
        if 'mesh' not in nd:continue
        assert 'matrix' not in nd and nd.get('rotation',[0,0,0,1])==[0,0,0,1] and nd.get('scale',[1,1,1])==[1,1,1]
        trans=np.array(nd.get('translation',[0,0,0]),float)
        for p in header['meshes'][nd['mesh']]['primitives']:
            assert p.get('mode',4)==4
            attributes=p['attributes']
            assert set(['POSITION','NORMAL','TEXCOORD_0','COLOR_0']).issubset(attributes)
            orig,nor,uv,col=(leer_campo(attributes[k])for k in ['POSITION','NORMAL','TEXCOORD_0','COLOR_0'])
            xyz=(orig.astype(float)+trans)[:,[0,2,1]]*[1.,-1.,1.]
            vnor=nor[:,[0,2,1]]*[1.,-1.,1.]
            assert np.isfinite(np.c_[xyz,vnor,uv,col]).all()
            indic=leer_campo(p['indices']).reshape((-1,3))
            tri=xyz[indic]
            n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            aus=np.linalg.norm(n,axis=1)
            assert aus.min()>1.e-10
            n/=aus[:,None]
            coseno=(n[:,None,:]*vnor[indic]).sum(2)
            # Las direcciones se calculan por cara y se almacenan en float.
            assert np.min(coseno)>.999,(nd['name'],float(coseno.min()))
            edge=np.linalg.norm(np.roll(tri,1,axis=1)-tri,axis=2)
            tex=uv[indic].astype(float)
            redge=np.linalg.norm(np.roll(tex,1,axis=1)-tex,axis=2)
            d=np.abs(edge-redge)
            name=header['materials'][p['material']]['name']
            chunks.append((tri,name,dict(material=name,n=len(indic),n_xyz=len(xyz),
                         area_minima_m2=round(float(aus.min()*.5),9),cota_m=q(xyz[:,2]),dot_normal=round(float(coseno.min()),8),
                         max_discrepancia_uv_m=round(float(d.max()),8))))
    return chunks
def comprobar_topologia(tris):
    # Se sueldan solo copias por normales y UV distintas.
    _,rev=np.unique(np.round(tris.reshape(-1,3),7),axis=0,return_inverse=True)
    t=rev.reshape((-1,3))
    e1=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    _,count=np.unique(np.sort(e1,axis=1),axis=0,return_counts=True)
    return dict(lados_unicos=len(count),incidencia_uno=int((count==1).sum()),incidencia_mayor_dos=int((count>2).sum()))

def comprobar():
    f=g/'Cubierta571_ensayo.glb'
    m=json.loads(f.with_suffix('.json').read_text())
    assert m['sustituye_visual']==[571] and m['sobre_parte']==[]
    assert hash_fichero(f)==m['sha256']
    assert hash_fichero(f.with_suffix('.blend'))==m['blend_sha256']
    assert hash_fichero(g/m['archivo_malla'])==json.loads((g/m['fichero_control']).read_text())['lotes']['B']
    datos=glb(f)
    q=[]
    for faces,tag,control in datos:
        control.update(comprobar_topologia(faces))
        assert not control['incidencia_uno'] and not control['incidencia_mayor_dos']
        assert control['dot_normal']>.99999 and control['max_discrepancia_uv_m']<.00002
        control['xyz_sha256']=hashlib.sha256(faces.astype('<f8').tobytes()).hexdigest()
        q.append(control)
    assert len(q)==m['malla']['primitivas']==2 and sum(r['n']for r in q)==m['malla']['triangulos']==4872
    reg={'sha256':m['sha256'],'primitivas':q,
         'criterio':'Cada primitiva se controla por separado. Unir los dos sólidos por posición fusionaría las aristas en contacto debajo de la cubierta.'}
    return reg
if __name__=='__main__':
    data=comprobar()
    print(data)
    (here/'ControlGLB571.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
