#pragma once
#include "Testera.h"
#include "Guia.h"

namespace SepGeo
{
    // Últimos tres puntos del way 35913295, en metros locales del archivo de calles.
    // La entrada libre los enlaza al way 292739224. El PK 0 se mantiene en el Trigo.
    constexpr Posicion Fueros[]= {Unreal(2.07,-41.40,0.),Unreal(5.36,-43.12,0.),Unreal(8.72,-44.08,0.)};
    constexpr Posicion Esperando=Unreal(13.25,-45.59,0.);
    constexpr double MiradaInicial=-.86, InclinacionInicial=.22;
    inline double LongitudPrevia()
    {
        double L=0.;
        for (int I=1;I<=2;++I) L+=std::hypot(Fueros[I].X-Fueros[I-1].X,Fueros[I].Y-Fueros[I-1].Y);
        return L*.01;
    }
    inline double DireccionMula()
    {
        return std::atan2(Fueros[1].Y-Fueros[0].Y,Fueros[1].X-Fueros[0].X);
    }
    template<typename F>
    inline bool RutaLlegada(Guia& Eje,int N,F Leer,bool Libre)
    {
        if (N<2) return false;
        if (Libre)
        {
            if (std::hypot(Leer(0).X-Fueros[2].X,Leer(0).Y-Fueros[2].Y)>.01) return false;
            Eje.Incluir(Fueros[0]);
            Eje.Incluir(Fueros[1]);
        }
        for (int I=0; I<N; ++I) if (!Eje.Incluir(Leer(I))) return false;
        return Eje.Total()>=2050.+(Libre?Eje.Abscisas[2]:0.);
    }
    // Ida de la mula por OSM 292739224. Tramo inicial en metros del eje, luego espera y patio.
    // La cota y los barridos contra obstáculos se comprueban en el adaptador a cada fotograma.
    template<typename F>
    inline Posicion Siguiente(double& Paso, double Dt, Posicion Actual, int N, F Leer,
                              const Posicion* Pie=nullptr, int* Lado=nullptr,double* Resta=nullptr)
    {
        if (N<2 || Dt<=0.) return Actual;
        if (Paso<20.5)
        {
            Guia Eje;
            if (!RutaLlegada(Eje,N,Leer,Resta!=nullptr)) return Actual;
            const double Base=Resta ? Eje.Abscisas[2] : 0.;
            const double Inicio=Paso-(Resta ? *Resta : 0.);
            const double Centro=Base+Inicio*100.;
            Posicion Objetivo=Eje.Punto(std::fmin(Base+2050.,Centro+Dt*132.+44.));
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
                                             *std::fmin(1.,(Base+2050.-Centro)/200.);
                Objetivo.X+=Dx*Amplitud;
                Objetivo.Y+=Dy*Amplitud;
            }
            const double Dx=Objetivo.X-Actual.X,Dy=Objetivo.Y-Actual.Y;
            const double Fraccion=std::fmin(1.,Dt*132./std::fmax(.001,std::hypot(Dx,Dy)));
            const Posicion P{Actual.X+Dx*Fraccion,Actual.Y+Dy*Fraccion,0};
            Eje.Situar(P);
            const auto Espera=Eje.Punto(Base+2050.);
            const double PK=std::hypot(Espera.X-P.X,Espera.Y-P.Y)<1.5 ? 20.5 :
                    std::fmin(20.49,std::fmax(Inicio,(Eje.Estacion-Base)*.01));
            Paso=Resta ? std::fmax(0.,PK) : PK;
            if (Resta) *Resta=std::fmax(0.,-PK);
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

    template<typename F,typename G>
    inline MarchaAnimal EntradaSegura(double& Paso,double Dt,MarchaAnimal Anterior,
                                     int N,F Leer,Posicion Pie,int& Lado,double* Resta,G Altura)
    {
        const double PK=Resta ? Paso-*Resta : Paso;
        MarchaAnimal Meta{Siguiente(Paso,Dt,Anterior.Centro,N,Leer,&Pie,&Lado,Resta),Anterior.Giro};
        const double Dx=Meta.Centro.X-Anterior.Centro.X,Dy=Meta.Centro.Y-Anterior.Centro.Y;
        if (std::hypot(Dx,Dy)<=.001) return Meta;
        const double Objetivo=std::atan2(Dy,Dx);
        const double Vel=Resta?2.9:166.2*.017453292519943295769;
        Meta.Giro+=std::clamp(std::remainder(Objetivo-Anterior.Giro,6.283185307179586),-Vel*Dt,Vel*Dt);
        const auto Libre=Admitir(Anterior,Meta,Pie,Altura);
        if (Libre.Centro.X!=Meta.Centro.X || Libre.Centro.Y!=Meta.Centro.Y)
        {
            if (PK<20.5)
            {
                Guia Eje;
                if (!RutaLlegada(Eje,N,Leer,Resta!=nullptr)) return Anterior;
                const double Base=Resta ? Eje.Abscisas[2] : 0.;
                Eje.Situar(Libre.Centro);
                const auto Patio=Eje.Punto(Base+2050.);
                const double Nuevo=std::hypot(Patio.X-Libre.Centro.X,Patio.Y-Libre.Centro.Y)<1.5 ? 20.5 :
                    std::fmin(20.49,std::fmax(PK,(Eje.Estacion-Base)*.01));
                Paso=Resta ? std::fmax(0.,Nuevo) : Nuevo;
                if (Resta) *Resta=std::fmax(0.,-Nuevo);
            }
            else if (Paso<0.) Paso=PK;
        }
        return Libre;
    }
}
