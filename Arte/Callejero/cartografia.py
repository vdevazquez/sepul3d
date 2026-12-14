"""Generar y releer la cartografía de campo. /usr/bin/python3 cartografia.py
Para el identificador de calle, unir por id con el fichero separado de OSM.
"""
from pathlib import Path
import math,sys,hashlib,csv,json,tempfile,os,sqlite3
from osgeo import ogr,osr,gdal
gdal.UseExceptions()
ogr.UseExceptions()
gdal.SetConfigOption('OGR_CURRENT_DATE','2026-12-14T00:00:00.000Z')
carpeta=Path(__file__).resolve().parent
raiz=carpeta.parents[1]
g=carpeta.parent/'Geometria'
base=raiz/'BaseOriginal/Base_Sepulveda'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def tabla(n):
    with (g/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=';'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
M=leer(base/'Volumenes_Catastro.json')
F=tabla('Frentes')
T=tabla('Tomas')
V=tabla('Vias_candidatas_OSM')
C=leer(g/'Opticas.json')
W=leer(base/'Calles_OSM.json')
reg=leer(raiz/'PrototipoWeb/registro.json')
assert reg['registro_sha256']==sha(g/'Frentes.csv')
puntos={'F%04d-%02d-%03d'%tuple(r[:3]):r[10]if len(r)>10 else [] for r in reg['filas']}
ref=osr.SpatialReference()
ref.ImportFromEPSG(25830);ref.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
def punto(x,y,z=None):
    if z is None:q=ogr.Geometry(ogr.wkbPoint);q.AddPoint_2D(float(x),float(y))
    else:q=ogr.Geometry(ogr.wkbPoint25D);q.AddPoint(x,y,z)
    return q
def linea(q,t=ogr.wkbLineString):
    geom=ogr.Geometry(t)
    for x,y in q:geom.AddPoint_2D(437250+x,4572050+y)
    return geom
def huellas():
    for i,(plantas,anillos) in enumerate(M):
        a=ogr.Geometry(ogr.wkbPolygon)
        for pol in anillos:
            cont=linea(pol,ogr.wkbLinearRing)
            cont.CloseRings()
            a.AddGeometry(cont)
        yield a,('Parte_%04d'%i,plantas,a.GetArea(),int(a.IsValid()))
def frentes():
    for r in F:
        i,j,h=map(int,r['id'][1:].split('-'));a=M[i][1][j]
        seg=linea([a[h],a[(h+1)%len(a)]])
        assert abs(seg.Length()-float(r['ancho_m']))<.00051
        yield seg,(r['id'],r['parte'],r['estado'],r['sector'],seg.Length(),float(r['azimut_exterior_deg']),
          *[float(r[k]) if r[k]else None for k in ('cota_inicial_MDT_m','cota_final_MDT_m','cota_ensayo2025_A_m','cota_ensayo2025_B_m')],
          r['huecos_por_planta'],r['singulares'],r['foto_de_control'],r['fecha_foto'],r['licencia_foto'],r['discrepancias'],', '.join(puntos[r['id']]))
def tomas():
    for t in T:
        yield punto(t['E_control_sugerido'],t['N_control_sugerido']),(t['id'],t['parte'],float(t['Z_lente_sugerida_2025_m']),float(t['azimut_cam_grados']),t['guion'],t['precaucion'])
def opticas():
    for id,r in C.items():
        e,n,z=r['xyz'];a,b,c=r['frente']
        yield punto(437250+e,4572050+n,900+z),(id,r['nombre'],r['focal_mm'],math.degrees(math.atan2(a,b))%360,math.degrees(math.asin(min(1,max(-1,c)))),r['altura_m'])
def viales():
    for n,tip,x,pu,tun,k in W:
        yield linea(x),(str(k),n,tip,str(pu),str(tun))
def vinculos():
    for t in V:
        yield punto(t['E_control'],t['N_control']),(t['id'],t['nombre_candidato'],t['OSM'],t['tipo'],float(t['distancia_m']),t['aviso'])
DG='Dirección General del Catastro 40227 · 21/08/2026 · Derivación sin carácter oficial.'
LIC='IGN, MDT05 y LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es'
OS='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright'
tipos={'s':ogr.OFTString,'d':ogr.OFTReal,'i':ogr.OFTInteger}
def guardar(nombre,capas,d):
    f=d/(nombre+'.gpkg')
    datos={}
    driver=ogr.GetDriverByName('GPKG')
    ds=driver.CreateDataSource(str(f),options=['VERSION=1.3'])
    for n,gen,t,attr,nota in capas:
        layer=ds.CreateLayer(n,srs=ref,geom_type=t,options=['SPATIAL_INDEX=YES','DESCRIPTION='+nota])
        campos=[]
        for par in attr.split():
            nom,tipo=par.split(':')
            layer.CreateField(ogr.FieldDefn(nom,tipos[tipo]))
            campos.append(nom)
        layer.StartTransaction()
        total=0;bad=0;sumas=0
        for geo,valores in gen():
            assert len(valores)==len(campos)
            rec=ogr.Feature(layer.GetLayerDefn())
            for k,v in zip(campos,valores):
                if v is not None:rec.SetField(k,v)
            rec.SetGeometry(geo)
            layer.CreateFeature(rec)
            rec=None
            bad+=not geo.IsValid()
            if t==ogr.wkbLineString:sumas+=geo.Length()
            if t==ogr.wkbPolygon:sumas+=geo.GetArea()
            total+=1
        layer.CommitTransaction()
        datos[n]={'filas':total,'no_validas':bad,'geom':t,'suma_longitud_o_area':sumas}
        layer=None
    ds=None
    with sqlite3.connect(f)as c:
        assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        assert c.execute('PRAGMA foreign_key_check').fetchall()==[]
        assert {k[0]for k in c.execute('SELECT DISTINCT srs_id FROM gpkg_geometry_columns')}=={25830}
    ds=ogr.Open(str(f),0)
    for n,gen,t,attr,nota in capas:
        layer=ds.GetLayerByName(n)
        assert layer.GetFeatureCount()==datos[n]['filas']
        assert layer.GetSpatialRef().GetAuthorityCode(None)=='25830'
        k=n_diff=0
        for obj,(geom,vals)in zip(layer,gen(),strict=True):
            actual=obj.GetGeometryRef()
            assert actual.ExportToWkb()==geom.ExportToWkb()
            assert len(vals)==obj.GetFieldCount()
            n_diff+=sum(int(obj.GetField(j)!=v) for j,v in enumerate(vals))
            k+=1
        assert n_diff==0 and k==datos[n]['filas'],(n,n_diff)
        datos[n]['recuperadas']=k
        datos[n]['atributos_diferentes']=n_diff
        datos[n]['envolvente']=layer.GetExtent()
        layer=None
    ds=None
    dest=carpeta/f.name;os.replace(f,dest)
    return {'nombre':f.name,'sha256':sha(dest),'bytes':dest.stat().st_size,'capas':datos}
if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=carpeta)as tmp:
        result={'gdal':gdal.VersionInfo('RELEASE_NAME'),'epsg':25830,'archivos':[
            guardar('Sepulveda',[
             ('huellas',huellas,ogr.wkbPolygon,'parte:s plantas:i area_m2:d valida:i',DG),
             ('frentes',frentes,ogr.wkbLineString,'id:s parte:s estado:s sector:s ancho_m:d azimut:d mdt_a:d mdt_b:d z2025_a:d z2025_b:d huecos:s singulares:s control:s fecha:s licencia:s discrepancias:s vistas:s',DG+' '+LIC),
             ('camaras',opticas,ogr.wkbPoint25D,'id:s nombre:s focal_mm:d azimut:d elevacion:d altura_m:d','Cámaras virtuales de Blender en metros. Suelo de ensayo. '+LIC)],
              Path(tmp)),
            guardar('Vias_OSM',[
             ('ejes',viales,ogr.wkbLineString,'id_osm:s nombre:s tipo:s puente:s tunel:s',OS),
             ('candidatas',vinculos,ogr.wkbPoint,'id:s via:s id_osm:s tipo:s distancia_m:d aviso:s','Correspondencia inferida. '+OS+' '+DG),
             ('tomas',tomas,ogr.wkbPoint,'id:s parte:s z_lente_m:d azimut:d guion:s precaucion:s','Propuesta de inspección. Comprobar el acceso y la seguridad in situ. '+OS+' '+LIC)],
              Path(tmp))]}
    for f in result['archivos']:print(f['nombre'],[(k,v['filas'],v['no_validas']) for k,v in f['capas'].items()])
    (carpeta/'SIG.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
