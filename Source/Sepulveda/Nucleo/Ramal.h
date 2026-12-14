#pragma once
#include "Malla.h"

namespace SepGeo
{
    // Coordenadas locales en centímetros y giro en radianes desde el norte hacia el este.
    // El barrido y la altura del terreno proceden del escenario de cada adaptador.
    constexpr double LongitudRamal=315.;
    inline bool PermitirPaso(Posicion Pie,Posicion Deseado,Posicion Animal,bool Escalera,bool CuerdaLibre)
    {
        if (Escalera) return false;
        const double D=std::hypot(Deseado.X-Animal.X,Deseado.Y-Animal.Y);
        return (D<=LongitudRamal && CuerdaLibre) || D<std::hypot(Pie.X-Animal.X,Pie.Y-Animal.Y);
    }

    struct MarchaAnimal
    {
        Posicion Centro{};
        double Giro=0.;
    };

    // En el vano la mula sigue primero el eje de los umbrales. Tirar siempre
    // hacia Elvira al doblar un ángulo hacía que cortase la esquina de la jamba.
    // La corrección solo afecta al rumbo y se anula al caminar de través.
    inline Posicion Centrarse(Posicion Actual,Posicion Pie,Posicion A,Posicion B)
    {
        const double L=std::hypot(B.X-A.X,B.Y-A.Y);
        if (L<.01) return Pie;
        const double X=(B.X-A.X)/L,Y=(B.Y-A.Y)/L;
        const double DX=Pie.X-Actual.X,DY=Pie.Y-Actual.Y;
        const double Avance=DX*X+DY*Y;
        if (std::abs(Avance)<110.) return Pie;
        const double Sentido=Avance>0.?1.:-1.;
        const Posicion Inicio=Avance>0.?A:B;
        const double Estacion=((Actual.X-Inicio.X)*X+(Actual.Y-Inicio.Y)*Y)*Sentido;
        const double Desvio=std::abs((Actual.X-Inicio.X)*Y-(Actual.Y-Inicio.Y)*X);
        if (Estacion< -240. || Estacion>L+90. || Desvio>165.) return Pie;
        const auto Suave=[](double A0)
        {
            const double T=std::fmin(1.,std::fmax(0.,A0));
            return T*T*(3.-2.*T);
        };
        const double Alfa=Suave((Estacion+240.)/150.)*Suave((L+90.-Estacion)/150.)*Suave((165.-Desvio)/75.);
        const double Objetivo=Sentido*std::fmax(0.,Estacion+80.);
        return {Pie.X+(Inicio.X+Objetivo*X-Pie.X)*Alfa,Pie.Y+(Inicio.Y+Objetivo*Y-Pie.Y)*Alfa,Pie.Z};
    }

    struct GiroLibre
    {
        double operator()(double Diferencia,double Paso) const
        {
            return std::fmin(Paso,std::fmax(-Paso,Diferencia));
        }
    };
    template<typename F,typename G=GiroLibre>
    inline MarchaAnimal SeguirRamal(Posicion Actual,Posicion Pie,double Giro,double Dt,bool Cargada,F PasoLibre,
                                   Posicion Entrada={},Posicion Salida={},double VelocidadPie=0.,G Orientar={})
    {
        MarchaAnimal Resultado{Actual,Giro};
        const double X=Pie.X-Actual.X,Y=Pie.Y-Actual.Y;
        const double D=std::hypot(X,Y);
        if (D<.001 || !(Dt>0.)) return Resultado;
        const Posicion Objetivo=Centrarse(Actual,Pie,Entrada,Salida);
        const double Meta=std::atan2(Objetivo.Y-Actual.Y,Objetivo.X-Actual.X);
        const double Diferencia=std::atan2(std::sin(Meta-Giro),std::cos(Meta-Giro));
        const auto Suave=[](double Valor)
        {
            const double T=std::fmin(1.,std::fmax(0.,Valor));
            return T*T*(3.-2.*T);
        };
        const double Ritmo=D<181.?0.:std::fmax(1.-Suave(VelocidadPie/48.),Suave((D-186.)/31.));
        const double Correccion=Orientar(Diferencia,Dt*2.9*Ritmo);
        Resultado.Giro+=Correccion;
        const double Vel=std::fmin(Cargada ? 177. : 222.,std::fmax(0.,(D-186.)*4.));
        if (Vel<=.5 || std::abs(Diferencia-Correccion)>=1.1) return Resultado;

        // Al rozar una esquina busca un paso que acerque a Elvira sin atravesar el obstáculo.
        const double L=std::fmin(D-186.,Vel*Dt);
        constexpr double Alternativas[5]={0.,-.7,.7,-1.25,1.25};
        for (const double Angulo : Alternativas)
        {
            const Posicion P{Actual.X+L*std::cos(Meta+Angulo),Actual.Y+L*std::sin(Meta+Angulo),Actual.Z};
            if (std::hypot(P.X-Pie.X,P.Y-Pie.Y)>=D || !PasoLibre(P)) continue;
            Resultado.Centro=P;
            break;
        }
        return Resultado;
    }
}
