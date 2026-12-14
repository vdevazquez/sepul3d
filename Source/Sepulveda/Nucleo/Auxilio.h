#pragma once
#include "Testera.h"

namespace SepGeo
{
    inline bool Reunida(bool Ramal,Posicion Pie,Posicion Animal,bool Libre)
    {
        return Ramal && Libre && std::hypot(Pie.X-Animal.X,Pie.Y-Animal.Y)<=LongitudRamal;
    }

    // Si hay sacos, es Elvira quien busca un hueco junto a la mula.
    // En vacío se conserva el pie de Elvira y se orienta la mula hacia ella.
    template<typename A,typename F>
    inline bool BuscarAuxilio(MarchaAnimal M,Posicion Pie,double Giro,bool Cargada,A Altura,F Libre,MarchaAnimal& Salida)
    {
        constexpr double Radios[4]={205.,154.,222.,188.};
        const Posicion Inicio=Cargada?M.Centro:Pie;
        const auto Perfil=Cargada?Testera(M,Altura):Cuello{};
        for (int I=0;I<64;++I)
        {
            const double Rad=Giro+3.141592653589793+2.4*I;
            Posicion Fin{Inicio.X+Radios[I/16]*std::cos(Rad),Inicio.Y+Radios[I/16]*std::sin(Rad),Inicio.Z};
            const double Hacia=std::atan2(Inicio.Y-Fin.Y,Inicio.X-Fin.X);
            const double Espacio=Cargada?Perfil.Despeje(Fin):Testera({Fin,Hacia},Altura).Despeje(Pie);
            if (Espacio<.5) continue;
            Fin.Z=Altura(Fin);
            if (!Libre(Inicio,Fin,Cargada?30.:65.)) continue;
            Salida={Fin,Hacia};
            return true;
        }
        return false;
    }
}
