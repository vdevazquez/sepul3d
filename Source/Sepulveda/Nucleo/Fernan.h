#pragma once
#include "Recinto.h"
#include "Testera.h"

// El pretil separa dos calles a cotas diferentes. Una partida previa a la
// revisión 9 puede estar en un muro, en el patio o a caballo entre rasantes.
// El cálculo no modifica ni el estado narrativo ni las colisiones catastrales.
namespace SepFernan
{
    using SepRescate::P;
    using SepRescate::Tramo;
    using SepRescate::Cruza;
    using SepRescate::Dist2;
    using SepRescate::Resultado;
    struct Destino { P Q; int Lado; double Angulo; };
    struct Equipo { Tramo Arista; double Base; };
#include "Fernan.inl"
    constexpr double RadioPie=27.5,RadioMula=57.,Margen=.05;
    constexpr int Revision=9;
    inline bool Cerca(P Q)
    {
        return Q.X>6200. && Q.X<8100. && Q.Y> -3500. && Q.Y< -1700.;
    }
    inline double CotaAnterior(P Q)
    {
        const auto U=std::clamp((8600.-Q.X)*.02,0.,60.),V=std::clamp((Q.Y+3800.)*.02,0.,48.);
        const int I=std::min(int(U),59),J=std::min(int(V),47);
        const auto A=U-I,B=V-J;
        const auto* T=Antes[I];const auto* F=Antes[I+1];
        if (A+B<=1.) return (1.-A-B)*T[J]+A*F[J]+B*T[J+1];
        return (A+B-1.)*F[J+1]+(1.-B)*F[J]+(1.-A)*T[J+1];
    }
    inline bool ApoyoAnterior(P Guardado,P Actual,int Plano,bool Laboratorio)
    {
        // La cota anterior se admite solo dentro de la revisión local, con
        // apoyo actual medido y coincidencia de la Z del guardado con LDR1.
        return Laboratorio && Plano>=1 && Plano<Revision && Cerca(Guardado) &&
               Dist2(Guardado,Actual)<.01 && std::abs(Guardado.Z-CotaAnterior(Guardado))<5. &&
               std::abs(Guardado.Z-Actual.Z)<550.;
    }
    inline bool Dentro(P Q,double R)
    {
        if (!Cerca(Q)) return false;
        for (const auto& G:Muros)
            if (SepRescate::Toca(Q,G,std::max(R,1.e-6))) return true;
        return false;
    }
    inline bool Separa(P A,P B,double R)
    {
        if (std::max(A.Y,B.Y)+R< -3065. || std::min(A.Y,B.Y)-R> -1986. ||
            std::max(A.X,B.X)+R<6599. || std::min(A.X,B.X)-R>7906.) return false;
        if (Dentro(A,R) || Dentro(B,R)) return true;
        for (const auto& G:Muros)
            for (int I=0,J=3;I<4;J=I++)
                if (Cruza({A,B},{G[I],G[J]},R)) return true;
        return false;
    }
    template<typename F>
    bool Ocupa(P Animal,double Giro,F Cota)
    {
        if (!Cerca(Animal)) return false;
        if (Dentro(Animal,RadioMula-Margen)) return true;
        const auto V=SepGeo::Testera({Animal,Giro},Cota);
        const auto Toca=[](SepGeo::EjeAnimal E){ return Separa(E.Proximal,E.Distal,E.Grosor-Margen); };
        return Toca(V) || Toca(V.Grupa) || Toca(V.Flanco);
    }
    template<typename F>
    bool Estorba(P Pie,P Animal,double Giro,bool Ramal,F Cota)
    {
        return Dentro(Pie,RadioPie-Margen) || Ocupa(Animal,Giro,Cota) || (Ramal && Separa(Pie,Animal,6.));
    }

