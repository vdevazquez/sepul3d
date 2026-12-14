#pragma once
#include "Ensayo.h"
#include "Indicios.h"
#include "Mision.h"

namespace SepOficio
{
    using P=SepGeo::Posicion;

    // Dos utilerías del relato. Sus medidas son provisionales e independientes.
    // Inicio de vértices y de caras en las dos primitivas originales FIG1.
    struct Aro
    {
        P Centro{};
        double RadioY=0.,RadioZ=0.,Espesor=0.;
        std::uint32_t Vertice=0,N=0,Cara=0,Tri=0;
        bool Contiene(std::uint32_t I) const{return I>=Cara && I<Cara+Tri;}
        bool EsCompatible(const SepGeo::Visual& M) const
        {
            if (!N || !Tri || Vertice+N>M.N || Cara+Tri>M.Tri) return false;
            for (std::uint32_t I=Vertice;I<Vertice+N;++I)
            {
                const auto Q=M.Vertice(I).P;
                const double Radio=std::hypot((Q.Y-Centro.Y)/RadioY,(Q.Z-Centro.Z)/RadioZ);
                if (std::abs(Q.X-Centro.X)>Espesor+.01 || std::abs(Radio-1.)>(Espesor+.01)/RadioY) return false;
            }
            for (std::uint32_t I=0;I<M.Tri*3;++I)
            {
                const auto V=M.Indice(I);
                if ((V>=Vertice && V<Vertice+N)!=Contiene(I/3)) return false;
            }
            return true;
        }
    };
    constexpr Aro Molinero(int Modelo)
    {
        if (Modelo==10) return {{-14.3,0.,110.9},24.7,25.7,1.7,360,240,180,384};
        if (Modelo==23) return {{-9.9,-102.4,56.8},49.2,53.,3.1,2584,280,1724,448};
        return {};
    }
    inline constexpr double GiroCuenta=2.9;
    constexpr bool Carro(int Modelo) { return Modelo==9 || Modelo==22; }
    constexpr bool Mesa(int Modelo) { return Modelo==10 || Modelo==18; }
    template<typename F>
    inline P PataDeMesa(const SepGeo::PlanoIndicio& Base,P Local,F Suelo)
    {
        if (Local.Z<35.)
        {
            const double Salto=Suelo(Base.Mundo(Local))-Base.Origen.Z;
            Local.Z+=Salto*std::fmin(1.,1.-Local.Z/47.);
        }
        return Local;
    }

    struct Apoyo
    {
        double Cabeceo=0.,Balanceo=0.,Alzada=0.;
        P Girar(P Local) const
        {
            // Equivalente a un FRotator(Pitch,0,Roll) relativo al carro.
            const double CP=std::cos(Cabeceo),SP=std::sin(Cabeceo),CR=std::cos(Balanceo),SR=std::sin(Balanceo);
            const double Z=CR*Local.Z-SR*Local.Y;
            return {CP*Local.X-SP*Z,CR*Local.Y+SR*Local.Z,SP*Local.X+CP*Z+Alzada};
        }
        template<typename F>
        P Puntal(const SepGeo::PlanoIndicio& Base,P Local,F Suelo) const
        {
            if (std::abs(Local.Y)<60. || std::abs(Local.Z)>.01) return Local;
            const double Escala=std::cos(Cabeceo)*std::cos(Balanceo);
            for (int I=0;I<4;++I)
            {
                const P Pie=Base.Mundo(Girar(Local));
                Local.Z+=(Suelo(Pie)-Pie.Z)/Escala;
            }
            return Local;
        }
    };
    template<typename F>
    inline Apoyo Asentar(const SepGeo::PlanoIndicio& Base,const SepGeo::Visual& M,F Suelo)
    {
        // El eje y las ruedas son rígidos. La inclinación lateral la fijan
        // los dos puntales y el cabeceo busca contacto en las dos llantas.
        Apoyo R;
        R.Balanceo=-std::atan2(Suelo(Base.Mundo({0.,70.5,0.}))-Suelo(Base.Mundo({0.,-70.5,0.})),141.);
        for (int I=0;I<4;++I)
        {
            double Neg=1.e7,Pos=1.e7;
            for (std::uint32_t V=0;V<M.N;++V)
            {
                const auto Q=M.Vertice(V).P;
                if (Q.Z>7. || std::abs(Q.X)<40.) continue;
                const P Pie=Base.Mundo(R.Girar(Q));
                double& D=Q.X>0.?Pos:Neg;
                D=std::fmin(D,Pie.Z-Suelo(Pie));
            }
            if (std::abs(Neg)>35. || std::abs(Pos)>35.) return {};
            R.Alzada-=(Neg+Pos)*.5;
            R.Cabeceo-=std::atan2(Pos-Neg,113.2);
        }
        return R;
    }
    inline bool Visible(const Sep::Estado& E,int I)
    {
        return E.Sacos[I]!=Sep::Ubicacion::Horno ||
               (E.Pan()<=8 && (E.DiaDesenlace==0 || E.Hay(Sep::Hecho::Reparar)));
    }
    // La carga usa un anclaje móvil en el lomo. Ángulos de escena en grados.
    struct Albarda
    {
        P Anclaje{},Escala{.42,1.5,1.229};
        double Rumbo=0.,Balanceo=0.,Cabeceo=0.;
    };
    constexpr Albarda EnMula(int I)
    {
        const double L=I?1.:-1.;
        // Con acimut ±90° el cabeceo local de 0,041 rad pasa al eje
        // longitudinal del saco. Se suma al balanceo de 0,13 rad.
        constexpr double Angulo=(.041+.13)*180./3.14159265358979323846;
        return {{5.7,L*44.7,100.6},{.42,1.5,1.229},L*90.,L*Angulo,0.};
    }
    constexpr P EnPuesto(int I){return {-15.9,I?61.2:-61.2,91.};}
    constexpr P EnCarro(int I){return {26.,I?25.7:-25.7,67.9};}
}
