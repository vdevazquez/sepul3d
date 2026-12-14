#pragma once
#include "Borde.h"
#include "Caliza.h"
#include <array>

namespace SepTalud
{
    using P=SepGeo::Posicion;
    // Perfil de la pared de Barbacana de Arte/Geometria/Barbacana/Muro.
    // Las secciones posteriores de BOR1 también usan los materiales 1 y 2.
    constexpr std::uint32_t Muestras=370,Caras=598;
    constexpr P Eje{.86877727,-.495203044,0.};
    constexpr P Origen{2675.,2375.,7550.};
    constexpr double Ancho=8800./3.,Alto=4400./3.;
    struct Punto
    {
        P Pos,Normal,Tangente;
        double U,V;
        bool Invertir;
        std::uint8_t R,G,B;
    };

    inline bool EnPared(const SepGeo::Parche& M,std::uint32_t I)
    {
        return I<Caras && I<M.Tri && M.Indice(I,3)>0 && M.Indice(I,3)<=2 &&
            M.Indice(I,0)<Muestras && M.Indice(I,1)<Muestras && M.Indice(I,2)<Muestras;
    }

    inline std::uint8_t Canal(int SRGB)
    {
        const double X=SRGB/255.;
        const double Lineal=X<=.04045 ? X/12.92 : std::pow((X+.055)/1.055,2.4);
        return std::uint8_t(std::lround(255.*Lineal));
    }

    template<class F>
    inline bool Resolver(const SepGeo::Parche& M,F Emitir)
    {
        using namespace SepCaliza;
        if (M.N<Muestras || M.Tri<Caras) return false;
        std::array<P,Muestras> Normales{};
        int Total=0;
        for (std::uint32_t I=0;I<Caras;++I)
        {
            if (!EnPared(M,I)) continue;
            const auto A=M.Vertice(M.Indice(I,0)),B=M.Vertice(M.Indice(I,1)),C=M.Vertice(M.Indice(I,2));
            const auto N=Cruz(Resta(C,A),Resta(B,A)); // cambio ENU a NEU
            if (!(Producto(N,N)>1.e-10)) return false;
            for (int J=0;J<3;++J)
            {
                auto& Media=Normales[M.Indice(I,J)];
                Media=Sumar(Media,N);
            }
            ++Total;
        }
        if (Total!=324) return false;
        for (std::uint32_t I=0;I<Caras;++I)
        {
            if (!EnPared(M,I)) continue;
            for (int J=0;J<3;++J)
            {
                const auto Id=M.Indice(I,J);
                const auto Q=M.Vertice(Id);
                const auto N=Unitario(Normales[Id]);
                // U recorre las hiladas y V crece hacia abajo en las texturas de UE.
                auto U=Unitario(Cruz(P{0.,0.,1.},N));
                if (Producto(U,Eje)<0.) U=Escalar(U,-1.);
                const auto D=Resta(Q,Origen);
                const double X=Producto(D,Eje)/Ancho,Y=1.-D.Z/Alto;
                if (!(X>0. && X<1. && Y>0. && Y<1. && Producto(U,Eje)>0.)) return false;
                // El mapa ya oscurece la zona de contacto con el suelo.
                Emitir(Id,Punto{Q,N,U,X,Y,Cruz(N,U).Z>0.,Canal(180),Canal(173),Canal(159)});
            }
        }
        return true;
    }
}
