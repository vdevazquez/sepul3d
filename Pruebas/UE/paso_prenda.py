"""Compila el dibujo de Porte.cpp con un doble de UProceduralMeshComponent.
Se usan las maniobras y los datos de maniobras.sh, sin compilar el editor.
"""
import os
from pathlib import Path
import subprocess
import tempfile

base=Path(__file__).resolve().parent
src=base.parents[1]/'Source/Sepulveda'

def trozo(ruta,inicio,fin):
    s=ruta.read_text(encoding="utf-8")
    a=s.index(inicio)
    return s[a:s.index(fin,a)]

def cambiar(s,antes,despues):
    assert s.count(antes)==1, antes
    return s.replace(antes,despues)

ensayo=(base/'paso_prenda.cpp.in').read_text(encoding='utf-8')
bloques={
   'PRENDA':trozo(src/'Calle.h','struct FMarchaSep','// Copia visual de la maniobra.'),
   'ADAPTADOR':trozo(src/'Porte.cpp','namespace SepAdaptarPorte','double ACalle::CotaTraslado')}
for marca,v in bloques.items():
    ensayo=cambiar(ensayo,'/* '+marca+' */',v)

# El mismo lector mantiene una sola definición de los cuatro casos.
s=(base/'porte.cpp').read_text(encoding='utf-8')
s=cambiar(s,'namespace\n{',ensayo+'\nnamespace\n{')
s=cambiar(s,'constexpr int Hz=60;', 'constexpr int Hz=0;')
s=cambiar(s,'const int Tiempos=Leer<int>(F);','''const int Tiempos=Leer<int>(F);
        SepPruebaRopa::Banco Liso(Mundo,false),Tejido(Mundo,true);''')
s=cambiar(s,'G.Muestra(Base,D,M,T,Suelo);','''G.Muestra(Base,D,M,T,Suelo);
            for (auto* C:{&Liso,&Tejido})
            {
                C->Probar(G);
                if (J==Tiempos/2 || J==Tiempos-1) C->Recuperar();
            }''')
s=cambiar(s,'assert(F.eof());','''assert(F.eof());
    assert(SepPruebaRopa::Cuadros==578 && SepPruebaRopa::Restituciones==16);
    std::cout<<"154 OK  Ropa de carga. "<<SepPruebaRopa::Cuadros
             <<" poses, "<<SepPruebaRopa::Restituciones<<" restituciones en el doble de malla.\\n";''')

with tempfile.TemporaryDirectory(prefix='Sepulveda manos ') as d:
    archivo=Path(d)/'paso.cpp'
    archivo.write_text(s,encoding='utf-8')
    binario=Path(d)/'ensayo'
    subprocess.run([os.environ.get('CXX','g++'),'-O2','-std=c++20','-Wall','-Wextra','-Wshadow','-pedantic',
                    '-Werror','-fno-exceptions','-fno-rtti','-I',str(src),'-I',str(base),str(archivo),'-o',str(binario)],check=True)
    resultado=subprocess.run([str(binario)],cwd=base.parents[1],check=True,stdout=subprocess.PIPE,text=True)
    print(next(l for l in resultado.stdout.splitlines() if l.startswith("154 OK")))
