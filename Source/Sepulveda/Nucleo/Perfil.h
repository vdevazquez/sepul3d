#pragma once
#include <cmath>

namespace SepPerfil
{
    // Límite horizontal utilizado tanto al andar como al reanudar la sesión.
    inline constexpr double Limite=74400.;
    inline bool EnMapa(double X,double Y)
    {
        return std::abs(X)<=Limite && std::abs(Y)<=Limite;
    }

    inline bool GuardarRonda(bool Laboratorio,bool Ronda)
    {
        return Laboratorio && Ronda;
    }

    inline bool RondaValida(int Version,bool Laboratorio,bool Ronda)
    {
        return !Ronda || (Version>=3 && Laboratorio);
    }

    inline bool Separados(double Distancia,double RadioTotal,bool Ramal,bool Recolocados)
    {
        // Medio centímetro de tolerancia al volver de una posición de contacto.
        return std::isfinite(Distancia) && Distancia>=RadioTotal-(Recolocados?0.:.5)
            && (!Ramal || Distancia<=540.);
    }

    template<class Vector,class F>
    inline bool Apoyo(Vector Referencia,Vector& Punto,F Medir)
    {
        if (!EnMapa(Referencia.X,Referencia.Y) || !Medir(Referencia,Punto)) return false;
        return EnMapa(Punto.X,Punto.Y) && Punto.Z>=-24000. && std::abs(Punto.Z-Referencia.Z)<=200.;
    }

    template<class Vector,class F>
    inline bool PuedeGuardar(Vector Pie,Vector Animal,double RadioTotal,bool Ramal,F Medir)
    {
        Vector A{},B{};
        if (!Apoyo(Pie,A,Medir) || !Apoyo(Animal,B,Medir)) return false;
        return Separados(std::hypot(A.X-B.X,A.Y-B.Y),RadioTotal,Ramal,false);
    }
}
