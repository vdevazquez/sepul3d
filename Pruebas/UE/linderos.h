#pragma once
#include "Nucleo/Flanco.h"
#include <fstream>
#include <iterator>
#include <cassert>
#include <string>

// Los mismos bloques de la partida y las huellas absolutas del lote.
// Las caras de la rasante no se duplican como bordes de colisión.
inline void CargarLinderos(SepGeo::Linderos& Paredes)
{
    std::ifstream F("Content/Datos/Maqueta.spl",std::ios::binary);
    const std::vector<std::uint8_t> Datos(std::istreambuf_iterator<char>(F),{});
    assert(SepGeo::Leer(Datos.data(),Datos.size(),[&](const SepGeo::Bloque& B){Paredes.Edificio(B);}));
    std::ifstream G("Pruebas/UE/prismas.txt");
    int N=0;
    G>>N;
    assert(N>=460);
    for (int I=0;I<N;++I)
    {
        int Id=0,Clase=0,M=0;
        double Desde=0.,Alto=0.;
        G>>Id>>Clase>>M>>Desde>>Alto;
        assert(Id==10000+I && M>=3 && M<=32);
        SepGeo::HuellaMueble H;
        if (Desde>-250.) assert(H.Acotar(Desde*100.,(Desde+Alto)*100.));
        for (int J=0;J<M;++J)
        {
            double E=0.,S=0.;
            G>>E>>S;
            assert(H.Incluir(SepGeo::Unreal(E,S,0.)));
        }
        Paredes.Enser(H);
    }
    G>>std::ws;
    assert(G.eof());
}
