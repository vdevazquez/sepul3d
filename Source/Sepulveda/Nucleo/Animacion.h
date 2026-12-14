#pragma once
#include "Ensayo.h"

namespace SepGeo
{
    // Matriz afín de 3 x 4 sobre un vértice de la figura en reposo, ya en coordenadas UE.
    struct Transformacion {
        float Matriz[12]{};
        Posicion Aplicar(double X,double Y,double Z,bool EsPunto) const {
            const double W = EsPunto ? 1. : 0.;
            const auto* M = Matriz;
            return {X*M[0]+Y*M[1]+Z*M[2]+W*M[3],
                    X*M[4]+Y*M[5]+Z*M[6]+W*M[7],
                    X*M[8]+Y*M[9]+Z*M[10]+W*M[11]};
        }
    };
    struct Ciclo {
        std::uint32_t Modelo = 0, N = 0, Partes = 0, Cuadros = 0;
        float Velocidad = 0, Duracion = 0;
        bool EnEspera() const {return Modelo>=25 && Modelo<32;}
        const std::uint8_t* Rangos = nullptr;
        const std::uint8_t* Animacion = nullptr;

        std::uint32_t Inicio(std::uint32_t I) const { return Escalar<std::uint32_t>(Rangos+8*I); }
        std::uint32_t Cantidad(std::uint32_t I) const { return Escalar<std::uint32_t>(Rangos+8*I+4); }
        float Valor(float Fase, std::uint32_t Columna) const {
            const float T = (Fase-std::floor(Fase))*float(Cuadros);
            const auto K = static_cast<std::uint32_t>(T);
            const float Alfa = T-float(K);
            const auto Paso = 12+48*Partes;
            const auto* Base = Animacion+4*Columna;
            return Escalar<float>(Base+(K%Cuadros)*Paso)*(1-Alfa)+Escalar<float>(Base+((K+1)%Cuadros)*Paso)*Alfa;
        }
        // Origen de la pieza «Testera y cabezada» de mula.glb en centímetros.
        Posicion Testera(float Fase,float Peso) const {
            if (Modelo!=7 || Partes<2) return {};
            return Pose(1,Fase,Peso).Aplicar(83.,0.,148.1,true);
        }
        Posicion Ancla(float Fase,float Peso) const {
            return {Valor(Fase,0)*Peso+Escalar<float>(Animacion-12)*(1-Peso),
                    Valor(Fase,1)*Peso+Escalar<float>(Animacion-8)*(1-Peso),
                    Valor(Fase,2)*Peso+Escalar<float>(Animacion-4)*(1-Peso)};
        }
        Transformacion Pose(std::uint32_t I, float Fase, float Peso) const {
            Transformacion M;
            for (std::uint32_t J=0; J<12; ++J)
                M.Matriz[J] = (1-Peso)*((J%5)==0 ? 1.f : 0.f) + Peso*Valor(Fase,3+I*12+J);
            return M;
        }
    };

    template<typename F>
    inline bool LeerCiclos(const std::uint8_t* P, std::size_t Restante, F Visitar) {
        if (!P || Restante < 8 || std::memcmp(P,"ANM1",4) || Escalar<std::uint32_t>(P+4)!=12) return false;
        Restante-=8;
        P+=8;
        constexpr std::uint32_t Ids[12]={5,7,15,16,17,25,26,27,28,29,30,31};
        for (std::uint32_t I=0; I<12; ++I) {
            if (Restante<24) return false;
            Ciclo C;
            C.Modelo=Escalar<std::uint32_t>(P);
            C.N=Escalar<std::uint32_t>(P+4);
            C.Partes=Escalar<std::uint32_t>(P+8);
            C.Cuadros=Escalar<std::uint32_t>(P+12);
            C.Velocidad=Escalar<float>(P+16);
            C.Duracion=Escalar<float>(P+20);
            if (C.Modelo!=Ids[I] || C.N<3 || C.N>500000 || !C.Partes || C.Partes>512 || C.Partes<(C.Modelo==7?17U:(C.Modelo==16?12U:10U)) ||
                C.Cuadros<2 || C.Cuadros>600 ||
                (C.EnEspera() ? (C.Velocidad!=0.f || C.Cuadros!=120 || C.Duracion!=12.f || C.Partes<13) :
                                !(C.Velocidad>0 && C.Velocidad<1000)) ||
                !(C.Duracion>.01f && C.Duracion<20)) return false;
            const auto Bytes = 36+8*C.Partes+(12+48*C.Partes)*C.Cuadros;
            if (Bytes>Restante) return false;
            C.Rangos=P+24;
            C.Animacion=C.Rangos+8*C.Partes+12;
            for (std::uint32_t J=0; J<3; ++J)
                if (!(std::abs(Escalar<float>(C.Animacion-12+4*J))<10000)) return false;
            std::uint32_t Offset=0;
            for (std::uint32_t J=0; J<C.Partes; ++J) {
                if (C.Inicio(J)!=Offset || C.Cantidad(J)==0 || C.Cantidad(J)>C.N-Offset) return false;
                Offset+=C.Cantidad(J);
            }
            if (Offset!=C.N) return false;
            for (std::uint32_t K=0; K<(3+C.Partes*12)*C.Cuadros; ++K)
                if (!(std::abs(Escalar<float>(C.Animacion+4*K))<10000)) return false;
            Visitar(C);
            Restante-=Bytes;
            P+=Bytes;
        }
        return Restante==0;
    }
}
