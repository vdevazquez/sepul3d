"""Convierte los nueve controles físicos del prototipo en historias para el lector nativo.
Se conserva un resumen de contraste independiente de la reconstrucción en C++.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import struct
import sys

raiz=Path(__file__).resolve().parents[2]

def generar_puntos():
    origen=raiz/'Pruebas'/'Mision'/'Partidas'
    archivos=sorted(origen.glob('[0-9][0-9]_*.json'))
    claves=(raiz/'Source'/'Sepulveda'/'Nucleo'/'Claves.h').read_text(encoding="utf-8")
    def nombres(grupo):return re.findall('"([A-Za-z0-9]+)"',claves.split(grupo+'[] = {')[1].split('};')[0])
    sitios,acciones=nombres('Sitios'),nombres('Acciones')
    personas=sitios[:7]
    finales=['abierta','publica','privada','silencio']
    carga=['corral','mula','horno']
    assert len(archivos)==9
    salida=bytearray(struct.pack('<4sII',b'PUN2',3,len(archivos)))
    def mascara(ids): return sum(1<<personas.index(k) for k in ids)
    def tiempo(s): return (s['dia']-1)*1440+math.floor(s['minuto'])-540
    fichas=[]
    for indice,ruta in enumerate(archivos,1):
        assert int(ruta.name[:2])==indice
        d=json.loads(ruta.read_text(encoding='utf-8'))
        assert d['version']==2 and d['entry']==-1
        s=d['s']
        h=s['historial']
        assert s['version']==1 and s['escena']=='calle' and len(h)==s['revision'] and not s['visitaNocturna']
        datos=[*d['p'],*d['m'],d['a'],d['yaw'],d['pitch'],d['zoom'],d['ma'],s['minuto']%1,d['t']]
        assert len(datos)==11 and all(math.isfinite(x) for x in datos)
        salida.extend(struct.pack('<III11f',indice,int(d['lab']),len(h),*datos))
        caminantes=[d.get('rondaLope'),*(d.get('paseo') or [None,None])]
        assert len(caminantes)==3
        for i,k in enumerate(caminantes):
            if k is None:
                salida.extend(struct.pack('<I4f',0,0.,0.,0.,0.))
                continue
            assert i!=0 or d['lab']
            x,y=k['p']
            assert all(math.isfinite(a) for a in (x,y,k['a'],k['v']))
            assert abs(x)<150 and abs(y)<150 and 0<=k['v']<=9
            assert math.dist((x,y),d['p'])>=.531 and math.dist((x,y),d['m'])>=.826
            salida.extend(struct.pack('<I4f',1,x,y,math.atan2(math.sin(k['a']),math.cos(k['a'])),k['v']))
        intrusion=-1
        for paso in h:
            extra=0
            if paso['accion']=='rumor':
                accion=-1
                extra=personas.index(paso['a'])
            else:
                accion=acciones.index(paso['accion'])
                if paso['accion']=='intrusion':
                    intrusion=tiempo(paso)
                    extra=mascara(s['testigos'])
            salida.extend(struct.pack('<4i',tiempo(paso),sitios.index(paso['id']),accion,extra))
        hechos=s['hechos']
        flags=[hechos[k] for k in ['Ocho','Seis','MarcaCorral','Testigo','Confesion','AroAusente','Reparacion',
                                  'InspeccionPrevia','Grano','Cubierta','Huellas']]
        flags.extend([s['permiso'] and not s['intrusion'] and any(p['accion']=='permiso' for p in h),
                      s['intrusion'],s['buscaOvejas'],hechos['OfertaSol'],hechos['Comparacion'],hechos['ReconoceFalta'],
                      hechos['AcusacionFallida'],s['reparacionTardia'],bool(s['trabajo']),False])
        f=sum(int(v)<<i for i,v in enumerate(flags))
        leido=sum(1<<i for i,k in enumerate(['Ocho','Seis']) if s['leidasPor'].get(k)=='elvira')
        ovejas=sum(1<<(int(k[-1])-1) for k in s['ovejas'])
        recuerdos=s['recuerdos']
        resumen=[3,s['dia'],int(s['minuto']),tiempo(s),f,leido,ovejas,mascara(s['testigos']),mascara(recuerdos),intrusion,
                 s['revision'],s['deuda']['martin'],s['deuda']['elvira'],int(s['pacto']),int(s['ramal']),int(s['auxilio']),
                 finales.index(s['resolucion']),0,carga.index(s['sacos']['S1']),carga.index(s['sacos']['S2'])]
        resumen.extend(s['confianza'][k] for k in personas)
        resumen.extend(math.floor(recuerdos[k]['cuando'])-540 if k in recuerdos else 0 for k in personas)
        resumen.extend([-1,0])
        resumen.extend(-1 if k not in recuerdos else personas.index(k if recuerdos[k]['origen']=='vista'
                        else recuerdos[k]['origen']) for k in personas)
        resumen.extend([s['diaDesenlace'] or 0,s.get('diaDevolucionTardia') or 0])
        salida.extend(struct.pack('<45i',*resumen))
        fichas.append({'punto':indice,'fuente':ruta.relative_to(raiz).as_posix(),'sha256':hashlib.sha256(ruta.read_bytes()).hexdigest(),
                       'ordenes':len(h),'resolucion':s['resolucion'],'laboratorio':d['lab'],'posicion_EN_m':d['p'],
                       'mula_EN_m':d['m'],'lope_y_paseantes':caminantes})
    print(f'Puntos de control · {len(fichas)} recorridos, {sum(k["ordenes"] for k in fichas)} órdenes conservadas.')
    return bytes(salida),json.dumps(fichas,ensure_ascii=False,indent=2).encode('utf-8')

if __name__=='__main__':
    paquete,fichas=generar_puntos()
    carpeta=raiz/'Content'/'Datos'
    for k,b in {'Puntos.spl':paquete,'Puntos.json':fichas}.items():
        if '--comprobar' in sys.argv:assert (carpeta/k).read_bytes()==b
        else:(carpeta/k).write_bytes(b)
