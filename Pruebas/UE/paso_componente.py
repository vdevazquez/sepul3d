"""Compila el adaptador de marcha con dobles del motor. No arranca Unreal."""
import os,subprocess,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
src=base.parents[1]/'Source/Sepulveda'
def parte(f,principio,fin=None):
    s=(src/f).read_text(encoding='utf-8')
    i=s.index(principio)
    return s[i:s.index(fin,i) if fin else None]
texto=(base/'paso_componente.cpp.in').read_text(encoding='utf-8')
bloques={
   'CONTROL':parte('Calle.h','struct FControlSep','struct FVecinoSep'),
   'COMPONENTE':parte('MovimientoElvira.h','class SEPULVEDA_API UMovimientoElvira'),
   'METODOS':parte('MovimientoElvira.cpp','void UMovimientoElvira::ReiniciarPaso'),
   'CONFIRMAR':parte('Elvira.cpp','void AElvira::TrasMovimiento','void AElvira::ProponerPaso')}
for clave,v in bloques.items():
    marca=f'/* {clave} */'
    assert texto.count(marca)==1
    texto=texto.replace(marca,v)
with tempfile.TemporaryDirectory(prefix='Sepulveda a pie ') as d:
    archivo=Path(d)/'paso.cpp'
    archivo.write_text(texto,encoding='utf-8')
    binario=Path(d)/'ensayo'
    subprocess.run([os.environ.get('CXX','g++'),'-O2','-std=c++20','-Wall','-Wextra','-Wshadow','-pedantic',
                    '-Werror','-fno-exceptions','-fno-rtti','-I',str(src),str(archivo),'-o',str(binario)],check=True)
    subprocess.run([str(binario)],cwd=d,check=True)
