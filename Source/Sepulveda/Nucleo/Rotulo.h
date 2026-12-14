#pragma once
#include "Malla.h"
#include "Mision.h"
#include <cmath>

namespace SepRotulo
{
    using P=SepGeo::Posicion;

    // Dos muestras sobre el objeto, en centímetros desde el apoyo en la calle.
    // La línea de conversación sigue midiéndose desde Elvira, nunca desde aquí.
    struct Niveles
    {
        double Alto,Medio;
    };

    constexpr Niveles Alturas(Sep::Sitio Id)
    {
        using S=Sep::Sitio;
        if (Id==S::Grano || Id==S::Huellas) return {38.,6.};
        if (Id>=S::Oveja1 && Id<=S::Oveja3) return {118.,55.};
        if (Id==S::Cuenta) return {160.,87.};
        return {204.,Id==S::Corral?80.:132.};
    }

    constexpr P Resta(P U,P V) { return {U.X-V.X,U.Y-V.Y,U.Z-V.Z}; }
    constexpr P Cruz(P U,P V) { return {U.Y*V.Z-U.Z*V.Y,U.Z*V.X-U.X*V.Z,U.X*V.Y-U.Y*V.X}; }
    constexpr double Dot(P U,P V) { return U.X*V.X+U.Y*V.Y+U.Z*V.Z; }

    struct Rayo
    {
        P A,B;
        // Intersección de doble cara. Devuelve la fracción del segmento o 2 al fallar.
        double Fraccion(P U,P V,P W) const
        {
            const P D=Resta(B,A),XV=Resta(V,U),XW=Resta(W,U),N=Cruz(D,XW);
            const double Det=Dot(XV,N);
            if (std::abs(Det)<1.e-10) return 2.;
            const P S=Resta(A,U);
            const double X=Dot(S,N)/Det;
            if (X< -1.e-10 || X>1.0000000001) return 2.;
            const P T=Cruz(S,XV);
            const double Y=Dot(D,T)/Det;
            if (Y< -1.e-10 || X+Y>1.0000000001) return 2.;
            const double F=Dot(XW,T)/Det;
            return F>0. && F<1. ? F : 2.;
        }
    };

    template<class F>
    inline bool NombreVisible(Sep::Sitio Id,P Ojo,P Pie,F Libre)
    {
        if (Sep::Id(Id)<0 || Id>=Sep::Sitio::Descanso) return false;
        const auto H=Alturas(Id);
        const auto Linea=[&](double Z)
        {
            constexpr double Cerca=4.,Margen=1.8; // NearClipPlane y separación del destino.
            const P D=Resta({Pie.X,Pie.Y,Pie.Z+Z},Ojo);
            const double L=std::sqrt(Dot(D,D));
            if (!(L>Cerca+Margen && std::isfinite(L))) return false;
            const auto Punto=[&](double T)
            {
                return P{Ojo.X+D.X*T,Ojo.Y+D.Y*T,Ojo.Z+D.Z*T};
            };
            return Libre(Rayo{Punto(Cerca/L),Punto(1.-Margen/L)});
        };
        return Linea(H.Alto) && Linea(H.Medio);
    }

    // Árboles, vegetación baja y firmes no bloquean la sonda de cámara física.
    // El filtro de nombres prueba sus caras visibles separadamente. No crea colisión.
    struct Grupo
    {
        P Minimo,Maximo;
        int Componente=0,Inicio=0,Fin=0;
        bool Cruza(Rayo R) const
        {
            double T=0.,U=1.;
            const auto Eje=[&](double A,double B,double Menor,double Mayor)
            {
                const double D=B-A;
                if (std::abs(D)<1.e-12) return A>=Menor && A<=Mayor;
                const double E=(Menor-A)/D,F=(Mayor-A)/D;
                T=std::fmax(T,std::fmin(E,F));
                U=std::fmin(U,std::fmax(E,F));
                return T<=U+1.e-12;
            };
            return Eje(R.A.X,R.B.X,Minimo.X,Maximo.X) && Eje(R.A.Y,R.B.Y,Minimo.Y,Maximo.Y)
                && Eje(R.A.Z,R.B.Z,Minimo.Z,Maximo.Z);
        }

        template<class F>
        double PrimeraCara(Rayo R,F Vertice) const
        {
            double Primera=2.;
            for (int I=Inicio;I<Fin;I+=3)
                Primera=std::fmin(Primera,R.Fraccion(Vertice(I),Vertice(I+1),Vertice(I+2)));
            return Primera;
        }
    };

    template<class F,class G>
    inline void Agrupar(int Componente,int Cantidad,F Vertice,G Guardar)
    {
        constexpr int Paso=3*96;
        for (int Inicio=0;Inicio<Cantidad;Inicio+=Paso)
        {
            const int Fin=Inicio+Paso<Cantidad?Inicio+Paso:Cantidad;
            const P Primero=Vertice(Inicio);
            Grupo B{Primero,Primero,Componente,Inicio,Fin};
            for (int I=Inicio+1;I<Fin;++I)
            {
                const auto V=Vertice(I);
                B.Minimo={std::fmin(V.X,B.Minimo.X),std::fmin(V.Y,B.Minimo.Y),std::fmin(V.Z,B.Minimo.Z)};
                B.Maximo={std::fmax(V.X,B.Maximo.X),std::fmax(V.Y,B.Maximo.Y),std::fmax(V.Z,B.Maximo.Z)};
            }
            Guardar(B);
        }
    }
}
