#pragma once
#include "Malla.h"
#include <algorithm>
#include <array>
#include <iterator>
#include <vector>

// Recuperación de partidas de la Subida. La planta reciente cierra un
// espacio que antes formaba una continuidad con la calle. La migración
// solo toca las posiciones al cargar. F6 y la marcha nunca la ejecutan.
namespace SepRescate
{
    using P=SepGeo::Posicion;
    struct Tramo {P A,B;};
#include "Recinto.inl"

    inline double Cuadrado(double X) {return X*X;}
    inline double Dist2(P A,P B) {return Cuadrado(A.X-B.X)+Cuadrado(A.Y-B.Y);}
    inline double Dist2(P A,Tramo L)
    {
        const double X=L.B.X-L.A.X,Y=L.B.Y-L.A.Y;
        const double U=A.X-L.A.X,V=A.Y-L.A.Y;
        const double S=(X*U+Y*V)/std::fmax(.000001,X*X+Y*Y);
        const double T=std::fmin(1.,std::fmax(0.,S));
        return Cuadrado(U-X*T)+Cuadrado(V-Y*T);
    }

    template<std::size_t N>
    inline bool Toca(P Q,const P (&Anillo)[N],double R)
    {
        bool Dentro=false;
        for (std::size_t I=0,J=N-1;I<N;J=I++)
        {
            const P A=Anillo[I],B=Anillo[J];
            if (R>0. && Dist2(Q,Tramo{A,B})<R*R) return true;
            if ((A.X>Q.X)!=(B.X>Q.X) && Q.Y<A.Y+(B.Y-A.Y)*(Q.X-A.X)/(B.X-A.X))
                Dentro=!Dentro;
        }
        return Dentro;
    }

    inline bool EnCierre(P Q,double Radio)
    {
        if (Q.X<Minimo.X-Radio || Q.X>Maximo.X+Radio || Q.Y<Minimo.Y-Radio || Q.Y>Maximo.Y+Radio)
            return false;
        return Toca(Q,Bolsa,0.) || Toca(Q,Tapia,Radio);
    }

    inline bool Necesita(P A,P B,double RE,double RM)
    {
        // Medio milímetro absorbe la cuantización al reabrir el perfil.
        return EnCierre(A,RE-.05) || EnCierre(B,RM-.05);
    }

    inline bool Local(P Q)
    {
        return Q.X>=Desde.X && Q.Y>=Desde.Y && Q.X<=Hasta.X && Q.Y<=Hasta.Y;
    }

    // Barrido analítico en planta contra las aristas catastrales originales.
    // Impide que la salida atraviese la casa por una diferencia de cota.
    inline bool Cruza(Tramo Eje,Tramo Borde,double Radio)
    {
        const auto Lado=[](Tramo L,P Q)
        {
            return (L.B.X-L.A.X)*(Q.Y-L.A.Y)-(L.B.Y-L.A.Y)*(Q.X-L.A.X);
        };
        if (Lado(Eje,Borde.A)*Lado(Eje,Borde.B)<0. && Lado(Borde,Eje.A)*Lado(Borde,Eje.B)<0.)
            return true;
        const double R2=Radio*Radio;
        return Dist2(Eje.A,Borde)<R2 || Dist2(Eje.B,Borde)<R2 ||
               Dist2(Borde.A,Eje)<R2 || Dist2(Borde.B,Eje)<R2;
    }

    inline bool EnLaCalle(P A,P B,double Radio)
    {
        if (!Local(A) || !Local(B)) return false;
        for (Tramo L:Parcelas) if (Cruza({A,B},L,Radio)) return false;
        return true;
    }

    inline bool SinTapia(P A,P B,double Radio)
    {
        for (std::size_t I=0,J=std::size(Tapia)-1;I<std::size(Tapia);J=I++)
            if (Cruza({A,B},{Tapia[J],Tapia[I]},Radio)) return false;
        return true;
    }

    struct Destino
    {
        P Pie;
        double Coste;
        int Orden;
        bool Medido=false,Libre=false;
    };
    using Lista=std::vector<Destino>;
    enum class Resultado {SinCambio,Reubicada,Imposible};

