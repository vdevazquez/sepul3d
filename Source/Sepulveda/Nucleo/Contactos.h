#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace SepPaso
{
    // Todas las longitudes del adaptador de Unreal están en centímetros.
    // Una subida de 12 mm cuenta. La tolerancia del apoyo es de 0,001 mm.
    inline constexpr double VueloMinimo=1.2;
    inline constexpr double ToleranciaApoyo=.0001;

    // Mínimo de los vértices antes de inclinar el apoyo completo. El pie y el
    // suelo reciben después la misma rotación y traslación. Un cambio de
    // rasante no cuenta por sí solo como vuelo. El casco solo recibe traslación.
    template<class F>
    inline double AlturaPie(std::uint32_t Inicio,std::uint32_t Fin,F Z,double Impulso=0.)
    {
        if (Inicio>=Fin) return 0.;
        double Minima=Z(Inicio);
        for (auto I=Inicio+1;I<Fin;++I) Minima=std::min(Minima,Z(I));
        return std::max(0.,Minima+Impulso);
    }

    struct Vuelos
    {
        double Pico[4]{};
        unsigned Contactos=0u;

        void Iniciar(double Dt,bool Forzado=false)
        {
            Contactos=0u;
            if (Forzado || !(Dt>0. && Dt<.1))
                for (auto& D:Pico) D=0.;
        }

        bool Registrar(int I,double Altura,bool Forzado=false)
        {
            if (I<0 || I>3) return false;
            if (Forzado || !std::isfinite(Altura))
            {
                Pico[I]=0.;
                return false;
            }
            if (Altura>ToleranciaApoyo)
            {
                Pico[I]=std::max(Altura,Pico[I]);
                return false;
            }
            const bool Golpe=Pico[I]>=VueloMinimo;
            Pico[I]=0.;
            if (Golpe) Contactos|=1u<<I;
            return Golpe;
        }

        unsigned Consumir()
        {
            const unsigned Mascara=Contactos;
            Contactos=0u;
            return Mascara;
        }
    };
}
