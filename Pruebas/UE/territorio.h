#pragma once
// Geometría efectiva de las estaciones y los controles de oclusión.
#include "Nucleo/Tomas.h"
#include "Nucleo/Recorte.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Borde.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <vector>

using P=SepGeo::Posicion;
using Datos=std::vector<std::uint8_t>;
using Id=std::uint16_t;
using Entero=std::uint32_t;
static Datos Archivo(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}

struct Superficie
{
    std::vector<P> Vertices;
    std::vector<Entero> Indices,Numero;
    Id Pieza=0;
    double AjusteComparacion=0.;
    void Anadir(Entero A,Entero B,Entero C)
    {
        Indices.push_back(A);
        Indices.push_back(B);
        Indices.push_back(C);
    }
    void BuscarCota(P& Pie) const
    {
        for (std::size_t I=0;I<Indices.size();I+=3)
        {
            const P A=Vertices[Indices[I]],B=Vertices[Indices[I+1]],C=Vertices[Indices[I+2]];
            if (Pie.X<std::min({A.X,B.X,C.X}) || Pie.X>std::max({A.X,B.X,C.X}) ||
                Pie.Y<std::min({A.Y,B.Y,C.Y}) || Pie.Y>std::max({A.Y,B.Y,C.Y})) continue;
            const auto Det=[](P U,P V,P W){return (V.X-U.X)*(W.Y-U.Y)-(V.Y-U.Y)*(W.X-U.X);};
            const double D=Det(A,B,C);
            if (std::abs(D)<1.e-10) continue;
            const double U=Det(A,Pie,C)/D,V=Det(A,B,Pie)/D;
            if (U>=-1.e-7 && V>=-1.e-7 && U+V<=1.0000001)
                Pie.Z=std::max(Pie.Z,(1.-U-V)*A.Z+U*B.Z+V*C.Z);
        }
    }
};

