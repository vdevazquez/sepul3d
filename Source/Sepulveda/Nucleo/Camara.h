#pragma once
#include <cmath>

namespace SepVista
{
    constexpr double Radianes=.017453292519943295769;
    inline double Horizontal(double Vertical, double Aspecto)
    {
        if (!(Aspecto>0. && Aspecto<8.)) Aspecto=16./9.;
        return 2.*std::atan(Aspecto*std::tan(Vertical*.5*Radianes))/Radianes;
    }
    inline double Amortiguar(double Actual,double Fin,double Dt,double Tasa)
    {
        return Actual+(Fin-Actual)*(1.-std::exp(-std::fmax(0.,Dt)*Tasa));
    }
    inline bool Oculta(bool Previa, double DesdeSujeto)
    {
        // Histéresis para evitar parpadeos al acercarse a una esquina.
        return DesdeSujeto<(Previa ? 64. : 48.);
    }
}
