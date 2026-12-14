"""Ensaya el código de carga de ACalle y la confirmación de AElvira.
Usa matrices y componentes locales en memoria. No requiere ni simula el motor completo.
"""
from pathlib import Path
import os
import subprocess
import tempfile

aqui = Path(__file__).resolve().parent
raiz = aqui.parents[1]
src = raiz/'Source/Sepulveda'


def seccion(archivo, inicio, fin=''):
    texto = (src/archivo).read_text(encoding='utf-8')
    desde = texto.index(inicio)
    return texto[desde:texto.index(fin, desde) if fin else None]


def ejecutar():
    # El mismo lector conserva el orden y las unidades del banco de pruebas JS.
    costado = (aqui/'costado.cpp').read_text(encoding='utf-8')
    entrada = costado.index('            ++Total;')
    costado = costado[:entrada]+('            if (Hay) Contrastar(Datos,Escaleras,Carga,I,A,Giro,Origen,Reloj,Otra,R,'
        'RumboInicial,SobreMesa,EnBase,D.Gente,Modelos,Espera,Destino,TPrevio,Duracion);\n')+costado[entrada:]
    costado = costado.replace('    return Ensayo.Comprobar()?0:1;', '    ResultadoAdaptador();\n    return Ensayo.Comprobar()?0:1;')
    plantilla = (aqui/'adaptador.cpp.in').read_text(encoding='utf-8')
    bloques = {
        'ESTRUCTURAS': seccion('Calle.h','struct FMarchaSep','struct FFirmeSep') +
                       seccion('Calle.h','struct FVecinoSep','struct FClienteSep'),
        'FIRMAS': seccion('Calle.h','    double IniciarTraslado','    bool AlternarVano'),
        'METODOS': seccion('Porte.cpp','namespace SepAdaptarPorte') +
                   seccion('Calle.cpp','void ACalle::ReponerMula','bool ACalle::RecuperarMula') +
                   seccion('Calle.cpp','void ACalle::OcultarFigura','void ACalle::ProtegerLente') +
                   seccion('Elvira.cpp','void AElvira::FinalizarManiobra','void AElvira::CompletarAccion'),
        'CASOS':costado,
    }
    for clave, bloque in bloques.items():
        marca = f'/* {clave} */'
        assert plantilla.count(marca) == 1
        plantilla = plantilla.replace(marca,bloque)
    with tempfile.TemporaryDirectory(prefix='Sepulveda porte ') as carpeta:
        cpp = Path(carpeta)/'adaptador.cpp'
        exe = cpp.with_suffix('.exe' if os.name == 'nt' else '')
        cpp.write_text(plantilla,encoding='utf-8')
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++20','-O2','-Wall','-Wextra','-Wshadow',
            '-Werror','-pedantic','-fno-exceptions','-fno-rtti','-I'+str(src),'-I'+str(aqui),
            str(cpp),'-o',str(exe)],cwd=raiz,check=True)
        subprocess.run([str(exe)],cwd=raiz,check=True)


if __name__ == '__main__':
    ejecutar()