    // Comprobar el arco del cuello, la grupa y los sacos contra las mismas
    // aristas en planta que en la calle. Los apoyos en alto tienen cota propia.
    inline bool Proximo(Tramo E,Tramo G,double R)
    {
        return std::max(E.A.X,E.B.X)+R>=std::min(G.A.X,G.B.X) && std::min(E.A.X,E.B.X)-R<=std::max(G.A.X,G.B.X) &&
               std::max(E.A.Y,E.B.Y)+R>=std::min(G.A.Y,G.B.Y) && std::min(E.A.Y,E.B.Y)-R<=std::max(G.A.Y,G.B.Y);
    }
    template<typename F>
    bool Choque(const SepGeo::Cuello& V,F Cota)
    {
        const auto Contra=[&](SepGeo::EjeAnimal E)
        {
            const double R=E.Grosor-Margen;
            const Tramo G{E.Proximal,E.Distal};
            for (const auto& L:Parcelas)
                if (Proximo(G,L,R) && Cruza(G,L,R)) return true;
            for (const auto& L:Adiciones)
                if (Proximo(G,L.Arista,R) && Cruza(G,L.Arista,R) && std::max(Cota(G.A),Cota(G.B))+184.>=L.Base)
                    return true;
            return false;
        };
        return Contra(V) || Contra(V.Grupa) || Contra(V.Flanco);
    }
    template<typename F>
    bool Libre(P A,P B,double R,bool Ensayo,F Cota)
    {
        // El perfil de recuperación usa sondas equidistantes, ordenadas
        // desde el origen. Antes se descartan tramos fuera de alcance.
        const Tramo G{A,B};
        const int N=int(std::ceil(std::sqrt(Dist2(A,B))/R));
        const auto Toca=[&](Tramo L,double Base)
        {
            if (!Proximo(G,L,R) || !Cruza(G,L,R)) return false;
            for (int I=1;I<=N;++I)
            {
                const double T=double(I)/N;
                const P Q{A.X+(B.X-A.X)*T,A.Y+(B.Y-A.Y)*T,0.};
                if (Dist2(Q,L)<R*R && (Base< -80000. || Cota(Q)+184.>=Base)) return true;
            }
            return false;
        };
        for (const auto& L:Parcelas) if (Toca(L,-90000.)) return false;
        if (Ensayo) for (const auto& L:Adiciones) if (Toca(L.Arista,L.Base)) return false;
        return true;
    }
    inline int Lado(P Q)
    {
        double Minimo=1.e30,Lateral=0.;
        for (int I=0;I<8;++I)
        {
            const auto* G=Muros[I];
            const P A{.5*(G[0].X+G[1].X),.5*(G[0].Y+G[1].Y),0.};
            const P B{.5*(G[2].X+G[3].X),.5*(G[2].Y+G[3].Y),0.};
            const auto D=Dist2(Q,Tramo{A,B});
            if (D>=Minimo) continue;
            Minimo=D;
            Lateral=((Q.X-A.X)*(B.Y-A.Y)-(Q.Y-A.Y)*(B.X-A.X))/std::sqrt(Dist2(A,B));
        }
        return Lateral>12.?1:-1;
    }
    struct Candidato
    {
        P Q;
        double Coste,Angulo;
        int Estado=0;
    };
    using Lista=std::vector<Candidato>;
    template<std::size_t N>
    void Opciones(Lista& L,P Origen,bool Mula,const Destino (&Banco)[N])
    {
        const auto Inicio=L.size();
        const double Z=CotaAnterior(Origen);
        const int Sentido=Lado(Origen);
        for (const auto& D:Banco)
        {
            const double L2=Dist2(Origen,D.Q);
            if (L2>490.*490.) continue;
            const double Coste=L2+.72*SepRescate::Cuadrado(Z-D.Q.Z)+(D.Lado==Sentido?0.:(Mula?3700.:16000.));
            L.push_back({D.Q,Coste,D.Angulo});
        }
        std::stable_sort(L.begin()+Inicio,L.end(),[](const Candidato& A,const Candidato& B){ return A.Coste<B.Coste; });
    }
    template<typename F>
    Resultado Recuperar(P& Pie,P& Animal,double& Giro,bool Ramal,int Plano,bool Laboratorio,F Cota)
    {
        if (Plano<1 || Plano>Revision) return Resultado::Imposible;
        if (!Laboratorio || Plano>=Revision) return Resultado::SinCambio;
        const bool TocaPie=Dentro(Pie,RadioPie-Margen),TocaAnimal=Ocupa(Animal,Giro,Cota);
        if (!TocaPie && !TocaAnimal && !(Ramal && Separa(Pie,Animal,6.))) return Resultado::SinCambio;
        Lista A,B;
        if (TocaPie) Opciones(A,Pie,false,Peatones);
        else A.push_back({{Pie.X,Pie.Y,Cota(Pie)},0.,Giro,1});
        if (TocaAnimal) Opciones(B,Animal,true,Bestias);
        else B.push_back({{Animal.X,Animal.Y,Cota(Animal)},0.,Giro,1});
        const auto Permitido=[&](Candidato& D,P Desde)
        {
            if (!D.Estado) D.Estado=Libre(Desde,D.Q,4.5,false,Cota)?1:-1;
            return D.Estado==1;
        };
        // Permitir primero que una sola raíz se desplace. El segundo intento
        // solo mueve a la pareja si libre no cabe bajo la restricción de cuerda.
        const auto Buscar=[&]()
        {
            P Nueva{},NuevoAnimal{};
            double NuevoGiro=0.,Mejor=1.e30;
            for (auto& X:A)
            {
                if (X.Coste>=Mejor) break;
                if (!Permitido(X,Pie)) continue;
                for (auto& Y:B)
                {
                    const double Coste=X.Coste+Y.Coste;
                    if (Coste>=Mejor) break;
                    const double D=std::sqrt(Dist2(X.Q,Y.Q));
                    if (D<(Ramal?184.:90.5)) continue;
                    if (Ramal && (D>310. || std::abs(X.Q.Z-Y.Q.Z)>.46*D || Separa(X.Q,Y.Q,6.) ||
                                  !Libre(X.Q,Y.Q,9.3,true,Cota))) continue;
                    if (!Permitido(Y,Animal)) continue;
                    constexpr double Semivuelta=3.14159265358979323846;
                    const double Menor=Y.Angulo+(std::cos(Y.Angulo-Giro)>=0.?0.:Semivuelta);
                    const double Giros[]={Ramal?std::atan2(X.Q.Y-Y.Q.Y,X.Q.X-Y.Q.X):Giro,Ramal?Giro:Menor,Menor+Semivuelta};
                    for (int I=0;I<(Ramal?2:3);++I)
                    {
                        const auto V=SepGeo::Testera({Y.Q,Giros[I]},Cota);
                        if (V.Despeje(X.Q)<.2 || (Cerca(Y.Q) && Choque(V,Cota))) continue;
                        Nueva=X.Q;NuevoAnimal=Y.Q;NuevoGiro=Giros[I];Mejor=Coste;
                        break;
                    }
                }
            }
            if (Mejor==1.e30) return false;
            Pie=Nueva;Animal=NuevoAnimal;Giro=NuevoGiro;
            return true;
        };
        if (Buscar()) return Resultado::Reubicada;
        if (!TocaPie && Cerca(Pie)) Opciones(A,Pie,false,Peatones);
        if (!TocaAnimal && Cerca(Animal)) Opciones(B,Animal,true,Bestias);
        return Buscar()?Resultado::Reubicada:Resultado::Imposible;
    }
}
