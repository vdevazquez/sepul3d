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

    template<typename F>
    inline MarchaAnimal SeguirRamal(Posicion Actual,Posicion Pie,double Giro,double Dt,bool Cargada,F PasoLibre)
    {
        MarchaAnimal Resultado{Actual,Giro};
        const double X=Pie.X-Actual.X,Y=Pie.Y-Actual.Y;
        const double D=std::hypot(X,Y);
        if (D<.001 || !(Dt>0.)) return Resultado;
        const double Meta=std::atan2(Y,X);
        const double Diferencia=std::atan2(std::sin(Meta-Giro),std::cos(Meta-Giro));
        const double Correccion=std::fmin(Dt*2.9,std::fmax(-Dt*2.9,Diferencia));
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
