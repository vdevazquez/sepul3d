#pragma once
#include "Recinto.h"
#include "Testera.h"
#include <cstdint>

// Al abrir un plano anterior se conservan ambos apoyos si las obras nuevas
// no rozan los cuerpos o el ramal. Una búsqueda fallida no altera la partida.
// Las cotas salen de la malla de juego. Distancias en centímetros.
namespace SepMuretes
{
    using SepRescate::P;
    using SepRescate::Tramo;
    using SepRescate::Cruza;
    using SepRescate::Dist2;
    using SepRescate::Resultado;
    constexpr int Revision=10;
    constexpr double Radio[]={27.5,57.};
    enum class Borde {Margen,Curva,Peana};
    struct Caja
    {
        P Minimo,Maximo;
        bool Cerca(P Q,double R) const
        {
            return Q.X>=Minimo.X-R && Q.X<=Maximo.X+R && Q.Y>=Minimo.Y-R && Q.Y<=Maximo.Y+R;
        }
    };
    struct Muro { Caja Limites; const P* Vertices; int N; };
    struct Destino { P Q; int Lado; bool Escalera; double Angulo; };
    struct Lote
    {
        Borde Tipo;
        Caja Limites;
        const Muro* Muros;
        int Nuevos,Total;
        const Destino* Lista[2];
        int Opciones[2];
    };
#include "Muretes.inl"

