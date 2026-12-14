#pragma once
#include "Recinto.h"
#include "Testera.h"
#include <cstdint>

// Apoyo oriental del pórtico. La reserva solo se usa al conmutar capas o
// reanudar una partida. No dibuja ni prolonga la geometría de la iglesia.
namespace SepLevante
{
    using SepRescate::P;
    using SepRescate::Tramo;
    using SepRescate::Cruza;
    using SepRescate::Dist2;
    using SepRescate::Resultado;
    using SepGeo::Cuello;
    struct Anillo {int Inicio,Cantidad;P A,B;};
#include "Levante.inl"
    constexpr double RadioPie=27.5,RadioMula=57.,Margen=.05;
    inline bool Cerca(P Q,double Radio)
    {
        return Q.X>=Minimo.X-Radio && Q.X<=Maximo.X+Radio && Q.Y>=Minimo.Y-Radio && Q.Y<=Maximo.Y+Radio;
    }
    inline bool ContraFrente(P A,P B,double Radio)
    {
        if (SepRescate::Toca(A,Frente,0.) || SepRescate::Toca(B,Frente,0.)) return true;
        for (std::size_t I=0,J=std::size(Frente)-1;I<std::size(Frente);J=I++)
            if (Cruza({A,B},{Frente[J],Frente[I]},Radio)) return true;
        return false;
    }
    inline bool Preexistente(P A,P B,double R)
    {
        const double X0=std::min(A.X,B.X)-R,X1=std::max(A.X,B.X)+R;
        const double Y0=std::min(A.Y,B.Y)-R,Y1=std::max(A.Y,B.Y)+R;
        const auto Corte=[](Tramo T,P Q)
        {
            return (T.A.X>Q.X)!=(T.B.X>Q.X) && Q.Y<T.A.Y+(T.B.Y-T.A.Y)*(Q.X-T.A.X)/(T.B.X-T.A.X);
        };
        for (const auto& G:DestinosAnteriores)
        {
            if (G.A.X>X1 || G.B.X<X0 || G.A.Y>Y1 || G.B.Y<Y0) continue;
            bool DentroA=false,DentroB=false;
            for (int I=0;I<G.Cantidad;++I)
            {
                const auto T=Previos[G.Inicio+I];
                if (Cruza({A,B},T,R)) return true;
                DentroA=DentroA!=Corte(T,A);
                DentroB=DentroB!=Corte(T,B);
            }
            if (DentroA || DentroB) return true;
        }
        return false;
    }
    inline bool EnReserva(P Q,double Radio)
    {
        return Cerca(Q,Radio) && (SepRescate::Toca(Q,Reserva,0.) || SepRescate::Toca(Q,Frente,Radio));
    }
    inline bool Roce(const Cuello& V,bool Otras)
    {
        const auto Toca=[&](SepGeo::EjeAnimal E)
        {
            const double R=E.Grosor-Margen;
            return ContraFrente(E.Proximal,E.Distal,R) || (Otras && Preexistente(E.Proximal,E.Distal,R));
        };
        return Toca(V) || Toca(V.Grupa) || Toca(V.Flanco);
    }
    template<typename F>
    bool Estorba(P Pie,P Animal,double Giro,bool Ramal,F Cota)
    {
        if (!Cerca(Pie,400.) && !Cerca(Animal,400.)) return false;
        return EnReserva(Pie,RadioPie-Margen) || EnReserva(Animal,RadioMula-Margen) ||
            (Cerca(Animal,200.) && Roce(SepGeo::Testera({Animal,Giro},Cota),false)) ||
            (Ramal && ContraFrente(Pie,Animal,6.));
    }
    struct Candidato
    {
        P Q;
        std::int64_t Coste;
        int Estado=0; // Sin comprobar, libre o bloqueado.
    };
    using Lista=std::vector<Candidato>;
    template<std::size_t N>
    void Opciones(Lista& A,P Origen,const P (&Lugares)[N])
    {
        for (const auto& Q:Lugares)
        {
            // Se cuantiza en mm² antes de comparar para que los empates sigan
            // el mismo orden en la versión web y en el cliente de escritorio.
            const double X=Q.X*.01-Origen.X*.01,Y=Q.Y*.01-Origen.Y*.01;
            const auto Coste=std::int64_t(std::floor(.5+1.e6*(X*X+Y*Y)));
            A.push_back({Q,Coste});
        }
        std::stable_sort(A.begin(),A.end(),[](const Candidato& X,const Candidato& Y){return X.Coste<Y.Coste;});
    }