    inline void Opciones(Lista& Salidas,P Inicio,double Radio)
    {
        Salidas.clear();
        // La cara de la calle discurre de oeste a este. La normal izquierda
        // en el plano Este, Norte se convierte aquí a Norte, Este.
        int Id=0;
        for (std::size_t I=1;I<std::size(Frente);++I)
        {
            const P A=Frente[I-1],B=Frente[I];
            const double L=std::sqrt(Dist2(A,B)),X=B.X-A.X,Y=B.Y-A.Y;
            const int Pasos=int(std::ceil(L/16.));
            for (int J=0;J<=Pasos;++J)
            {
                const double T=double(J)/Pasos;
                for (double Margen:{9.,38.,76.,122.})
                {
                    const double D=(Radio+Margen)/L;
                    const P Q{A.X+X*T+Y*D,A.Y+Y*T-X*D,0.};
                    Salidas.push_back({Q,Dist2(Q,Inicio),Id++});
                }
            }
        }
        const auto Antes=[](const Destino& A,const Destino& B)
        {
            return A.Coste==B.Coste ? A.Orden<B.Orden : A.Coste<B.Coste;
        };
        std::sort(Salidas.begin(),Salidas.end(),Antes);
    }

    // Hasta disponer de una pareja válida se trabaja en copias. Medir valida
    // el apoyo en la misma Subida con el radio ampliado, y asigna Z. Ramal
    // comprueba obstáculos de la escena actual entre ambas posiciones.
    template<class Suelo,class Cuerda>
    inline Resultado Recuperar(P& Pie,P& Mula,bool Laboratorio,bool Juntos,double RE,double RM,
                                Suelo Medir,Cuerda Ramal)
    {
        if (!Laboratorio || !Necesita(Pie,Mula,RE,RM)) return Resultado::SinCambio;
        const P Inicio[]={Pie,Mula};
        const double Radios[]={RE,RM};
        const bool Mover[]={EnCierre(Pie,RE-.05),EnCierre(Mula,RM-.05)};
        Lista Salidas[2];
        for (int K=0;K<2;++K)
        {
            if (Mover[K]) Opciones(Salidas[K],Inicio[K],Radios[K]);
            else Salidas[K].push_back({Inicio[K],0.,0,true,true});
        }
        const auto Valido=[&](Destino& D,int K)
        {
            if (!D.Medido)
            {
                D.Medido=true;
                const double R=Radios[K]+4.;
                D.Libre=!EnCierre(D.Pie,R) && EnLaCalle(Inicio[K],D.Pie,4.5) &&
                         EnLaCalle(D.Pie,D.Pie,R) && Medir(D.Pie,R,K!=0 || Juntos)
                         && std::isfinite(D.Pie.Z);
            }
            return D.Libre;
        };
        P Salida[2]{};
        const auto Buscar=[&]()
        {
            // El coste ordenado en XY es una cota inferior. El desnivel se
            // aplica únicamente a los candidatos que pueden mejorarla.
            double Mejor=1.e30;
            bool Hay=false;
            for (auto& A:Salidas[0])
            {
                if (A.Coste>=Mejor) break;
                if (!Valido(A,0)) continue;
                const double CosteA=A.Coste+.35*Cuadrado(A.Pie.Z-Pie.Z);
                if (CosteA>=Mejor) continue;
                for (auto& B:Salidas[1])
                {
                    if (CosteA+B.Coste>=Mejor) break;
                    const double D2=Dist2(A.Pie,B.Pie);
                    if (D2<Cuadrado(RE+RM+6.) || (Juntos && D2>310.*310.) || !Valido(B,1)) continue;
                    const double Coste=CosteA+B.Coste+.35*Cuadrado(B.Pie.Z-Mula.Z);
                    if (Coste>=Mejor) continue;
                    if (Juntos && (!SinTapia(A.Pie,B.Pie,10.) || !Ramal(A.Pie,B.Pie))) continue;
                    Mejor=Coste;
                    Salida[0]=A.Pie;
                    Salida[1]=B.Pie;
                    Hay=true;
                }
            }
            return Hay;
        };
        if (!Buscar())
        {
            if (!Juntos || (Mover[0] && Mover[1])) return Resultado::Imposible;
            // Solo si el ramal sigue sujeto y no queda otra opción se ajusta
            // el extremo que estaba en la calle. Se conserva toda la carga.
            const int Fuera=Mover[0]?1:0;
            Opciones(Salidas[Fuera],Inicio[Fuera],Radios[Fuera]);
            if (!Buscar()) return Resultado::Imposible;
        }
        Pie=Salida[0];
        Mula=Salida[1];
        return Resultado::Reubicada;
    }
}