    enum class Grupo {Actuales,Previos,Todos};
    inline bool Toca(const Lote& L,P A,P B,double R,Grupo G)
    {
        if (L.Tipo==Borde::Peana && G!=Grupo::Actuales && Dist2(Carro,Tramo{A,B})<(R+94.)*(R+94.)) return true;
        const double X0=std::min(A.X,B.X)-R,X1=std::max(A.X,B.X)+R;
        const double Y0=std::min(A.Y,B.Y)-R,Y1=std::max(A.Y,B.Y)+R;
        const int Fin=G==Grupo::Actuales?L.Nuevos:L.Total;
        for (int I=G==Grupo::Previos?L.Nuevos:0;I<Fin;++I)
        {
            const Muro& H=L.Muros[I];
            const Caja& C=H.Limites;
            if (C.Minimo.X>X1 || C.Maximo.X<X0 || C.Minimo.Y>Y1 || C.Maximo.Y<Y0) continue;
            bool Dentro=false;
            for (int J=0,K=H.N-1;J<H.N;K=J++)
            {
                const P U=H.Vertices[K],V=H.Vertices[J];
                if ((U.X>A.X)!=(V.X>A.X) && A.Y<(V.Y-U.Y)*(A.X-U.X)/(V.X-U.X)+U.Y) Dentro=!Dentro;
                if (std::min(U.X,V.X)>X1 || std::max(U.X,V.X)<X0 ||
                    std::min(U.Y,V.Y)>Y1 || std::max(U.Y,V.Y)<Y0) continue;
                if (Cruza({A,B},{U,V},R)) return true;
            }
            if (Dentro) return true;
        }
        return false;
    }
    inline bool Ocupa(const Lote& L,const SepGeo::Cuello& V,Grupo G)
    {
        const auto Apoya=[&](const SepGeo::EjeAnimal& E){return Toca(L,E.Proximal,E.Distal,E.Grosor-.05,G);};
        return Apoya(V) || Apoya(V.Grupa) || Apoya(V.Flanco);
    }
    struct Conflicto
    {
        bool Pie=false,Mula=false,Cuello=false,Cordel=false;
        bool Afecta() const { return Pie || Mula || Cuello || Cordel; }
    };
    template<typename F>
    Conflicto Roce(const Lote& L,P A,P B,double Giro,bool Ramal,F Cota)
    {
        if (!L.Limites.Cerca(A,380.) && !L.Limites.Cerca(B,380.)) return {};
        return {Toca(L,A,A,Radio[0]-.05,Grupo::Actuales),Toca(L,B,B,Radio[1]-.05,Grupo::Actuales),
                L.Limites.Cerca(B,210.) && Ocupa(L,SepGeo::Testera({B,Giro},Cota),Grupo::Actuales),
                Ramal && Toca(L,A,B,6.,Grupo::Actuales)};
    }
    template<typename F>
    bool Estorba(P A,P B,double Giro,bool Ramal,F Cota)
    {
        for (const auto& L:Lotes) if (Roce(L,A,B,Giro,Ramal,Cota).Afecta()) return true;
        return false;
    }
    inline int Preferencia(const Lote& L,P Q,int Tipo)
    {
        if (L.Tipo==Borde::Peana) return 0;
        const bool Patio=L.Tipo==Borde::Curva;
        const double Umbral=(Patio?Radio[Tipo]-14.:0.)+.000001;
        double Mejor=1.e30;
        int Lado=0;
        for (int I=0;I<L.Nuevos;++I)
        {
            const P* V=L.Muros[I].Vertices;
            const P A=V[Patio?3:1],B=V[Patio?0:2];
            const double D=Dist2(Q,Tramo{A,B});
            if (D>=Mejor) continue;
            Mejor=D;
            const double S=((Q.Y-A.Y)*(B.X-A.X)-(Q.X-A.X)*(B.Y-A.Y))/std::sqrt(Dist2(A,B));
            Lado=S>Umbral?-1:1;
        }
        return Lado;
    }
    struct Opcion
    {
        P Q;
        std::int64_t Coste;
        double Giro;
        int Estado=0;
    };
    using Opciones=std::vector<Opcion>;
    inline void Ampliar(const Lote& L,Opciones& Lista,P Origen,int Tipo,bool Ramal)
    {
        const auto Inicio=Lista.size();
        const int Lado=Preferencia(L,Origen,Tipo);
        for (int I=0;I<L.Opciones[Tipo];++I)
        {
            const Destino& D=L.Lista[Tipo][I];
            if (Ramal && D.Escalera) continue;
            const double D2=Dist2(Origen,D.Q),DZ=Origen.Z-D.Q.Z;
            if (D2>490.*490. || std::abs(DZ)>116.) continue;
            const auto Coste=std::llround(100.*(D2+.72*DZ*DZ+(Lado!=D.Lado?24500.:0.)));
            Lista.push_back({D.Q,Coste,D.Angulo});
        }
        std::stable_sort(Lista.begin()+Inicio,Lista.end(),[](const Opcion& A,const Opcion& B){return A.Coste<B.Coste;});
    }
    template<typename F>
    bool Resolver(const Lote& L,Conflicto C,P& A,P& B,double& Giro,bool Ramal,F Cota)
    {
        Opciones Pie,Mula;
        A.Z=Cota(A); B.Z=Cota(B);
        if (C.Pie) Ampliar(L,Pie,A,0,Ramal);
        else Pie.push_back({A,0,Giro,1});
        if (C.Mula) Ampliar(L,Mula,B,1,Ramal);
        else Mula.push_back({B,0,Giro,1});
        const auto Libre=[&](Opcion& D,P Desde)
        {
            if (!D.Estado) D.Estado=Toca(L,Desde,D.Q,4.5,Grupo::Previos)?-1:1;
            return D.Estado==1;
        };
        const auto Buscar=[&]()
        {
            P NuevoPie{},NuevaMula{};
            double Vista=0.;
            constexpr std::int64_t Tope=1000000000;
            auto Mejor=Tope;
            for (auto& X:Pie)
            {
                if (X.Coste>=Mejor) break;
                if (!Libre(X,A)) continue;
                for (auto& Y:Mula)
                {
                    const auto Coste=X.Coste+Y.Coste;
                    if (Coste>=Mejor) break;
                    const double D=std::sqrt(Dist2(X.Q,Y.Q));
                    if (D<(Ramal?184.:Radio[0]+Radio[1]+6.)-1.e-7 || !Libre(Y,B)) continue;
                    if (Ramal && (D>310.+1.e-7 || std::abs(X.Q.Z-Y.Q.Z)>.46*D ||
                                  Toca(L,X.Q,Y.Q,9.6,Grupo::Todos))) continue;
                    constexpr double Pi=3.14159265358979323846;
                    const double Hacia=std::atan2(X.Q.Y-Y.Q.Y,X.Q.X-Y.Q.X);
                    const double Signo=Y.Giro+(std::cos(Y.Giro-Giro)>=0.?0.:Pi);
                    const double Giros[]={Ramal?Hacia:Giro,Ramal?Giro:Signo,Ramal?Hacia+.28:Signo+Pi,Hacia-.28};
                    for (int I=0;I<(Ramal?4:3);++I)
                    {
                        const auto V=SepGeo::Testera({Y.Q,Giros[I]},Cota);
                        if (V.Despeje(X.Q)<.2 || (L.Limites.Cerca(Y.Q,500.) && Ocupa(L,V,Grupo::Todos))) continue;
                        NuevoPie=X.Q; NuevaMula=Y.Q; Vista=Giros[I]; Mejor=Coste;
                        break;
                    }
                }
            }
            if (Mejor==Tope) return false;
            A=NuevoPie; B=NuevaMula; Giro=Vista;
            return true;
        };
        const P PieInicial=A,MulaInicial=B;
        const double GiroInicial=Giro;
        if (Buscar())
        {
            if (!Ramal || std::max(Dist2(A,PieInicial),Dist2(B,MulaInicial))<=266.*266.) return true;
            A=PieInicial; B=MulaInicial; Giro=GiroInicial;
        }
        const bool Cerca=Dist2(A,B)<=400.*400.;
        if (!C.Pie && (Ramal || Cerca)) Ampliar(L,Pie,A,0,Ramal);
        if (!C.Mula && (Ramal || Cerca || C.Cuello)) Ampliar(L,Mula,B,1,Ramal);
        return Buscar();
    }
    template<typename F>
    Resultado Recuperar(P& Pie,P& Mula,double& Giro,bool Ramal,int Plano,bool Laboratorio,F Cota)
    {
        if (Plano<1 || Plano>Revision) return Resultado::Imposible;
        if (Plano>=Revision || !Laboratorio) return Resultado::SinCambio;
        bool Cambio=false;
        P A=Pie,B=Mula;
        double Vista=Giro;
        for (const auto& L:Lotes)
        {
            const auto C=Roce(L,A,B,Vista,Ramal,Cota);
            if (!C.Afecta()) continue;
            if (!Resolver(L,C,A,B,Vista,Ramal,Cota)) return Resultado::Imposible;
            Cambio=true;
        }
        if (!Cambio) return Resultado::SinCambio;
        if (Estorba(A,B,Vista,Ramal,Cota)) return Resultado::Imposible;
        Pie=A; Mula=B; Giro=Vista;
        return Resultado::Reubicada;
    }
}
