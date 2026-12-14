#pragma once
#include "Malla.h"

// Geometría únicamente visual. El adaptador usa la malla de colisión independiente SPL1.
// Nunca se infiere un hueco transitable de los detalles de una fachada fotointerpretada.
namespace SepGeo
{
    struct PuntoVisual {
        Posicion P, Normal;
        float U, V;
        std::uint8_t R, G, B, A;
    };
    struct Visual {
        std::uint32_t Parte, N, Tri, Medio;
        float Rugosidad, Metal;
        const std::uint8_t* Puntos;
        const std::uint8_t* Indices;

        PuntoVisual Vertice(std::uint32_t I) const {
            const auto* P = Puntos + 36 * I;
            return {Unreal(Escalar<float>(P), Escalar<float>(P+4), Escalar<float>(P+8)),
                    {Escalar<float>(P+16), Escalar<float>(P+12), Escalar<float>(P+20)},
                    Escalar<float>(P+24), Escalar<float>(P+28), P[32], P[33], P[34], P[35]};
        }
        std::uint32_t Indice(std::uint32_t I) const {
            return Escalar<std::uint32_t>(Indices + 4 * I);
        }
    };
    template<typename F>
    inline bool LeerEnsayo(const std::uint8_t* P, std::size_t Restante, F Visitar, bool Figuras = false) {
        if (!P || Restante < 8 || std::memcmp(P, Figuras ? "FIG1" : "VIS1", 4) != 0) return false;
        const auto Total = Escalar<std::uint32_t>(P+4);
        if (!Total || Total > 4096) return false;
        Restante -= 8;
        P += 8;
        int Completos = 0;
        for (std::uint32_t I = 0; I < Total; ++I) {
            if (Restante < 24) return false;
            const auto Id = Escalar<std::uint32_t>(P);
            const auto NV = Escalar<std::uint32_t>(P+4), NT = Escalar<std::uint32_t>(P+8);
            if (Figuras) { if (Id!=I || Total!=25) return false; }
            else if (Id == 591) Completos |= 1;
            else if (Id == 540) Completos |= 2;
            else if (Id == 586) Completos |= 4;
            else if (Id == 394) Completos |= 8;
            else if (Id == 551) Completos |= 2048;
            else if (Id == 821) Completos |= 4096;
            else if (Id == 2008) Completos |= 8192;
            else if (Id >= 2001 && Id <= 2007) Completos |= 16 << (Id - 2001);
            else if (Id < 2100 || Id >= 5000) return false;
            if (NV < 3 || NV > 500000 || NT < 1 || NT > 500000) return false;
            const std::size_t Bytes = 24 + 36 * NV + 12 * NT;
            if (Restante < Bytes) return false;
            Visual B{Id, NV, NT, Escalar<std::uint32_t>(P+12), Escalar<float>(P+16), Escalar<float>(P+20),
                     P+24, P+24+36*NV};
            if (!(B.Rugosidad>=0 && B.Rugosidad<=1 && B.Metal>=0 && B.Metal<=1)) return false;
            for (std::uint32_t V = 0; V < NV; ++V) {
                const auto Q = B.Vertice(V);
                const auto N = Q.Normal;
                if (!(std::abs(Q.P.X) < 75001 && std::abs(Q.P.Y) < 75001 && std::abs(Q.P.Z) < 25000 &&
                      std::abs(N.X*N.X+N.Y*N.Y+N.Z*N.Z-1.)<.03 &&
                      std::isfinite(Q.U) && std::isfinite(Q.V))) return false;
            }
            for (std::uint32_t K = 0; K < 3 * NT; ++K) {
                if (B.Indice(K) >= NV) return false;
            }
            Visitar(B);
            P += Bytes;
            Restante -= Bytes;
        }
        return Restante == 0 && (Figuras || Completos == 16383);
    }
}
