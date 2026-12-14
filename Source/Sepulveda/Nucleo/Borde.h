#pragma once
#include "Relieve.h"

namespace SepGeo
{
    // Borde del desnivel de Barbacana. Índices locales de celda de la malla LiDAR.
    // La alternativa vacía mantiene intactas todas las celdas del ensayo original.
    struct Parche
    {
        std::uint32_t Celdas=0, N=0, Tri=0;
        const std::uint8_t* Pares = nullptr;
        const std::uint8_t* Puntos = nullptr;
        const std::uint8_t* Indices = nullptr;
        std::uint32_t Fila(std::uint32_t I) const { return Escalar<std::uint32_t>(Pares+8*I); }
        std::uint32_t Columna(std::uint32_t I) const { return Escalar<std::uint32_t>(Pares+8*I+4); }
        Posicion Vertice(std::uint32_t I) const
        {
            const auto* P=Puntos+12*I;
            return Unreal(Escalar<float>(P),Escalar<float>(P+4),Escalar<float>(P+8));
        }
        std::uint32_t Indice(std::uint32_t I,std::uint32_t J) const
        {
            return Escalar<std::uint32_t>(Indices+16*I+4*J);
        }
    };
    constexpr int LadoCelda=LadoLab-1;
    constexpr int CeldasLab=LadoCelda*LadoCelda;

    inline bool LeerBorde(const std::uint8_t* P, std::size_t Bytes,
                          std::uint8_t* Mascara, std::size_t Longitud, Parche& Destino)
    {
        if (!P || Bytes<16 || !Mascara || Longitud!=CeldasLab || std::memcmp(P,"BOR1",4)) return false;
        Parche B;
        B.Celdas=Escalar<std::uint32_t>(P+4);
        B.N=Escalar<std::uint32_t>(P+8);
        B.Tri=Escalar<std::uint32_t>(P+12);
        if (B.Celdas>CeldasLab || B.N>1000000 || B.Tri>2000000) return false;
        if ((!B.Celdas && (B.N||B.Tri)) || (B.Celdas && (B.N<3 || !B.Tri))) return false;
        if (16+8*B.Celdas+12*B.N+16*B.Tri!=Bytes) return false;
        B.Pares=P+16;
        B.Puntos=B.Pares+8*B.Celdas;
        B.Indices=B.Puntos+12*B.N;
        std::memset(Mascara,0,Longitud);
        for (std::uint32_t I=0; I<B.Celdas; ++I)
        {
            if (B.Fila(I)>=LadoCelda || B.Columna(I)>=LadoCelda) return false;
            const auto K=B.Fila(I)*LadoCelda+B.Columna(I);
            if (Mascara[K]) return false;
            Mascara[K]=1;
        }
        for (std::uint32_t I=0; I<B.N; ++I)
        {
            const auto Q=B.Vertice(I);
            if (!(std::abs(Q.X)<=Semilado && std::abs(Q.Y)<=Semilado && std::abs(Q.Z)<25000)) return false;
        }
        for (std::uint32_t I=0; I<B.Tri; ++I)
        {
            if (B.Indice(I,0)>=B.N || B.Indice(I,1)>=B.N || B.Indice(I,2)>=B.N || B.Indice(I,3)>2) return false;
            if (B.Indice(I,0)==B.Indice(I,1) || B.Indice(I,1)==B.Indice(I,2) || B.Indice(I,2)==B.Indice(I,0)) return false;
        }
        Destino=B;
        return true;
    }
}
