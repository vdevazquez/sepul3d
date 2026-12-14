#pragma once
#include "Nucleo/Muestreo.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Traslado.h"
#include "linderos.h"
#include <cassert>
#include <fstream>
#include <iterator>

namespace SepEnsayoPatio
{
    using namespace SepPorte;
    static auto Abrir(const char* Ruta)
    {
        std::ifstream F(Ruta,std::ios::binary);
        assert(F);
        return std::vector<std::uint8_t>(std::istreambuf_iterator<char>(F),{});
    }
    template<typename T>
    T Leer(std::istream& F)
    {
        T V{};
        assert(F>>V);
        return V;
    }
    inline P Pie(std::istream& F){return {Leer<double>(F),Leer<double>(F),Leer<double>(F)};}
    struct Banco
    {
        std::vector<std::uint8_t> Mallas=Abrir("Content/Datos/Figuras.spl"),Clips=Abrir("Content/Datos/Movimientos.spl");
        SepGeo::Visual FiguraUE[32]{};
        SepGeo::Ciclo ClipsUE[32]{};
        SepGeo::Linderos Lindes;
        SepGeo::Muestreo Terreno;
        Banco()
        {
            assert(SepGeo::LeerEnsayo(Mallas.data(),Mallas.size(),[&](auto V){FiguraUE[V.Parte]=V;},true));
            assert(SepGeo::LeerCiclos(Clips.data(),Clips.size(),[&](auto C){ClipsUE[C.Modelo]=C;}));
            const auto N=Abrir("Content/Datos/Suelo2025.spl"),B=Abrir("Content/Datos/Borde.spl");
            SepGeo::Parche Parche;
            std::vector<std::uint8_t> Ocultas(610*610);
            assert(SepGeo::LeerBorde(B.data(),B.size(),Ocultas.data(),Ocultas.size(),Parche));
            assert(Terreno.Preparar(Parche));
            assert(SepGeo::Interpolar(N.data(),N.size(),[&](P V){Terreno.Anotar(V);},[](int,int,int){}));
            CargarLinderos(Lindes);
        }
        double Z(P V) const {double H=0.;assert(Terreno.Medir(V,H));return H;}
    };
}
