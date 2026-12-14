#pragma once
#include "Ensayo.h"

namespace SepCaliza
{
    // U y V de la primitiva de mampostería están en metros. Se conservan
    // en VIS1 y solo se dividen por el periodo al preparar la malla gráfica.
    inline constexpr double Periodo=3.;
    using P=SepGeo::Posicion;
    // La mayor parte de los paños admite múltiplos de 1/128 en FP16. El muro
    // de Los Fueros llega a 26 periodos, donde hace falta el paso 1/64.
    // En T01, T02, ES01 y Regidor, [0,1] admite 1/2048.
    // Mantiene UV0 para inspección. El material suma UV1 y UV2 antes del
    // muestreo, sin tomar la parte fraccionaria en las costuras de la tesela.
    struct EjePlaza
    {
        float Grueso,Fino;
    };
    inline EjePlaza Desdoblar(float Q,bool Atlas=false)
    {
        const float Escala=Atlas ? 2048.f : std::abs(Q)>16.f ? 64.f : 128.f;
        const float Grueso=std::round(Q*Escala)*(1.f/Escala);
        return {Grueso,Q-Grueso};
    }
    struct Derivadas
    {
        P U{},V{};
    };
    inline P Sumar(P A,P B) {return {A.X+B.X,A.Y+B.Y,A.Z+B.Z};}
    inline P Escalar(P A,double K) {return {A.X*K,A.Y*K,A.Z*K};}
    inline P Resta(P A,P B) {return {A.X-B.X,A.Y-B.Y,A.Z-B.Z};}
    inline P Cruz(P A,P B) {return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X};}
    inline double Producto(P A,P B){return A.X*B.X+A.Y*B.Y+A.Z*B.Z;}
    inline P Unitario(P A){return Escalar(A,1./std::sqrt(Producto(A,A)));}

    // dP/du y dP/dv ponderados por área. La base conserva la lateralidad de
    // cada isla UV al intercambiar norte y este. Se aíslan los UV degenerados.
    template<typename F>
    inline bool Tangentes(const SepGeo::Visual& M,Derivadas* Datos,std::size_t Capacidad,F Emitir)
    {
        if ((!M.Caliza() && !M.Muro() && !M.Fabrica() && !M.FirmeConMapa()) || !Datos || Capacidad<M.N) return false;
        for (std::uint32_t I=0;I<M.N;++I) Datos[I]={};
        for (std::uint32_t I=0;I<M.Tri*3;I+=3)
        {
            const auto A=M.Vertice(M.Indice(I)),B=M.Vertice(M.Indice(I+1)),C=M.Vertice(M.Indice(I+2));
            const double U=B.U-A.U,V=B.V-A.V,R=C.U-A.U,S=C.V-A.V,Det=U*S-V*R;
            if (std::abs(Det)<1.e-12) continue;
            const P L=Resta(B.P,A.P),H=Resta(C.P,A.P),N=Cruz(L,H);
            const double Peso=std::sqrt(Producto(N,N))/Det;
            const P X=Escalar(Resta(Escalar(L,S),Escalar(H,V)),Peso);
            const P Y=Escalar(Resta(Escalar(H,U),Escalar(L,R)),Peso);
            for (std::uint32_t J=0;J<3;++J)
            {
                auto& D=Datos[M.Indice(I+J)];
                D.U=Sumar(D.U,X);
                D.V=Sumar(D.V,Y);
            }
        }
        if (M.FirmeConMapa() && !M.Jardin() && M.Calzada()!=11 && !M.Hiladas())
        {
            // El pavimento se proyecta en planta con la misma orientación en todo
            // el sector. Sumamos los ejes horizontales de las caras ponderados
            // por área. Así un recorte muy pequeño no gira la normal de la junta.
            P EjeU{},EjeV{};
            for (std::uint32_t I=0;I<M.N;++I)
            {
                EjeU=Sumar(EjeU,Datos[I].U);
                EjeV=Sumar(EjeV,Datos[I].V);
            }
            // ES01 y las teselas periódicas de Canvas invierten el eje V de Blender.
            // En LF01 y las hiladas de BA01 las tangentes se siguen resolviendo por vértice al curvarse el eje.
            const double Orientacion=M.Canal() || M.Calzada()?-1.:1.;
            if (!(Orientacion*(EjeU.X*EjeV.Y-EjeU.Y*EjeV.X)>1.e-10)) return false;
            for (std::uint32_t I=0;I<M.N;++I)
            {
                const auto N=M.Vertice(I).Normal;
                if (!(N.Z>(M.Calzada()?.001:M.Canal()?.1:.5))) return false;
                const auto Pendiente=[&](P A){return P{A.X,A.Y,-(N.X*A.X+N.Y*A.Y)/N.Z};};
                Datos[I]={Pendiente(EjeU),Pendiente(EjeV)};
            }
        }
        for (std::uint32_t I=0;I<M.N;++I)
        {
            const auto& D=Datos[I];
            const auto N=Unitario(M.Vertice(I).Normal);
            P U=Resta(D.U,Escalar(N,Producto(N,D.U)));
            const bool Plano=Producto(U,U)<1.e-16;
            if (Plano) U=Cruz(N,std::abs(N.Z)>.98 ? P{0.,1.,0.}:P{0.,0.,1.});
            U=Unitario(U);
            const double Signo=Producto(Cruz(N,U),D.V);
            if (!std::isfinite(Signo) || !std::isfinite(U.X+U.Y+U.Z)) return false;
            Emitir(I,U,Signo<0.,Plano);
        }
        return true;
    }
}
