#pragma once
#include "Ramal.h"
#include <algorithm>
#include <cmath>

namespace SepGeo
{
    // Perfil lógico de cuello y testera medido en el ciclo de la mula.
    // La migración del plano 6 conserva el hueco de la testera. En marcha
    // y al pedir ayuda se consideran además la grupa y el flanco cargado.
    constexpr double RadioTestera=36.5;
    struct EjeAnimal
    {
        Posicion Proximal{},Distal{};
        bool Presente=false;
        double Grosor=RadioTestera;
        Posicion Cercano(Posicion P) const
        {
            const double X=Distal.X-Proximal.X,Y=Distal.Y-Proximal.Y;
            const double T=std::clamp(((P.X-Proximal.X)*X+(P.Y-Proximal.Y)*Y)/
                                       std::fmax(.000001,X*X+Y*Y),0.,1.);
            return {Proximal.X+X*T,Proximal.Y+Y*T,0.};
        }
        double Hueco(Posicion Pie,double Radio=27.5) const
        {
            if (!Presente) return 1.e9;
            const auto Q=Cercano(Pie);
            return std::hypot(Pie.X-Q.X,Pie.Y-Q.Y)-Radio-Grosor;
        }
    };

    struct Cuello : EjeAnimal
    {
        EjeAnimal Grupa{},Flanco{};
        Cuello()=default;
        Cuello(Posicion A,Posicion B,bool Activo):EjeAnimal{A,B,Activo} {}
        double Despeje(Posicion Pie,double Radio=27.5) const
        {
            return std::min({Hueco(Pie,Radio),Grupa.Hueco(Pie,Radio),Flanco.Hueco(Pie,Radio)});
        }
    };

    template<typename F>
    inline Cuello Testera(MarchaAnimal M,F Altura)
    {
        const double X=std::cos(M.Giro),Y=std::sin(M.Giro);
        const auto Punto=[&](double D){return Posicion{M.Centro.X+X*D,M.Centro.Y+Y*D,M.Centro.Z};};
        const double Inclinacion=std::atan(std::clamp((Altura(Punto(35.))-Altura(Punto(-35.)))/70.,-.30,.30));
        const double C=std::cos(Inclinacion),S=std::sin(Inclinacion);
        Cuello Perfil{Punto(45.*C-112.*S),Punto(111.*C-130.*S),true};
        Perfil.Grupa={Punto(-25.),Punto(-std::fmax(61.,64.8*C+109.3*S)),true,36.5};
        Perfil.Flanco={Punto(-13.5-120.*S),Punto(13.5-120.*S),true,59.5};
        return Perfil;
    }

    template<typename F>
    inline MarchaAnimal Admitir(MarchaAnimal Antes,MarchaAnimal Propuesta,Posicion Pie,F Altura,double Radio=27.5)
    {
        if (std::hypot(Antes.Centro.X-Pie.X,Antes.Centro.Y-Pie.Y)>=264.) return Propuesta;
        const auto Limite=std::fmin(.01,Testera(Antes,Altura).Despeje(Pie,Radio));
        if (Testera(Propuesta,Altura).Despeje(Pie,Radio)>=Limite) return Propuesta;
        const double Dx=Propuesta.Centro.X-Antes.Centro.X,Dy=Propuesta.Centro.Y-Antes.Centro.Y;
        const double Delta=std::remainder(Propuesta.Giro-Antes.Giro,6.283185307179586);
        const auto Interpolar=[&](double T)
        {
            return MarchaAnimal{{Antes.Centro.X+Dx*T,Antes.Centro.Y+Dy*T,Antes.Centro.Z},Antes.Giro+Delta*T};
        };
        double Libre=0.,Ocupado=1.;
        for (int J=0;J<10;++J)
        {
            const double T=(Libre+Ocupado)*.5;
            if (Testera(Interpolar(T),Altura).Despeje(Pie,Radio)>=Limite) Libre=T;
            else Ocupado=T;
        }
        return Interpolar(Libre);
    }

    // Rechaza un paso que atravesaría a la mula. Si al restaurar una partida
    // vieja ya hay solape se permite cualquier maniobra que aumente el hueco.
    inline double FraccionTramo(EjeAnimal Eje,Posicion Antes,Posicion Deseado,double Radio=27.5)
    {
        if (!Eje.Presente) return 1.;
        const double Dx=Deseado.X-Antes.X,Dy=Deseado.Y-Antes.Y;
        const double D=std::hypot(Dx,Dy);
        if (D<1.e-8) return 1.;
        const double Espacio=Eje.Hueco(Antes,Radio);
        if (Espacio>=D) return 1.;
        const double Limite=std::fmin(Espacio,0.)-1.e-7;
        // La distancia entre dos segmentos tiene su mínimo en un extremo,
        // en una de las dos proyecciones o en un corte propio. Al probar esos
        // puntos tampoco se atraviesa la cápsula con una trayectoria tangente.
        const auto Hueco=[&](double T)
        {
            return Eje.Hueco({Antes.X+Dx*T,Antes.Y+Dy*T,Antes.Z},Radio);
        };
        double T1=1.,Minimo=Hueco(1.);
        const auto Probar=[&](double T)
        {
            if (T<=0. || T>=1.) return;
            const double H=Hueco(T);
            if (H<Minimo) {T1=T; Minimo=H;}
        };
        const auto Proyeccion=[&](Posicion P)
        {
            Probar(((P.X-Antes.X)*Dx+(P.Y-Antes.Y)*Dy)/(D*D));
        };
        Proyeccion(Eje.Proximal);
        Proyeccion(Eje.Distal);
        const double U=Eje.Distal.X-Eje.Proximal.X,V=Eje.Distal.Y-Eje.Proximal.Y;
        const double A=Eje.Proximal.X-Antes.X,B=Eje.Proximal.Y-Antes.Y;
        const double Denominador=Dx*V-Dy*U;
        if (std::abs(Denominador)>1.e-10)
        {
            const double E=(A*Dy-B*Dx)/Denominador;
            if (E>=0. && E<=1.) Probar((A*V-B*U)/Denominador);
        }
        if (Minimo>=Limite) return 1.;
        double T0=0.;
        for (int I=0;I<23;++I)
        {
            const double T=(T0+T1)*.5;
            if (Hueco(T)>=Limite) T0=T; else T1=T;
        }
        return T0;
    }

    inline double FraccionPaso(const Cuello& V,Posicion Antes,Posicion Deseado,double Radio=27.5)
    {
        return std::min({FraccionTramo(V,Antes,Deseado,Radio),FraccionTramo(V.Grupa,Antes,Deseado,Radio),
                         FraccionTramo(V.Flanco,Antes,Deseado,Radio)});
    }
}
