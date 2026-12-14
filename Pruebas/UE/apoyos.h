#pragma once
#include "Nucleo/Animacion.h"
#include "Nucleo/Audio.h"
#include "Nucleo/Zancada.h"
#include "caidas.h"
#include "rasante.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

// Mide cada vértice de suela en contacto respecto a la rasante bajo él. El
// escenario de referencia usa un único apoyo vertical en el centro del zapato.
struct MarchaControl
{
    using Datos=std::vector<std::uint8_t>;
    using Pos=SepGeo::Posicion;
    Datos Figuras,Ciclos;
    SepGeo::Visual Elvira{};
    SepGeo::Ciclo Clip{};
    SepPaso::Zancada Ritmo;
    SepPaso::Vuelos Pies;
    ModeloSonoro Mula;
    SepAudio::Mezcla Sonido;
    double Peso=0.,Giro=0.,Elevacion=0.;
    std::vector<double> Antes,Ahora;
    int Cuadros=0,Contactos=0;
    explicit MarchaControl(Datos F,Datos A):Figuras(std::move(F)),Ciclos(std::move(A))
    {
        assert(SepGeo::LeerEnsayo(Figuras.data(),Figuras.size(),[&](const auto& V){if(V.Parte==15)Elvira=V;},true));
        assert(SepGeo::LeerCiclos(Ciclos.data(),Ciclos.size(),[&](const auto& C){if(C.Modelo==15)Clip=C;}));
        Mula.Cargar(Figuras,Ciclos,7);
        assert(Clip.N==Elvira.N && Clip.Cuadros==24 && Clip.Partes==55 && Clip.N==4258);
        assert(std::abs(Clip.Velocidad*Clip.Duracion-131.)<.001);
    }
    void MedirCascos(double Largo,double Lejos,double Dt)
    {
        Sonido.Situar(80.,Largo*.01,Lejos*.01,false);
        Sonido.ApoyarCascos(Mula.Apoyos(Largo,Dt,false,Lejos*.01));
    }
    void Medir(const Rasante& Suelo,Pos Pie,Pos Anterior,bool Grada,double Dt)
    {
        const double X=Pie.X-Anterior.X,Y=Pie.Y-Anterior.Y;
        const double Largo=std::hypot(X,Y),Vel=Largo/Dt;
        if (Largo>.0001)
        {
            const double R=std::atan2(Y,X);
            if (!Cuadros) Giro=R;
            Giro+=std::clamp(std::atan2(std::sin(R-Giro),std::cos(R-Giro)),-5.1*Dt,5.1*Dt);
        }
        ++Cuadros;
        Pies.Iniciar(Dt);
        Peso+=std::clamp(std::clamp(Vel/65.,0.,1.)-Peso,-6.*Dt,6.*Dt);
        Ritmo.Avanzar(Largo,Vel,Dt,Grada,Clip.Velocidad*Clip.Duracion);
        const auto Altura=[&](Pos Q){return Suelo.Leer(Q).Altura;};
        Pie.Z=Altura(Pie);
        const double C=std::cos(Giro),S=std::sin(Giro);
        const auto Mundo=[&](Pos V)
        {
            return Pos{Pie.X+C*V.X-S*V.Y,Pie.Y+S*V.X+C*V.Y,Pie.Z+V.Z};
        };
        SepPaso::Suela Suelas[2];
        for (int I=0;I<2;++I)
        {
            const auto M=Ritmo.Momento(I);
            const std::uint32_t J=I?9:7;
            const auto Pose=Clip.Pose(J,M.Fase,float(Peso));
            const auto Inicio=Clip.Inicio(J),Fin=Inicio+Clip.Cantidad(J);
            Pos Centro{};
            double Eje=0.,Minima=1.e4;
            for (auto K=Inicio;K<Fin;++K)
            {
                const auto V=Elvira.Vertice(K).P;
                const auto T=Pose.Aplicar(V.X,V.Y,V.Z,true);
                Eje+=V.X;Centro.X+=T.X;Centro.Y+=T.Y;Centro.Z+=T.Z;
                Minima=std::min(Minima,T.Z);
            }
            const double N=double(Fin-Inicio);
            Centro.X/=N;Centro.Y/=N;Centro.Z/=N;
            auto& L=Suelas[I];
            L=Ritmo.Alinear(I,Centro,Eje/N,Peso,Pie,Giro,Altura);
            const double Alza=Minima+Peso*M.Elevar*L.N.Z;
            if (Pies.Registrar(I,Alza))
            {
                assert(Alza<=SepPaso::ToleranciaApoyo);
                Sonido.Pisada(Grada?SepAudio::Piso::Grada:SepAudio::Piso::Losa,I,Vel,L.Centro.Z);
                ++Contactos;
            }
            assert(std::abs(std::hypot(L.N.X,L.N.Y,L.N.Z)-1.)<1.e-10);
            if (!M.Apoyado || Peso<.99) continue;
            const double A=Altura(Mundo(Centro));
            for (auto K=Inicio;K<Fin;++K)
            {
                const auto V=Elvira.Vertice(K).P;
                const auto T=Pose.Aplicar(V.X,V.Y,V.Z,true);
                if (T.Z>.05) continue;
                const auto R=Mundo(L.Aplicar(T));
                Antes.push_back(10.*std::abs(T.Z+A-Altura(Mundo(T))));
                Ahora.push_back(10.*std::abs(R.Z-Altura(R)));
            }
        }
        for (std::uint32_t J=10;J<Clip.Partes;++J)
        {
            const auto Pose=Clip.Pose(J,float(Ritmo.Fase),float(Peso));
            for (auto K=Clip.Inicio(J);K<Clip.Inicio(J)+Clip.Cantidad(J);++K)
            {
                const auto P0=Elvira.Vertice(K).P;
                const auto T=Pose.Aplicar(P0.X,P0.Y,P0.Z,true);
                const double D=Ritmo.Recoger(T,Suelas[0],Suelas[1]);
                if (T.Z>61.) assert(D==0.);
                assert(D>=0. && D<=5.80001);
                Elevacion=std::max(Elevacion,D);
            }
        }
    }
    void Resumen()
    {
        assert(Ahora.size()>50000 && Antes.size()==Ahora.size());
        assert(Contactos==Sonido.TotalPasos && Contactos>100);
        std::sort(Antes.begin(),Antes.end());
        std::sort(Ahora.begin(),Ahora.end());
        const auto I=Ahora.size()*95/100;
        std::cout<<"   Apoyo · "<<Cuadros<<" poses, "<<Contactos<<" pisadas y "<<Sonido.TotalCascos<<" cascos audibles, "
            <<Ahora.size()<<" muestras de suela. Error absoluto p95 en mm, centrado "<<Antes[I]
            <<", adaptado "<<Ahora[I]<<", máximo adaptado "<<Ahora.back()
            <<". Recogida máxima del bajo "<<10.*Elevacion<<" mm.\n";
        assert(Ahora[I]<Antes[I]);
    }
};

inline void ComprobarCadencia()
{
    for (double Vel:{115.,165.,420.})
    for (int Hz:{30,60,120})
    {
        SepPaso::Zancada Z;
        int Total=0;
        for (int I=0;I<Hz*41;++I)
        {
            Z.Avanzar(Vel/Hz,Vel,1./Hz,Vel==115.,131.);
            if (Z.Contacto>=0)
            {
                assert(Z.Momento(Z.Contacto).Apoyado);
                if (I>=Hz) ++Total;
            }
        }
        const double Previsto=80.*Vel/(131.*Z.Escala());
        assert(std::abs(Previsto-Total)<=1.);
        for (int I=0;I<Hz;++I)
        {
            Z.Avanzar(0.,0.,1./Hz,false,131.);
            assert(Z.Contacto<0);
        }
    }
    std::cout<<"30 OK  Suelas y saya. Cadencia de referencia por fase a 115, 165 y 420 cm/s en 30, 60 y 120 Hz, sin nuevos apoyos al detenerse.\n";
}
