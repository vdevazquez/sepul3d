#pragma once
#include <algorithm>
#include <cmath>

namespace SepSubida
{
    // Proyección de Arte/Subida/medicion_desembarco.json.
    // Entrada en ejes de Unreal, X norte e Y este, centímetros.
    inline double PasoLateral(double X,double Y,double DirX,double DirY,
                              double Objetivo,double Andar,double Correr)
    {
        if (Objetivo<=Andar || Y< -5700. || Y> -4600. || X<3100. || X>3900.) return Objetivo;
        constexpr double Norte=.4158885145348707,Este=-.9094156054730854;
        const double N=X*.01-39.87,E=Y*.01+60.07;
        const double Lateral=N*Este-E*Norte;
        const double S=92.829977+N*Norte+E*Este;
        if (Lateral<1.12 || Lateral>=2.20 || S<77.50 || S>=87.85) return Objetivo;
        const double Norma=std::hypot(DirX,DirY);
        if (Norma<.00001) return Objetivo;
        const double Rumbo=std::abs(DirX*Norte+DirY*Este)/Norma;
        const double T=std::clamp(std::min({(S-77.50)/.35,(87.85-S)/.45,(2.20-Lateral)/.35,
                                           (Rumbo-.60)/.30}),0.,1.);
        return std::min(Objetivo,Correr-(Correr-Andar)*T*T*(3.-2.*T));
    }

    inline bool Procede(bool Laboratorio,bool Carrera,bool Guiada,bool Ramal,bool Escalera)
    {
        return Laboratorio && Carrera && !Guiada && !Ramal && !Escalera;
    }
}
