#pragma once
#include "Guia.h"

namespace SepGeo
{
    // Ida de la mula por OSM 292739224. Tramo inicial en metros del eje, luego espera y patio.
    // La cota y los barridos contra obstáculos se comprueban en el adaptador a cada fotograma.
    template<typename F>
    inline Posicion Siguiente(double& Paso, double Dt, Posicion Actual, int N, F Leer,
                              const Posicion* Pie=nullptr, int* Lado=nullptr)
    {
        if (N<2 || Dt<=0.) return Actual;
        if (Paso<20.5)
        {
            Guia Eje;
            for (int I=0; I<N; ++I) if (!Eje.Incluir(Leer(I))) return Actual;
            if (Eje.Total()<2050.) return Actual;
            const double Centro=Paso*100.;
            Posicion Objetivo=Eje.Punto(std::fmin(2050.,Centro+Dt*132.+44.));
            if (Pie && Lado)
            {
                Eje.Situar(*Pie);
                const double Delta=std::abs(Eje.Estacion-Centro);
                const auto A=Eje.Punto(Centro), B=Eje.Punto(Centro+40.);
                const double Rumbo=std::atan2(B.Y-A.Y,B.X-A.X);
                const double Dx=-std::sin(Rumbo), Dy=std::cos(Rumbo);
                if (Delta<315. && Eje.Desvio<138. && Pie->Y<2860. && !*Lado)
                {
                    const auto Q=Eje.Punto(Eje.Estacion);
                    *Lado=(Pie->X-Q.X)*Dx+(Pie->Y-Q.Y)*Dy>0 ? -1 : 1;
                }
                if (Delta>380. || Eje.Desvio>225.) *Lado=0;
                const double Amplitud=112.*(*Lado)*std::fmin(1.,std::fmax(0.,(345.-Delta)/210.))
                                             *std::fmin(1.,(2050.-Centro)/200.);
                Objetivo.X+=Dx*Amplitud;
                Objetivo.Y+=Dy*Amplitud;
            }
            const double Dx=Objetivo.X-Actual.X,Dy=Objetivo.Y-Actual.Y;
            const double Fraccion=std::fmin(1.,Dt*132./std::fmax(.001,std::hypot(Dx,Dy)));
            const Posicion P{Actual.X+Dx*Fraccion,Actual.Y+Dy*Fraccion,0};
            Eje.Situar(P);
            const auto Espera=Eje.Punto(2050.);
            Paso=std::hypot(Espera.X-P.X,Espera.Y-P.Y)<1.5 ? 20.5 :
                    std::fmin(20.49,std::fmax(Paso,Eje.Estacion*.01));
            return P;
        }
        Paso+=Dt;
        if (Paso<41.) return Actual;
        constexpr Posicion Patio=Unreal(31.,-36.8,0.);
        const double Dx=Patio.X-Actual.X,Dy=Patio.Y-Actual.Y;
        const double D=std::hypot(Dx,Dy);
        if (D<=Dt*127.) { Paso=-1; return Patio; }
        return Posicion{Actual.X+Dx*Dt*127./D,Actual.Y+Dy*Dt*127./D,0};
    }
}
