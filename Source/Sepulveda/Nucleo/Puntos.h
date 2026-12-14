#pragma once
#include "Guardar.h"
#include "Malla.h"
#include "Convivencia.h"

namespace Sep
{
    // Las historias se reproducen por el mismo reductor que usa la interacción.
    // No se copian bits de un JSON al estado jugable ni se ejecutan órdenes de presentación.
    struct PuntoControl
    {
        Estado Caso;
        SepGeo::Posicion Pie{}, Animal{};
        bool Laboratorio=false;
        std::array<SepCalle::Caminante,3> EnCalle{}; // Lope, vecino y vecina.
        double Rumbo=0, Mirada=0, Inclinacion=0, Distancia=0, GiroMula=0, Fraccion=0, Tiempo=0;
    };

    inline bool LeerPunto(const std::uint8_t* P, std::size_t Bytes, int Seleccion, PuntoControl& Destino)
    {
        using SepGeo::Escalar;
        if (!P || Bytes<12) return false;
        const bool Viajeros=std::memcmp(P,"PUN2",4)==0;
        if ((!Viajeros && std::memcmp(P,"PUN1",4)) ||
            Escalar<std::int32_t>(P+4)!=VersionPartida || Escalar<std::int32_t>(P+8)!=9 ||
            Seleccion<1 || Seleccion>9) return false;
        P+=12;
        Bytes-=12;
        PuntoControl Candidato;
        for (int I=1; I<=9; ++I)
        {
            if (Bytes<56) return false;
            const int Numero=Escalar<std::int32_t>(P);
            const int Capa=Escalar<std::int32_t>(P+4);
            const int Pasos=Escalar<std::int32_t>(P+8);
            if (Numero!=I || (Capa!=0 && Capa!=1) || Pasos<1 || Pasos>1024) return false;
            PuntoControl C;
            C.Laboratorio=Capa!=0;
            double Datos[11]{};
            for (int J=0; J<11; ++J)
            {
                Datos[J]=Escalar<float>(P+12+J*4);
                if (!std::isfinite(Datos[J])) return false;
            }
            for (int J=0; J<4; ++J) if (std::abs(Datos[J])>150.) return false;
            C.Pie=SepGeo::Unreal(Datos[0],Datos[1],0.);
            C.Animal=SepGeo::Unreal(Datos[2],Datos[3],0.);
            C.Rumbo=Datos[4];
            C.Mirada=Datos[5];
            C.Inclinacion=Datos[6];
            C.Distancia=Datos[7]*100.;
            C.GiroMula=Datos[8];
            C.Fraccion=Datos[9];
            C.Tiempo=Datos[10];
            if (C.Distancia<110. || C.Distancia>540. || C.Fraccion<0. || C.Fraccion>=1. ||
                C.Tiempo<0 || C.Tiempo>86400 || std::abs(C.Inclinacion)>1.4) return false;
            P+=56;
            Bytes-=56;
            if (Viajeros)
            {
                if (Bytes<60) return false;
                for (int J=0;J<3;++J)
                {
                    const auto Presente=Escalar<std::uint32_t>(P);
                    const double X=Escalar<float>(P+4),Y=Escalar<float>(P+8);
                    const double A=Escalar<float>(P+12),V=Escalar<float>(P+16);
                    P+=20;
                    Bytes-=20;
                    if (!Presente)
                    {
                        if (X!=0. || Y!=0. || A!=0. || V!=0.) return false;
                        continue;
                    }
                    if (Presente!=1 || (!J && !C.Laboratorio) || !(std::abs(X)<150. && std::abs(Y)<150.) ||
                        !(std::abs(A)<3.15 && V>=0. && V<=9.)) return false;
                    const auto Pie=SepGeo::Unreal(X,Y,0.);
                    if (SepCalle::Dist(Pie,C.Pie)<53.1 || SepCalle::Dist(Pie,C.Animal)<82.6) return false;
                    for (int K=0;K<J;++K)
                        if (C.EnCalle[K].Presente && SepCalle::Dist(Pie,C.EnCalle[K].Pos)<51.3) return false;
                    C.EnCalle[J]={Pie,A,V*100.,true};
                }
            }
            Registro Ref{};
            const auto Esperados=Ref.size()*sizeof(std::int32_t);
            if (Bytes<16*std::size_t(Pasos)+Esperados) return false;
            for (int Paso=0; Paso<Pasos; ++Paso)
            {
                const int Instante=Escalar<std::int32_t>(P);
                const int Lugar=Escalar<std::int32_t>(P+4);
                const int Accion=Escalar<std::int32_t>(P+8);
                const int Extra=Escalar<std::int32_t>(P+12);
                P+=16;
                Bytes-=16;
                if (Instante<C.Caso.Tiempo || Instante>C.Caso.Tiempo+1440 || Lugar<0 || Lugar>=Lugares ||
                    Accion< -1 || Accion>=int(Acto::Total) || Extra<0 || Extra>=(1<<Personas)) return false;
                Avanzar(C.Caso,Instante-C.Caso.Tiempo);
                if (Accion==-1)
                {
                    if (Extra>=Personas || !Conversar(C.Caso,Sitio(Lugar),Sitio(Extra),true)) return false;
                }
                else if (!Aplicar(C.Caso,Sitio(Lugar),Acto(Accion),{true,Extra,true})) return false;
            }
            std::memcpy(Ref.data(),P,Esperados);
            P+=Esperados;
            Bytes-=Esperados;
            Estado Validado;
            if (!Recuperar(Ref,Validado) || Validado.Tiempo<C.Caso.Tiempo ||
                Validado.Tiempo>C.Caso.Tiempo+1440) return false;
            Avanzar(C.Caso,Validado.Tiempo-C.Caso.Tiempo);
            if (Guardar(C.Caso)!=Ref) return false;
            if (Numero==Seleccion) Candidato=C;
        }
        if (Bytes) return false;
        Destino=Candidato;
        return true;
    }
}
