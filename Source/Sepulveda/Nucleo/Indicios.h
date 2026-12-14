#pragma once
#include "Malla.h"

namespace SepGeo
{
    // Ángulos en radianes en Unreal. El giro de Three en torno a +Y cambia de signo.
    inline constexpr double RumboGrano=1.2;
    inline constexpr double RumboHuellas=.6;
    inline constexpr double RumboRastro(int I) { return 1.25*I; }
    inline constexpr double EstacionGrano(int I) { return 75.*I; }
    inline double DesvioGrano(int I) { return 21.*std::sin(1.94*I); }

    // Proyección de los indicios sobre el terreno. Se mantienen los metros
    // geográficos de planta ya convertidos a cm y el relieve local del activo.
    struct PlanoIndicio
    {
        Posicion Origen;
        double C,S;
        PlanoIndicio(Posicion Punto,double Rumbo):Origen(Punto),C(std::cos(Rumbo)),S(std::sin(Rumbo)) {}
        Posicion Mundo(Posicion Local) const
        {
            return {Origen.X+C*Local.X-S*Local.Y,Origen.Y+S*Local.X+C*Local.Y,Origen.Z+Local.Z};
        }
        template<typename F>
        Posicion Apoyar(Posicion Local,F Terreno) const
        {
            const auto XY=Mundo(Local);
            Local.Z+=Terreno(XY)-Origen.Z;
            return Local;
        }
    };
}
