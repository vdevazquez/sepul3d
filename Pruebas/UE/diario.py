"""Compone el diario C++ nativo con un doble de Canvas. No utiliza el editor."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os, re, subprocess, json

raiz=Path(__file__).resolve().parents[2]
aqui=Path(__file__).resolve().parent
src=raiz/'Source'/'Sepulveda'
codigo=(src/'Interfaz.cpp').read_text(encoding='utf-8')
def seccion(inicio,fin):
    i=codigo.index(inicio)
    return codigo[i:codigo.index(fin,i)]
control=(src/'Elvira.cpp').read_text(encoding='utf-8')
acciones=re.findall(r'Boton\(TEXT\("([a-zA-Z]+)"\),B::\w+,EKeys::(\w+)',control)
teclas=dict((k,v) for k,v in re.findall(r'if \(Efectiva==EKeys::(\w+)\) NombreVisible=TEXT\("([^"]+)"\);',control))
etiquetas='\n'.join(f'    {{L"{{{k}}}",L"{teclas.get(v,v)}"}},' for k,v in acciones)
plantilla=(aqui/'diario.cpp.in').read_text(encoding='utf-8')
tabla=json.loads((raiz/'Content/Datos/voces.json').read_text(encoding='utf-8'))
def grupo(registros):
    return ',\n'.join('{'+','.join('L'+json.dumps(x,ensure_ascii=False) for x in registro)+'}' for registro in registros)
clientes=grupo([[x['nombre'],x['oficio'],x['rasgo']] for x in tabla['personas']])
turnos=['abierta','demora','publica','privada','silencio','recuperacion']
assert [len(tabla['hornadas'][t]) for t in turnos]==[3,4,1,2,7,4]
replicas=grupo([x for t in turnos for x in tabla['hornadas'][t]])
plantilla=plantilla.replace('/* CLIENTES */',clientes).replace('/* REPLICAS */',replicas)
caso=plantilla.replace('/* TECLAS */',etiquetas).replace('/* NATIVO */',
    seccion('float AInterfaz::Escribir','void AInterfaz::Marco')+
    seccion('void AInterfaz::Dialogar','void AInterfaz::Plano'))
with TemporaryDirectory(prefix='sep-diario-') as tmp:
    cpp=Path(tmp)/'cuaderno.cpp'
    exe=Path(tmp)/'cuaderno'
    cpp.write_text(caso,encoding='utf-8')
    subprocess.run([os.environ.get('CXX','g++'),'-std=c++20','-O2','-Wall','-Wextra','-Werror','-Wshadow',
        '-pedantic','-fno-exceptions','-fno-rtti','-I'+str(src),str(cpp),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
