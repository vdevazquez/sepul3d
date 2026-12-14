#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>

namespace SepMedir
{
    struct Informe {
        double Mediana = 0, P95 = 0, P99 = 0, Maximo = 0, Exceso60 = 0, Exceso30 = 0;
    };
    inline Informe Resumir(double* Intervalos, std::size_t N) {
        if (N==0 || !Intervalos) return {};
        std::sort(Intervalos,Intervalos+N);
        const auto Percentil=[&](double P)
        {
            const double R=P*double(N-1);
            const auto I=static_cast<std::size_t>(R);
            return Intervalos[I]+(R-double(I))*(Intervalos[I+std::size_t(I+1<N)]-Intervalos[I]);
        };
        std::size_t E60=0,E30=0;
        for (std::size_t I=0; I<N; ++I) {
            E60+=std::size_t(Intervalos[I]>1000./60.);
            E30+=std::size_t(Intervalos[I]>1000./30.);
        }
        return {Percentil(.5),Percentil(.95),Percentil(.99),Intervalos[N-1],
                100.*double(E60)/double(N),100.*double(E30)/double(N)};
    }
}
