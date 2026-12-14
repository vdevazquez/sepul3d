#pragma once
#include "Malla.h"

namespace SepGeo
{
    // Las aristas del parche coinciden con filas y columnas originales, sin superposición.
    // Muestras LiDAR procesadas en Arte/Nube. El paso de salida no equivale a precisión de campo.
    constexpr int Borde = 119;
    constexpr int LadoRef = 62;
    constexpr int Semilado = 15250;
    constexpr bool Central(int I) {
        return I/300 >= Borde && I/300 < Borde+LadoRef && I%300 >= Borde && I%300 < Borde+LadoRef;
    }
    constexpr int Local(int I) { return (I/300-Borde)*LadoRef + I%300-Borde; }

    constexpr int LadoLab = 611;
    template<typename FV,typename FT>
    inline bool Interpolar(const std::uint8_t* P, std::size_t Bytes, FV Vertice, FT Cara, const std::uint8_t* Omitidas=nullptr) {
        if (!P || Bytes!=8+LadoLab*LadoLab*4 || std::memcmp(P,"LDR1",4) ||
            Escalar<std::uint32_t>(P+4)!=LadoLab) return false;
        for (int I=0; I<LadoLab; ++I) {
            for (int J=0; J<LadoLab; ++J) {
                const double Z=Escalar<float>(P+8+(I*LadoLab+J)*4);
                if (!(Z>-250. && Z<250.)) return false;
                Vertice(Posicion{double(Semilado-I*50),double(J*50-Semilado),Z*100.});
            }
        }
        for (int I=0; I<LadoLab-1; ++I) {
            for (int J=0; J<LadoLab-1; ++J) {
                if (Omitidas && Omitidas[I*(LadoLab-1)+J]) continue;
                const int A=I*LadoLab+J;
                Cara(A,A+LadoLab,A+1);
                Cara(A+LadoLab+1,A+1,A+LadoLab);
            }
        }
        return true;
    }
}
