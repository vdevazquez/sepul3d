#include "Nucleo/Voces.h"
#include "Nucleo/Guardar.h"
#include <cassert>
#include <iostream>

int main()
{
    using namespace SepVoces;
    Historia Cuaderno;
    constexpr int N[6]={3,4,1,2,7,4};
    int Pruebas=0,Originales=0;
    for (int T=0;T<6;++T)
    {
        Sep::Estado E;
        E.Revision=100;
        E.Dia=1+T;
        E.Resolucion=T<=1 ? Sep::Final::Abierta : T==2 ? Sep::Final::Publica :
                     T==3 ? Sep::Final::Privada : Sep::Final::Silencio;
        if (T==5)
        {
            E.Sacos={Sep::Ubicacion::Horno,Sep::Ubicacion::Horno};
            E.Hechos|=Sep::Bit(Sep::Hecho::Reparar);
            E.DiaDevolucionTardia=E.Dia-1;
        }
        assert(Hornada(E)==T && E.Cola()==N[T] && !Cuaderno.Oido(E));
        for (int M:{E.AbreHorno()-1,E.AbreHorno(),E.CierraHorno()-1,E.CierraHorno()})
        for (auto Lugar:{Sep::Espacio::Calle,Sep::Espacio::Molino,Sep::Espacio::Horno})
        for (int I=-1;I<=Vecinos;++I)
        {
            E.Minuto=M;E.Escena=Lugar;
            const bool Presente=Lugar==Sep::Espacio::Calle && E.HornoAbierto() && I>=0 && I<N[T];
            const int K=Indice(E,I);
            assert((K>=0)==Presente && (!Presente || Persona(K)==I));
            for (bool Vista:{false,true})
            for (double D:{264.999,265.,265.001})
            for (double A:{1200.,1200.001})
            {
                auto Copia=Cuaderno;
                auto Estado=E;
                const bool Bien=Presente && Vista && D<265. && A<=1200.;
                assert(Copia.Escuchar(Estado,I,K,Estado.Revision,Cerca(A,D,Presente,Vista))==Bien);
                assert(Estado.Revision-E.Revision==int(Bien));
                Estado.Revision=E.Revision;
                assert(Sep::Guardar(E)==Sep::Guardar(Estado));
                ++Pruebas;
            }
        }
        E.Minuto=540;E.Escena=Sep::Espacio::Calle;
        const auto Antes=Sep::Guardar(E);
        for (int I=N[T]-1;I>=0;--I)
        {
            const int K=Indice(E,I);
            assert(!Cuaderno.Escuchar(E,I,K,E.Revision-1,true));
            assert(!Cuaderno.Escuchar(E,I,K+1,E.Revision,true));
            assert(!Cuaderno.Escuchar(E,I,K,E.Revision,false));
            assert(Cuaderno.Escuchar(E,I,K,E.Revision,true));
            assert(Cuaderno.Oido(E));
            assert(!Cuaderno.Escuchar(E,I,K,E.Revision,true));
            assert(Cuaderno.ClaveEn(Originales++)==K);
            Historia Releido;
            assert(Releido.Leer(Cuaderno.Datos.data(),3*Cuaderno.Largo,E));
            assert(Releido.Datos==Cuaderno.Datos && Releido.Mascara==Cuaderno.Mascara);
            const auto M=Releido.Mascara;
            std::int32_t A[6]={K,1,540,K,1,540};
            assert(!Releido.Leer(A,6,E));
            A[1]=E.Dia+1;
            assert(!Releido.Leer(A,3,E));
            A[1]=1; A[2]=1440;
            assert(!Releido.Leer(A,3,E));
            assert(!Releido.Leer(nullptr,3,E));
            assert(!Releido.Leer(A,4,E));
            assert(Releido.Mascara==M);
        }
        E.Revision-=N[T];
        assert(Sep::Guardar(E)==Antes);
        if (T==1)
        {
            E.Pacto=true;
            assert(Hornada(E)==0 && E.Cola()==3 && Cuaderno.Oido(E));
        }
    }
    assert(Originales==Cantidad && Cuaderno.Mascara==(1<<Cantidad)-1);
    Sep::Estado Antigua;
    assert(Cuaderno.Leer(nullptr,0,Antigua) && !Cuaderno.Oido(Antigua) && Cuaderno.Largo==0);
    std::cout<<"133 OK  Fila del pan · "<<Originales<<" respuestas únicas en seis hornadas, "
             <<Pruebas<<" consultas de distancia, hora, lugar y vista. Guardado ordenado y lectura sin duplicados.\n";
}
