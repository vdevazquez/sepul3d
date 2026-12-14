#pragma once
#include "Malla.h"

namespace SepTejido
{
    // Coordenadas locales de cada prenda, anteriores a la animación.
    // Se mantienen estables para que la trama acompañe al movimiento.
    struct Muestra
    {
        float X=0.,Y=0.,Z=0.,Codigo=0.;
        int Tipo() const { return int(Codigo)%32; }
        SepGeo::Posicion Trama() const
        {
            const int K=Tipo();
            double U=X+.716*Z,V=Y+.28*Z-.137*X;
            if (K==9 || K==10) {U=Z+.616*X;V=Y-.23*X-.21*Z;}
            if (K==6) U+=.014*std::sin(Y*58.+7.*X);
            const double Escala=K==6?6.7:K==10?2.54:K==12?4.7:5.7;
            return {U*Escala,V*Escala,0.};
        }
    };
    struct Pieza
    {
        std::uint32_t Modelo=0,N=0;
        const std::uint8_t* Datos=nullptr;
        Muestra Leer(std::uint32_t I) const
        {
            const auto* P=Datos+16*I;
            return {SepGeo::Escalar<float>(P),SepGeo::Escalar<float>(P+4),
                    SepGeo::Escalar<float>(P+8),SepGeo::Escalar<float>(P+12)};
        }
    };
    template<typename F>
    inline bool LeerHilos(const std::uint8_t* P,std::size_t Largo,F Visitar)
    {
        if (!P || Largo<8 || std::memcmp(P,"HIL1",4) || SepGeo::Escalar<std::uint32_t>(P+4)!=23) return false;
        Largo-=8;
        P+=8;
        constexpr std::uint32_t Modelos[]={0,1,2,3,4,5,6,7,11,12,13,15,16,17,20,21,25,26,27,28,29,30,31};
        for (auto Modelo:Modelos)
        {
            if (Largo<8 || SepGeo::Escalar<std::uint32_t>(P)!=Modelo) return false;
            const auto N=SepGeo::Escalar<std::uint32_t>(P+4);
            if (!N || N>500000 || Largo<8+16*N) return false;
            Pieza B{Modelo,N,P+8};
            for (std::uint32_t I=0;I<N;++I)
            {
                const auto Q=B.Leer(I);
                if (!(std::abs(Q.X)<10.f && std::abs(Q.Y)<10.f && std::abs(Q.Z)<10.f &&
                      Q.Codigo>=0.f && Q.Codigo<=148.f && std::floor(Q.Codigo)==Q.Codigo && Q.Tipo()<=20))
                    return false;
            }
            if (!Visitar(B)) return false;
            Largo-=8+16*N;
            P+=8+16*N;
        }
        return !Largo;
    }
}
