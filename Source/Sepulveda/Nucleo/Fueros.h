#pragma once
#include "Recinto.h"

// Recuperación en Los Fueros, en centímetros y ejes de Unreal.
// El perfil conserva las esquinas catastrales. El banco contiene únicamente
// apoyos de salida válidos para el escenario entregado, sin rutas añadidas.
namespace SepFueros
{
    using SepRescate::P;
    using SepRescate::Tramo;
    using SepRescate::Resultado;
    using SepRescate::Dist2;
    using SepRescate::Cruza;
    struct Destino { P Pie; bool Calle; };
#include "Fueros.inl"

    inline bool Cerca(P Q,double Radio)
    {
        return Q.Y> -2200.-Radio && Q.Y<2100.+Radio && Q.X> -5600.-Radio && Q.X< -4000.+Radio;
    }
    inline bool Invade(P Q,double Radio)
    {
        return Cerca(Q,Radio) && SepRescate::Toca(Q,Pretil,Radio);
    }
    inline bool Separa(P A,P B,double Radio=6.1)
    {
        if (!Cerca(A,330.) || !Cerca(B,330.)) return false;
        for (std::size_t I=0,J=std::size(Pretil)-1;I<std::size(Pretil);J=I++)
            if (Cruza({A,B},{Pretil[J],Pretil[I]},Radio)) return true;
        return false;
    }
    inline bool Necesita(P A,P B,bool Ramal,double RE,double RM)
    {
        return Invade(A,RE-.05) || Invade(B,RM-.05) || (Ramal && Separa(A,B));
    }

    // Mismo reparto triangular que LDR1. Se consulta la cota anterior para
    // distinguir la calle de un apoyo en la banda baja al otro lado del muro.
    inline double CotaAnterior(P Q)
    {
        const double Fila=std::clamp((-Q.X-3800.)*.02,0.,40.);
        const double Col=std::clamp((Q.Y+2300.)*.02,0.,90.);
        const int F=std::min(39,int(Fila)),C=std::min(89,int(Col));
        const double U=Fila-F,V=Col-C;
        const auto* T=Antes[F];
        const auto* B=Antes[F+1];
        return U+V<=1. ? T[C]*(1.-U-V)+B[C]*U+T[C+1]*V :
                        B[C+1]*(U+V-1.)+B[C]*(1.-V)+T[C+1]*(1.-U);
    }

    inline bool ApoyoAnterior(P AntesDe,P Actual,int PlanoGuardado,bool Laboratorio)
    {
        // El perfil anterior puede estar hasta 2,34 m por encima del nuevo pie.
        // Exigir coincidencia con la cota histórica y una traza actual válida.
        return Laboratorio && PlanoGuardado>=1 && PlanoGuardado<PrimerPretil &&
               Cerca(AntesDe,90.) && Dist2(AntesDe,Actual)<=.01 &&
               std::abs(AntesDe.Z-CotaAnterior(AntesDe))<5. &&
               std::abs(AntesDe.Z-Actual.Z)<=300.;
    }

    inline bool SinCasas(P A,P B,double Radio)
    {
        for (const auto& L:Catastro) if (Cruza({A,B},L,Radio)) return false;
        return true;
    }
    inline bool RamalLibre(P A,P B)
    {
        if (!SinCasas(A,B,10.) || Separa(A,B,10.)) return false;
        for (const auto& L:Otros) if (Cruza({A,B},L,10.)) return false;
        return true;
    }
    struct Apoyo { P Pie; double Coste; };
    template<std::size_t N>
    inline void Opciones(P Q,const Destino (&Lugares)[N],std::vector<Apoyo>& Lista)
    {
        const auto Inicio=Lista.size();
        if (!Cerca(Q,390.)) return;
        const double Z=CotaAnterior(Q);
        for (const auto& D:Lugares)
        {
            const double L2=Dist2(Q,D.Pie);
            if (L2>380.*380. || (!D.Calle && Z-D.Pie.Z>145.)) continue;
            if (!SinCasas(Q,D.Pie,4.5)) continue;
            const auto H=D.Pie.Z-Z;
            Lista.push_back({D.Pie,L2+.55*H*H+(D.Calle?0.:2300.)});
        }
        std::stable_sort(Lista.begin()+Inicio,Lista.end(),
                         [](const Apoyo& A,const Apoyo& B){return A.Coste<B.Coste;});
    }

    template<typename F>
    inline Resultado Recuperar(P& A,P& B,int PlanoGuardado,bool Laboratorio,bool Ramal,
                               double RE,double RM,F Aceptar)
    {
        if (PlanoGuardado<1 || PlanoGuardado>Plano) return Resultado::Imposible;
        if (!Laboratorio || !Necesita(A,B,Ramal,RE,RM)) return Resultado::SinCambio;
        if (PlanoGuardado==Plano || std::abs(RE-27.5)>.0001 || std::abs(RM-57.)>.0001)
            return Resultado::Imposible;
        const bool MoverA=Invade(A,RE-.05),MoverB=Invade(B,RM-.05);
        std::vector<Apoyo> Humana,Mula;
        if (MoverA) Opciones(A,Arriera,Humana);
        else Humana.push_back({A,0.});
        if (MoverB) Opciones(B,Bestia,Mula);
        else Mula.push_back({B,0.});
        const double Minimo=Ramal?184.:RE+RM+6.;
        const auto Buscar=[&]()
        {
            double Mejor=1.e10;
            P U{},V{};
            bool Correccion=false;
            for (const auto& X:Humana)
            {
                if (X.Coste>=Mejor) break;
                for (const auto& Y:Mula)
                {
                    const double Suma=X.Coste+Y.Coste;
                    if (Suma>=Mejor) break;
                    const double L2=Dist2(X.Pie,Y.Pie);
                    if (L2<Minimo*Minimo || (Ramal && L2>310.*310.)) continue;
                    if (Ramal && (std::abs(X.Pie.Z-Y.Pie.Z)>.48*std::sqrt(L2) ||
                                  !RamalLibre(X.Pie,Y.Pie))) continue;
                    P PruebaA=X.Pie,PruebaB=Y.Pie;
                    if (!Aceptar(PruebaA,PruebaB)) continue;
                    U=PruebaA;
                    V=PruebaB;
                    Mejor=Suma;
                    Correccion=true;
                    break;
                }
            }
            if (Correccion)
            {
                A=U;
                B=V;
                return true;
            }
            return false;
        };
        if (!Buscar())
        {
            if (!Ramal || (MoverA && MoverB)) return Resultado::Imposible;
            if (!MoverA) Opciones(A,Arriera,Humana);
            if (!MoverB) Opciones(B,Bestia,Mula);
            if (!Buscar()) return Resultado::Imposible;
        }
        return Resultado::Reubicada;
    }
}
