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
        // La variante histórica de BA01 se elige al crear el componente. VIS1 no cambia.
        bool ReponerAsfalto=false;

        // El octeto superior de Medio especifica el material. Un valor cero
        // conserva el sombreado de vértice de las ediciones anteriores.
        bool Enrasada() const { return (Medio>>24)==5 && Parte!=2003; }
        bool Caliza() const { return ((Medio>>24)==1 && Parte!=2003) || Enrasada(); }
        std::uint32_t Plaza() const {
            if (Parte!=2003) return 0;
            return (Medio>>24)==2 ? 1u : (Medio>>24)==3 ? 5u : 0u;
        }
        bool Muro() const { return Parte>=2100 && (Medio>>24)==12; }
        bool Trigo() const { return Parte==2003 && (Medio>>24)==4; }
        bool Canal() const { return Parte==2003 && (Medio>>24)==6; }
        bool Jardin() const { return Parte==2003 && (Medio>>24)==7; }
        bool Carcel() const { return Parte==2003 && (Medio>>24)==15; }
        bool Regidor() const { return Parte==540 && (Medio>>24)==16; }
        bool Torreones() const { return Parte==540 && (Medio>>24)==17; }
        bool Fabrica() const { return Regidor() || Torreones(); }
        bool Barbacana() const { return Parte==2003 && (Medio>>24)==18; }
        bool Hiladas() const { return Barbacana() && !ReponerAsfalto; }
        bool Asfalto() const { return (Parte==2003 && (Medio>>24)==14) || (Barbacana() && ReponerAsfalto); }
        bool Tono() const { return Asfalto() || Hiladas() || (Parte==2003 && (Medio>>24)==13); }
        bool Atlas() const { return Canal() || Trigo() || Carcel(); }
        bool UVLimitada() const { return Atlas() || Regidor(); }
        std::uint32_t Calzada() const
        {
            const auto M=Medio>>24;
            return Parte==2003 && M>=8 && M<=11 ? M : 0;
        }
        bool FirmeConMapa() const { return Plaza()!=0 || Atlas() || Jardin() || Tono() || Calzada()!=0; }
        std::uint32_t ColorMedio() const { return Medio&0x00ffffff; }

        PuntoVisual Vertice(std::uint32_t I) const {
            const auto* P = Puntos + 36 * I;
            double U=Escalar<float>(P+24),V=Escalar<float>(P+28);
            if (ReponerAsfalto && Barbacana())
            {
                // ENU local guardado en metros, con origen de tesela entero de BA01.
                U=Escalar<float>(P)/1.82-16.;
                V=1.-Escalar<float>(P+4)/1.82+17.;
            }
            if (Muro())
            {
                // La V del GLB ya incorpora la inversión hecha al exportar desde Blender.
                U/=88./3.;
                V=1.-(1.-V-75.5)/(44./3.);
            }
            return {Unreal(Escalar<float>(P), Escalar<float>(P+4), Escalar<float>(P+8)),
                    {Escalar<float>(P+16), Escalar<float>(P+12), Escalar<float>(P+20)},
                    float(U), float(V), P[32], P[33], P[34], P[35]};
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
            if (Figuras) { if (Id!=I || Total!=32) return false; }
            else if (Id == 591) Completos |= 1;
            else if (Id == 540) Completos |= 2;
            else if (Id == 586) Completos |= 4;
            else if (Id == 394) Completos |= 8;
            else if (Id == 551) Completos |= 2048;
            else if (Id == 821) Completos |= 4096;
            else if (Id == 2008) Completos |= 8192;
            else if (Id == 2009) Completos |= 16384;
            else if (Id == 2010) Completos |= 32768;
            else if (Id >= 2001 && Id <= 2007) Completos |= 16 << (Id - 2001);
            else if (Id < 2100 || Id >= 5000) return false;
            if (NV < 3 || NV > 500000 || NT < 1 || NT > 500000) return false;
            const std::size_t Bytes = 24 + 36 * NV + 12 * NT;
            if (Restante < Bytes) return false;
            Visual B{Id, NV, NT, Escalar<std::uint32_t>(P+12), Escalar<float>(P+16), Escalar<float>(P+20),
                     P+24, P+24+36*NV};
            if ((B.Medio>>24)!=0 && (Figuras || (!B.Caliza() && !B.FirmeConMapa() && !B.Muro() && !B.Fabrica()))) return false;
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
        return Restante == 0 && (Figuras || Completos == 65535);
    }
}
