#pragma once
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>

// Sin enlaces al motor. SPL1 contiene datos little-endian, compatibles con el destino Win64.
namespace SepGeo
{
    struct Posicion {
        double X, Y, Z;
    };

    // EPSG:25830 relativo al origen E=437250 N=4572050 h=900 m.
    constexpr Posicion Unreal(double Este, double Norte, double Altura) {
        return {Norte * 100.0, Este * 100.0, Altura * 100.0};
    }

    template<typename T>
    inline T Escalar(const std::uint8_t* P) {
        static_assert(sizeof(T) == 4, "Campo SPL1 de cuatro bytes");
        T Valor{};
        std::memcpy(&Valor, P, sizeof(T));
        return Valor;
    }

    struct Bloque {
        std::int32_t Id;
        std::uint32_t N, Tri;
        const std::uint8_t* Vertices;
        const std::uint8_t* Indices;

        Posicion Vertice(std::uint32_t I) const {
            const auto* P = Vertices + 12 * I;
            return Unreal(Escalar<float>(P), Escalar<float>(P + 4), Escalar<float>(P + 8));
        }
        std::uint32_t Indice(std::uint32_t I) const {
            return Escalar<std::uint32_t>(Indices + 4 * I);
        }
    };

    template<typename F>
    inline bool Leer(const std::uint8_t* P, std::size_t Restante, F Visitar) {
        if (!P || Restante < 12 || std::memcmp(P, "SPL1", 4) != 0) return false;
        const auto Total = Escalar<std::uint32_t>(P+4);
        if ((Total != 1124 && Total != 1125) || Escalar<std::uint32_t>(P+8) != 0) return false;
        Restante -= 12;
        P += 12;
        for (std::uint32_t I = 0; I < Total; ++I) {
            if (Restante < 12) return false;
            const auto Id = Escalar<std::int32_t>(P);
            const auto NV = Escalar<std::uint32_t>(P+4), NT = Escalar<std::uint32_t>(P+8);
            if (Id != (I == 1124 ? -2 : std::int32_t(I) - 1)) return false;
            if (NV < 3 || NV > 90000 || !NT || NT > 178802) return false;
            if (I == 0 && (NV != 90000 || NT != 178802)) return false;
            const std::size_t Bytes = 12 * (1 + NV + NT);
            if (Restante < Bytes) return false;
            Bloque B{Id, NV, NT, P + 12, P + 12 * (1 + NV)};
            for (std::uint32_t V = 0; V < NV; ++V) {
                const auto Q = B.Vertice(V);
                if (!(std::abs(Q.X) < 75001 && std::abs(Q.Y) < 75001 && std::abs(Q.Z) < 25000)) return false;
            }
            for (std::uint32_t K = 0; K < 3 * NT; ++K) {
                if (B.Indice(K) >= NV) return false;
            }
            Visitar(B);
            P += Bytes;
            Restante -= Bytes;
        }
        return Restante == 0;
    }
}