    // Comprobar las distancias antes de recibir el giro. Si el pie libre se
    // puede conservar, se agotan esas opciones antes de mover a los dos.
    template<typename F>
    Resultado Recuperar(P& Pie,P& Animal,double& Giro,bool Ramal,int Plano,bool Laboratorio,F Cota)
    {
        if (Plano<1 || Plano>9) return Resultado::Imposible;
        if (!Laboratorio || Plano>=8 || !Estorba(Pie,Animal,Giro,Ramal,Cota)) return Resultado::SinCambio;
        const bool MoverPie=EnReserva(Pie,RadioPie-Margen),MoverAnimal=EnReserva(Animal,RadioMula-Margen);
        Lista Gente,Recua;
        if (MoverPie) Opciones(Gente,Pie,Peatones);
        else Gente.push_back({Pie,0,1});
        if (MoverAnimal) Opciones(Recua,Animal,Bestias);
        else Recua.push_back({Animal,0,1});
        const auto Viable=[&](P Anterior,Candidato& C)
        {
            if (!C.Estado) C.Estado=Preexistente(Anterior,C.Q,4.5)?-1:1;
            return C.Estado>0;
        };
        const auto Orientar=[&](P A,P B,double& Salida)
        {
            if (!Ramal && !Cerca(B,500.) && Dist2(A,B)>90000.) {Salida=Giro;return true;}
            const double Eje=Ramal ? std::atan2(A.Y-B.Y,A.X-B.X):Giro;
            for (int I=0;I<=(Ramal?8:32);++I)
            {
                const double Angulo=Eje+(I%2?1.:-1.)*((I+1)/2)*.196349540849362077;
                const auto V=SepGeo::Testera({B,Angulo},Cota);
                if (V.Despeje(A)<-Margen || Roce(V,true)) continue;
                Salida=Angulo;
                return true;
            }
            return false;
        };
        const auto Buscar=[&]()
        {
            constexpr std::int64_t Limite=10000000000000LL;
            auto Mejor=Limite;
            P A{},B{};
            double Rumbo=Giro;
            // Descartar el ruido de último bit de la conversión entre
            // coordenadas ENU en metros y centímetros de las tablas UE.
            constexpr double Redondeo=.0000001;
            const double MinimoLibre=(Ramal?184.:RadioPie+RadioMula)-Redondeo;
            constexpr double MaximoRamal=310.+Redondeo;
            for (auto& E:Gente)
            {
                if (E.Coste>=Mejor) break;
                if (!Viable(Pie,E)) continue;
                for (auto& M:Recua)
                {
                    const auto Total=E.Coste+M.Coste;
                    if (Total>=Mejor) break;
                    const double Longitud=Dist2(E.Q,M.Q);
                    if (Longitud<MinimoLibre*MinimoLibre || (Ramal && Longitud>MaximoRamal*MaximoRamal) || !Viable(Animal,M)) continue;
                    if (Ramal && (ContraFrente(E.Q,M.Q,10.) || Preexistente(E.Q,M.Q,10.))) continue;
                    if (!Orientar(E.Q,M.Q,Rumbo)) continue;
                    Mejor=Total;
                    A=E.Q;B=M.Q;
                    break;
                }
            }
            if (Mejor==Limite) return false;
            A.Z=Cota(A);B.Z=Cota(B);
            if (!std::isfinite(A.Z) || !std::isfinite(B.Z)) return false;
            Pie=A;Animal=B;Giro=Rumbo;
            return true;
        };
        if (Buscar()) return Resultado::Reubicada;
        const bool Par=Ramal || Dist2(Pie,Animal)<=160000.;
        if (!MoverPie && Par) Opciones(Gente,Pie,Peatones);
        if (!MoverAnimal && (Par || Cerca(Animal,200.))) Opciones(Recua,Animal,Bestias);
        if (Buscar()) return Resultado::Reubicada;
        return Resultado::Imposible;
    }
}
