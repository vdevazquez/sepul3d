#pragma once
#include "Relieve.h"
#include "Tabicas.h"

namespace SepGeo
{
    constexpr int CarasLab=2*(LadoLab-1)*(LadoLab-1);
    // El índice de la segunda cara no depende del vértice desde el que se empiece a leer.
    inline int IndiceSuelo(int A,int B,int C)
    {
        const int Lado=A<B ? 0 : 1;
        const int Origen=Lado ? A-LadoLab-1 : A;
        if (Origen<0 || Origen/LadoLab>=LadoLab-1 || Origen%LadoLab>=LadoLab-1 ||
            B!=Origen+(Lado?1:LadoLab) || C!=Origen+(Lado?LadoLab:1)) return -1;
        return 2*((Origen/LadoLab)*(LadoLab-1)+Origen%LadoLab)+Lado;
    }
    template<typename F>
    inline void Pesos(int Indice,Posicion P,F Usar)
    {
        const int Celda=Indice/2;
        const int Fila=Celda/(LadoLab-1),Columna=Celda%(LadoLab-1);
        const int A=Fila*LadoLab+Columna,B=A+LadoLab;
        const double U=(P.Y+Semilado)*.02-Columna,T=(Semilado-P.X)*.02-Fila;
        if (Indice%2) { Usar(B,1.-U);Usar(B+1,U+T-1.);Usar(A+1,1.-T); }
        else { Usar(A,1.-U-T);Usar(B,T);Usar(A+1,U); }
    }

    // REC1 solo afecta a la presentación del suelo. Las caras completas se
    // conservan en la sección de contacto, incluidas las recortadas en la vista B.
    struct Recorte
    {
        int Originales=0,Exteriores=0;
        SepTabicas::Presentacion Escalones;
        const std::uint8_t* Tri=nullptr;
        int Indice(int I) const {return Escalar<std::int32_t>(Tri+I*40);}
        Posicion Vertice(int I,int J) const {
            const auto* V=Tri+I*40+4+12*J;
            return Unreal(Escalar<float>(V),Escalar<float>(V+4),Escalar<float>(V+8));
        }
    };
    inline bool LeerRecorte(const std::uint8_t* P,std::size_t Bytes,std::uint8_t* Mascara,
                            std::size_t Espacio,Recorte& Salida)
    {
        if (!P || Bytes<12 || std::memcmp(P,"REC1",4)!=0 || !Mascara || Espacio!=CarasLab) return false;
        Recorte R;
        R.Originales=Escalar<std::int32_t>(P+4);
        R.Exteriores=Escalar<std::int32_t>(P+8);
        if (R.Originales<1 || R.Originales>CarasLab || R.Exteriores<1 || R.Exteriores>CarasLab ||
            Bytes<std::size_t(12+4*R.Originales+40*R.Exteriores)) return false;
        const auto Fin=std::size_t(12+4*R.Originales+40*R.Exteriores);
        if (!SepTabicas::Leer(P+Fin,Bytes-Fin,R.Escalones)) return false;
        std::memset(Mascara,0,Espacio);
        int Previa=-1;
        for (int I=0;I<R.Originales;++I)
        {
            const int Actual=Escalar<std::int32_t>(P+12+I*4);
            if (Actual<=Previa || Actual>=CarasLab) return false;
            Mascara[Actual]=1;
            Previa=Actual;
        }
        R.Tri=P+12+R.Originales*4;
        for (int I=0;I<R.Exteriores;++I)
        {
            const int Fuente=R.Indice(I);
            if (Fuente<0 || Fuente>=CarasLab || !Mascara[Fuente]) return false;
            for (int J=0;J<3;++J)
            {
                const auto Q=R.Vertice(I,J);
                if (!(std::abs(Q.X)<=Semilado && std::abs(Q.Y)<=Semilado && std::abs(Q.Z)<25000.)) return false;
                bool Dentro=true;
                Pesos(Fuente,Q,[&](int,double W){ Dentro= Dentro && W>=-.00005 && W<=1.00005; });
                if (!Dentro) return false;
            }
            const auto A=R.Vertice(I,0),B=R.Vertice(I,1),C=R.Vertice(I,2);
            if ((B.Y-A.Y)*(C.X-A.X)-(B.X-A.X)*(C.Y-A.Y)<=0.) return false;
        }
        Salida=R;
        return true;
    }
}
