#pragma once
#include "Nucleo/Animacion.h"
#include "Nucleo/Zancada.h"
#include "Nucleo/Contactos.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <vector>

// Curvas del mínimo vertical por poses interpoladas de los mismos binarios que
// usa ACalle. No hay un metrónomo paralelo a la animación.
struct ModeloSonoro
{
    SepGeo::Visual Figura{};
    SepGeo::Ciclo Clip{};
    SepPaso::Vuelos Pisadas;
    SepPaso::Zancada Ritmo;
    float Fase=0.f,Peso=0.f;
    double Alturas[4]{};

    using Datos=std::vector<std::uint8_t>;
    void Cargar(const Datos& Geometria,const Datos& Ciclos,int Numero)
    {
        assert(SepGeo::LeerEnsayo(Geometria.data(),Geometria.size(),[&](const auto& V)
            {if (int(V.Parte)==Numero) Figura=V;},true));
        assert(SepGeo::LeerCiclos(Ciclos.data(),Ciclos.size(),[&](const auto& C)
            {if (int(C.Modelo)==Numero) Clip=C;}));
        assert(Clip.N==Figura.N && Clip.Partes==(Numero==7 ? 18u:55u));
    }

    unsigned Apoyos(double Distancia,double Dt,bool Escalera=false,double Lejos=0.)
    {
        const bool Mula=Clip.Modelo==7;
        const double Vel=Distancia/Dt;
        Pisadas.Iniciar(Dt,Distancia>=100.);
        if (Mula)
        {
            Fase+=float(Distancia)/(Clip.Velocidad*Clip.Duracion);
            Fase-=std::floor(Fase);
        }
        else Ritmo.Avanzar(Distancia,Vel,Dt,Escalera,Clip.Velocidad*Clip.Duracion);
        Peso+=std::clamp(std::clamp(float(Vel)/65.f,0.f,1.f)-Peso,-6.f*float(Dt),6.f*float(Dt));
        for (int I=0;I<(Mula?4:2);++I)
        {
            const std::uint32_t J=7+I*(Mula?3:2);
            const auto M=Mula?SepPaso::Pie{}:Ritmo.Momento(I);
            const auto Delta=Clip.Pose(J,Mula?Fase:M.Fase,Peso);
            const auto Inicio=Clip.Inicio(J),Fin=Inicio+Clip.Cantidad(J);
            Alturas[I]=SepPaso::AlturaPie(Inicio,Fin,[&](std::uint32_t K)
            {
                const auto V=Figura.Vertice(K).P;
                return Delta.Aplicar(V.X,V.Y,V.Z,true).Z;
            },Peso*M.Elevar);
            Pisadas.Registrar(I,Alturas[I],Distancia>=100.);
        }
        if (Mula && Lejos>44.) Pisadas.Iniciar(0.);
        return Pisadas.Consumir();
    }
};

inline ModeloSonoro::Datos DatosDePasos(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return ModeloSonoro::Datos(std::istreambuf_iterator<char>(F),{});
}

inline void EnsayarVuelos()
{
    const auto Figuras=DatosDePasos("Content/Datos/Figuras.spl");
    const auto Ciclos=DatosDePasos("Content/Datos/Movimientos.spl");
    int Casos=0,N=0,Golpes[2]{},Recta[2]{},Frenadas=0;
    for (int Hz:{30,60,120})
    for (int Id:{7,15})
    for (int Perfil=0;Perfil<4;++Perfil)
    {
        const double Vel=Id==7?(Perfil==0?127.:Perfil==1?148.:165.):
            (Perfil==0?115.:Perfil==1?165.:420.);
        const bool Escalera=Id==15 && Perfil==0;
        const double Dt=1./Hz;
        const int Miembros=Id==7?4:2;
        const int Actor=Id==7?1:0;
        ModeloSonoro Modelo;
        Modelo.Cargar(Figuras,Ciclos,Id);
        std::vector<double> Historial[4];
        int Conteos[4]{};
        const int Largo=Hz*33;
        for (int K=0;K<Largo;++K)
        {
            double V=K>=32*Hz?0.:Vel;
            if (Perfil==3)
            {
                const double T=std::fmod(K*Dt,2.);
                V=std::clamp(std::min(T,1.35-T)*6.,0.,1.)*V;
            }
            const auto Eventos=Modelo.Apoyos(V*Dt,Dt,Escalera);
            for (int I=0;I<Miembros;++I)
            {
                const auto Alza=Modelo.Alturas[I];
                auto& Vuelo=Historial[I];
                bool Esperado=false;
                if (Alza>.0001) Vuelo.push_back(Alza);
                else
                {
                    if (!Vuelo.empty()) Esperado=*std::max_element(Vuelo.begin(),Vuelo.end())>=1.2;
                    Vuelo.clear();
                }
                ++N;
                const bool Oido=(Eventos&(1u<<I))!=0;
                assert(Oido==Esperado);
                if (Oido)
                {
                    ++Golpes[Actor];
                    if (V<1.) ++Frenadas;
                    if (K>=2*Hz && K<32*Hz) ++Conteos[I];
                    if (Perfil!=3) ++Recta[Actor];
                    assert(K<32*Hz+Hz/2);
                }
            }
        }
        if (Perfil!=3)
        {
            const double Cadencia=Vel/((Id==15?(Escalera?.7:Perfil==2?1.72:1.):1.)*Modelo.Clip.Velocidad*Modelo.Clip.Duracion);
            for (int I=0;I<Miembros;++I) assert(std::abs(Conteos[I]-30.*Cadencia)<1.001);
        }
        ++Casos;
    }
    assert(Golpes[0]>Recta[0] && Golpes[1]>Recta[1] && Frenadas>0);
    std::cout<<"53 OK  Contactos por pose de GLB · "<<Casos<<" perfiles a 30, 60 y 120 Hz, "<<N<<" muestras de extremidades. "
        <<Golpes[0]<<" suelas y "<<Golpes[1]<<" cascos, "<<Frenadas<<" apoyos al frenar. Sin eventos en el aire ni dobles.\n";
}
