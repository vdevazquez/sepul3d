#include "Nucleo/Espera.h"
#include "Nucleo/Muestreo.h"
#include <cassert>
#include <fstream>
#include <iterator>
#include <iostream>
#include <array>

using P=SepGeo::Posicion;
using Datos=std::vector<std::uint8_t>;
static Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}
static double Distancia(P A,P B)
{
    return std::hypot(A.X-B.X,A.Y-B.Y,A.Z-B.Z);
}

int main()
{
    using namespace SepEspera;
    std::cout<<std::unitbuf;
    const auto F=Abrir("Content/Datos/Figuras.spl"),C=Abrir("Content/Datos/Movimientos.spl");
    const auto N=Abrir("Content/Datos/Suelo2025.spl"),B=Abrir("Content/Datos/Borde.spl");
    SepGeo::Parche Bordes;
    SepGeo::Muestreo Suelo;
    Datos Ocultas(610*610);
    assert(SepGeo::LeerBorde(B.data(),B.size(),Ocultas.data(),Ocultas.size(),Bordes));
    assert(Suelo.Preparar(Bordes));
    assert(SepGeo::Interpolar(N.data(),N.size(),[&](P Q){Suelo.Anotar(Q);},[](int,int,int){}));
    const auto Cota=[&](P Q){double Z=0.;assert(Suelo.Medir(Q,Z));return Z;};
    std::array<SepGeo::Visual,Total> Modelos{};
    std::array<SepGeo::Ciclo,Total> Ciclos{};
    assert(SepGeo::LeerEnsayo(F.data(),F.size(),[&](const SepGeo::Visual& V)
    {
        if (V.Parte>=Primero) Modelos[V.Parte-Primero]=V;
    },true));
    assert(SepGeo::LeerCiclos(C.data(),C.size(),[&](const SepGeo::Ciclo& V)
    {
        if (V.EnEspera()) Ciclos[V.Modelo-Primero]=V;
        else assert(V.Velocidad>0.);
    }));
    double Error=0.,Paso=0.,Maximo=0.,Giro=0.,Radio=0.,Apoyo=0.;
    int Vertices=0,Caras=0,Rangos=0;
    for (int I=0;I<Total;++I)
    {
        const auto& Clip=Ciclos[I];
        const auto& M=Modelos[I];
        const auto& V=Figuras[I];
        const auto Q=V.Puesto;
        const auto O=P{Q.X,Q.Y,Cota(Q)};
        const auto Jefe=I?Figuras[I-1].Puesto:P{-3680.,2700.,0.};
        Giro=std::max(Giro,std::abs(Mirar(I,Q,Jefe)-V.Orientacion));
        assert(Clip.Cuadros==120 && Clip.Duracion==12.f && !Clip.Velocidad);
        assert(Clip.Modelo==M.Parte && Clip.N==M.N && M.N>3000 && Clip.Partes>=40);
        Vertices+=int(M.N);Caras+=int(M.Tri);Rangos+=int(Clip.Partes);
        const auto Ancla=Clip.Ancla(0.f,0.f);
        double Movilidad=0.;
        for (std::uint32_t J=0;J<Clip.Partes;++J)
        {
            const bool Bota=J==V.Zapato[0] || J==V.Zapato[1];
            const auto Inicio=Clip.Inicio(J),Fin=Inicio+Clip.Cantidad(J);
            P Pie{};
            for (auto K=Inicio;K<Fin;++K)
            {
                const auto U=M.Vertice(K).P;
                Pie.X+=U.X/Clip.Cantidad(J);Pie.Y+=U.Y/Clip.Cantidad(J);
            }
            const auto Calzado=Alinear(Pie,I,O,V.Orientacion,Cota,Cota);
            if (Bota)
            {
                Apoyo=std::max(Apoyo,std::abs(Calzado.Alto)+std::abs(Calzado.X)+std::abs(Calzado.Y));
                // Superficie auxiliar de pendiente conocida para el cambio de capa.
                const auto Plano=[](P A){return .1*A.X-.06*A.Y+7800.;};
                const auto Liso=[](P){return 0.;};
                P Rotado=O;
                Rotado.Z=Plano(O);
                for(int G=0;G<24;++G)
                {
                    const auto Y=G*15.;
                    const auto R=Alinear(Pie,I,Rotado,Y,Liso,Plano);
                    for(auto K=Inicio;K<Fin;++K)
                    {
                        const auto U=M.Vertice(K).P;
                        Apoyo=std::max(Apoyo,std::abs(R.Elevar(U)+Rotado.Z-Plano(Posicionar(Rotado,Y,U))));
                    }
                }
            }
            for(int T=0;T<240;++T)
            {
                const auto Fase=float(T)/240.f;
                const auto Delta=Clip.Pose(J,Fase,1.f);
                if(J==3)
                {
                    const auto A=Delta.Aplicar(Ancla.X,Ancla.Y,Ancla.Z,true);
                    const auto H=Clip.Ancla(Fase,1.f);
                    Error=std::max(Error,Distancia(A,H));
                }
                for(auto K=Inicio;K<Fin;++K)
                {
                    const auto U=M.Vertice(K).P;
                    const auto W=Delta.Aplicar(U.X,U.Y,U.Z,true);
                    const double D=Distancia(U,W);
                    assert(std::isfinite(D) && D<45.);
                    if (Bota) Paso=std::max(Paso,D);
                    else Movilidad=std::max(Movilidad,D);
                    Radio=std::max(Radio,std::hypot(W.X,W.Y));
                }
            }
        }
        Maximo=std::max(Maximo,Movilidad);
        assert(Movilidad>.1);
    }
    std::cout<<"   Cola · error de ancla "<<Error*10<<" mm, bota "<<Paso*10<<" mm, ajuste "<<Apoyo*10
             <<" mm, giro "<<Giro<<"°, gesto mayor "<<Maximo<<" cm, radio exterior "<<Radio<<" cm.\n";
    assert(Error<.01 && Paso<.01 && Apoyo<1.e-7 && Giro<1.e-8);
    assert(Vertices==25139);
    std::cout<<"126 OK  Puesto de Inés · "<<Total<<" personas diferentes, "<<Vertices<<" vértices, "<<Caras
             <<" triángulos. "<<Rangos<<" tramos, 840 claves y 840 poses intermedias. 14 botas y 24 rumbos en pendiente.\n";
    int Casos=0;
    for (double FPS:{30.,60.,144.})
    for (const auto& [D,H]:std::array<std::array<double,2>,4>{{{500.,30.},{1000.,15.},{2500.,6.},{4000.,0.}}})
    {
        Reloj R;
        int Pasos=0;
        const auto Dt=1./FPS;
        for(int K=0;K<int(FPS*12);++K)
            Pasos+=R.Pulso(Dt,D,true,false);
        assert(Pasos==int(H*12));
        assert(std::abs(std::remainder(R.Tiempo,12.))<1.e-8);
        assert(!R.Pulso(0.,D,false,false));
        assert(R.Pulso(0.,D,true,true));
        assert(!R.Pulso(.2,D,false,false));
        ++Casos;
    }
    std::cout<<"127 OK  Reloj de espera · "<<Casos<<" combinaciones de distancia y cadencia. "
             <<"30, 15 y 6 actualizaciones por segundo, congelación desde 33,5 m y al ocultar la figura.\n";
}