struct Territorio
{
    std::vector<Superficie> Compartida,Base,Detalle,Vegetacion,Vehiculos;
    void Preparar()
    {
        std::array<bool,1123> Retirar{};
        std::map<std::array<double,5>,int> Aristas;
        Retirar[591]=true;
        std::ifstream F("Content/Datos/Sustituidas.json");
        char C=0;
        assert(F>>C && C=='[');
        while (C!=']')
        {
            int I=0;
            assert(F>>I && I>=0 && I<1123 && !Retirar[I]);
            Retirar[I]=true;
            assert(F>>C && (C==',' || C==']'));
        }
        const auto Borde=Archivo("Content/Datos/Borde.spl");
        SepGeo::Parche B;
        Datos Huecos(SepGeo::CeldasLab);
        assert(SepGeo::LeerBorde(Borde.data(),Borde.size(),Huecos.data(),Huecos.size(),B));
        // Los códigos temporales 10000–39999 son caras BOR1. Se reagruparán
        // por ajuste, sin alterar la geometría ni los rótulos del juego.
        assert(B.Tri<=30000);
        const auto Cortes=Archivo("Content/Datos/Recorte.spl");
        SepGeo::Recorte Limites;
        Datos Separar(SepGeo::CarasLab);
        assert(SepGeo::LeerRecorte(Cortes.data(),Cortes.size(),Separar.data(),Separar.size(),Limites));
        assert(Limites.Escalones.Compatible(B));
        auto& Muro=Compartida.emplace_back();
        Muro.Pieza=2;
        for (Entero I=0;I<B.Tri;++I)
        {
            if (Limites.Escalones.Sustituye(I)) continue;
            Muro.Numero.push_back(I);
            const Entero N=Entero(Muro.Vertices.size());
            for (int J=0;J<3;++J) Muro.Vertices.push_back(B.Vertice(B.Indice(I,J)));
            Muro.Anadir(N,N+1,N+2);
        }
        auto& Suelo=Compartida.emplace_back();
        Suelo.Pieza=1;
        const auto Nube=Archivo("Content/Datos/Suelo2025.spl");
        auto& Retenida=Base.emplace_back();
        Retenida.Pieza=1;
        assert(SepGeo::Interpolar(Nube.data(),Nube.size(),[&](P V){Suelo.Vertices.push_back(V);},
            [&](int I,int J,int K){
                int Cara=SepGeo::IndiceSuelo(I,J,K);
                assert(Cara>=0);
                if (Separar[Cara])
                {
                    const Entero N=Entero(Retenida.Vertices.size());
                    for (int V:{I,J,K}) Retenida.Vertices.push_back(Suelo.Vertices[V]);
                    Retenida.Anadir(N,N+1,N+2);
                }
                else Suelo.Anadir(I,J,K);
            },Huecos.data()));
        assert(Retenida.Vertices.size()==3*std::size_t(Limites.Originales));
        // Solo el perfil de marcha se usa en Ojo(). En la segunda vista se
        // compara el mismo emplazamiento con el acabado de cinco tabicas.
        {
            auto& Continuo=Base.emplace_back();
            Continuo.Pieza=2;
            const auto& R=Limites.Escalones;
            for (Entero I=R.Desde;I<R.Desde+R.Cantidad;++I)
            {
                Continuo.Numero.push_back(I);
                const Entero N=Entero(Continuo.Vertices.size());
                for (int J=0;J<3;++J) Continuo.Vertices.push_back(B.Vertice(B.Indice(I,J)));
                Continuo.Anadir(N,N+1,N+2);
            }
            const auto& V=R.Malla;
            for (Entero Tipo=0;Tipo<2;++Tipo)
            {
                auto& Ladera=Detalle.emplace_back();
                Ladera.Pieza=Id(2090+Tipo);
                for (Entero I=0;I<V.Tri;++I)
                {
                    if (V.Indice(I,3)!=Tipo) continue;
                    const Entero N=Entero(Ladera.Vertices.size());
                    for (int J=0;J<3;++J) Ladera.Vertices.push_back(V.Vertice(V.Indice(I,J)));
                    Ladera.Anadir(N,N+1,N+2);
                }
            }
        }
        auto& Exterior=Detalle.emplace_back();
        Exterior.Pieza=1;
        for (int I=0;I<Limites.Exteriores;++I) for (int J=0;J<3;++J)
        {
            Exterior.Indices.push_back(Entero(Exterior.Vertices.size()));
            Exterior.Vertices.push_back(Limites.Vertice(I,J));
        }
        const auto Original=Archivo("Content/Datos/Maqueta.spl");
        assert(SepGeo::Leer(Original.data(),Original.size(),[&](const SepGeo::Bloque& M)
        {
            if (M.Id==-2) return; // El cuerpo de colisión del ensayo no aparece en ninguna de las vistas.
            auto& S=(M.Id>=0 && Retirar[M.Id]?Base:Compartida).emplace_back();
            S.Pieza=M.Id>=0?Id(10+M.Id):1;
            S.Vertices.reserve(M.N);
            for (Entero I=0;I<M.N;++I) S.Vertices.push_back(M.Vertice(I));
            for (Entero I=0;I<3*M.Tri;I+=3)
            {
                const auto A=M.Indice(I),D=M.Indice(I+1),E=M.Indice(I+2);
                if (M.Id==-1 && SepGeo::Central(A) && SepGeo::Central(D) && SepGeo::Central(E)) continue;
                if (M.Id>=0 && !Retirar[M.Id]) for (int J=0;J<3;++J)
                {
                    const auto U=S.Vertices[M.Indice(I+J)],V=S.Vertices[M.Indice(I+(J+1)%3)],W=S.Vertices[M.Indice(I+(J+2)%3)];
                    if (U.Z==V.Z && U.Z<W.Z) Aristas[{U.X,U.Y,V.X,V.Y,U.Z}]=M.Id;
                }
                S.Anadir(A,D,E);
            }
        }));
        const auto Visual=Archivo("Content/Datos/Ensayos.spl");
        Entero Firme=0;
        assert(SepGeo::LeerEnsayo(Visual.data(),Visual.size(),[&](const SepGeo::Visual& M)
        {
            if (M.Parte==2006)
            {
                assert(M.N%4==0 && M.Tri==M.N/2);
                for (Entero I=0;I<M.N;I+=4)
                {
                    auto& Cierre=Detalle.emplace_back();
                    for (int J=0;J<4;++J) Cierre.Vertices.push_back(M.Vertice(I+J).P);
                    const auto U=Cierre.Vertices[3],W=Cierre.Vertices[2];
                    const auto IdArista=Aristas.find({U.X,U.Y,W.X,W.Y,U.Z});
                    assert(IdArista!=Aristas.end());
                    Cierre.Pieza=Id(3000+IdArista->second);
                    for (int J=0;J<6;++J) Cierre.Indices.push_back(M.Indice(I/4*6+J)-I);
                    for (auto J:Cierre.Indices) assert(J<4);
                }
                return;
            }
            auto& Capas=M.Parte==2005 ? Vehiculos :
                        ((M.Parte==2004 || M.Parte==2009 || M.Parte==2010) ? Vegetacion : Detalle);
            auto& S=Capas.emplace_back();
            if (M.Parte==2003)
            {
                assert(Firme<4096);
                S.Pieza=Id(40000+Firme++);
                // Solo en el contraste con Blender. La representación nativa
                // conserva la lámina de .5 mm en el canal y 10 mm en el resto.
                S.AjusteComparacion=M.Canal()?.35:-.6;
            }
            // Las bandas temporales permiten distinguir los acabados conservando la parte.
            // La sillería del Regidor y los torreones pertenecen a la misma 0540.
            else S.Pieza=Id((M.Regidor()?45000:M.Torreones()?46000:M.Enrasada()?30000:
                            M.Caliza() || M.Muro()?35000:5000)+M.Parte);
            S.Vertices.reserve(M.N);
            S.Indices.reserve(3*M.Tri);
            for (Entero I=0;I<M.N;++I) S.Vertices.push_back(M.Vertice(I).P);
            for (Entero I=0;I<3*M.Tri;++I) S.Indices.push_back(M.Indice(I));
        }));
    }
    P Ojo(P Pie) const
    {
        Pie.Z=-1.e8;
        Compartida[0].BuscarCota(Pie);
        Compartida[1].BuscarCota(Pie);
        Base[0].BuscarCota(Pie);
        Base[1].BuscarCota(Pie);
        assert(Pie.Z>3500. && Pie.Z<15000.);
        Pie.Z+=165.;
        return Pie;
    }
};
