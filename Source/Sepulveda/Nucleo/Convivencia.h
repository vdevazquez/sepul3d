#pragma once
#include "Guia.h"
#include "Mision.h"

// El paso de los vecinos se calcula en cm, con rumbo desde el norte hacia el este.
// Los dos clientes consultan el mismo itinerario en planta. Las pruebas aportan muros
// y cuerpos mediante funciones. El juego aporta además el barrido de cápsula.
namespace SepCalle
{
    using Pie=SepGeo::Posicion;
    constexpr double Pi=3.14159265358979323846;
    constexpr double Radio=25.7;
    constexpr double FinPaseo=12200.+Pi*83.;
    constexpr double Vuelta=2.*FinPaseo;
    inline double Dist(Pie A,Pie B) {return std::hypot(B.X-A.X,B.Y-A.Y);}
    inline double Eje(Pie A,Pie B) {return std::atan2(B.Y-A.Y,B.X-A.X);}
    inline double Limite(double V,double A,double B) {return std::fmax(A,std::fmin(V,B));}
    inline Pie Avance(Pie A,double Direccion,double D)
    {
        return {A.X+D*std::cos(Direccion),A.Y+D*std::sin(Direccion),A.Z};
    }
    inline double AlSegmento(Pie Q,Pie A,Pie B)
    {
        const double X=B.X-A.X,Y=B.Y-A.Y;
        const double T=Limite(((Q.X-A.X)*X+(Q.Y-A.Y)*Y)/std::fmax(.0001,X*X+Y*Y),0.,1.);
        return std::hypot(Q.X-A.X-T*X,Q.Y-A.Y-T*Y);
    }
    struct Pareja
    {
        Pie Elvira{},Mula{},Velocidad{};
        double RadioElvira=27.5,RadioMula=57.;
        bool Ramal=false;
        bool Libre(Pie Q,double R=Radio) const
        {
            return Dist(Q,Elvira)>=R+RadioElvira && Dist(Q,Mula)>=R+RadioMula &&
                   (!Ramal || AlSegmento(Q,Elvira,Mula)>=R+1.5);
        }
    };
    struct Caminante
    {
        Pie Pos{};
        double Giro=0.,Rapidez=0.;
        bool Presente=false;
    };
    struct Destino
    {
        Pie Centro{},Meta{};
        double Giro=0.;
        bool Fin=false,Espera=false;
    };
    inline Pie PieTerraza(Pie P)
    {
        // El límite del pie mantiene al viandante en la rasante baja de 0817.
        if (P.Y<4700. || P.Y>5400. || P.X< -675. || P.X>440.) return P;
        const double U=Limite((P.X+675.)/430.,0.,1.);
        const double Este=std::fmin(P.Y,5022.-.068*P.X);
        P.Y+=(Este-P.Y)*U*U*(3.-2.*U);
        return P;
    }
    template<typename F>
    inline Destino Peaton(double Fase,F Camino)
    {
        const double L=std::fmod(Fase+Vuelta,Vuelta);
        const double Etapa=std::fmod(L,FinPaseo);
        const double Signo=L>=FinPaseo ? 1. : -1.;
        const double Estacion=(Signo>0.?2200.:14400.)+Signo*std::fmin(Etapa,12200.);
        const auto C=Camino(Estacion);
        const double Rumbo=Eje(Camino(Estacion-90.*Signo),Camino(Estacion+90.*Signo));
        const double Beta=std::fmax(0.,Etapa-12200.)/83.;
        return {C,PieTerraza(Avance(C,Rumbo-Pi*.5+Beta,83.)),Rumbo+Beta,false};
    }
    struct Ronda
    {
        // El itinerario empieza en el puesto y, a partir de la estación 161,
        // emplea los dos umbrales de la capa de ensayo. No altera los ejes OSM.
        SepGeo::Guia Ruta;
        bool Preparar(Pie Puesto,const SepGeo::Guia& Principal)
        {
            const double Salida=16100.,Final=Principal.Total()-212.12;
            if (Principal.Cantidad<2 || Final<Salida) return false;
            Ruta={};
            if (!Ruta.Incluir(Puesto) || !Ruta.Incluir(Principal.Punto(Salida))) return false;
            for (int I=1;I<Principal.Cantidad;++I)
            {
                const double M=Principal.Abscisas[I];
                if (M>Salida && M<Final && !Ruta.Incluir(Principal.Puntos[I])) return false;
            }
            return Ruta.Incluir(Principal.Punto(Final));
        }
        static bool Turno(double Minuto) {return Minuto>=24. && Minuto<36.;}
        static bool Visita(double Minuto) {return Minuto>=29. && Minuto<=31.;}
        bool Recuperable(Pie P,double Giro)
        {
            if (Ruta.Cantidad<2 || !std::isfinite(P.X) || !std::isfinite(P.Y) ||
                !std::isfinite(P.Z) || !std::isfinite(Giro) || std::abs(Giro)>360.) return false;
            Ruta.Situar(P);
            return Ruta.Desvio<=450.;
        }
        Destino Objetivo(Pie P,double Minuto, Pie Puesto)
        {
            Ruta.Situar(P);
            const double U=Limite(std::fmin(Minuto-24.,36.-Minuto)/5.,0.,1.);
            const double Enlace=Ruta.Abscisas[1];
            const double M=U<.1 ? U*10.*Enlace : Enlace+(U-.1)/.9*(Ruta.Total()-Enlace);
            // Si pierde el turno frente al arco, desanda la ruta desde el punto real.
            // La consigna nunca salta del lado de la plaza al del Museo.
            const double Proxima=Limite(M,Ruta.Estacion-104.,Ruta.Estacion+104.);
            if (U==0. && (Proxima<=.01 || Dist(P,Puesto)<190.)) return {Ruta.Puntos[0],Puesto,Eje(P,Puesto),true};
            const double S=Minuto>=30. || U==0. ? -1. : 1.;
            const Pie Meta=Ruta.Punto(Proxima);
            return {Meta,Meta,Eje(Ruta.Punto(Proxima-35.*S),Ruta.Punto(Proxima+35.*S)),false};
        }
        template<typename F>
        Destino Esperar(Destino Meta,Pie Actual,const Pareja& C,F Hueco)
        {
            // Si no cabe un diámetro junto a un animal en el paso,
            // esperar a 1,17 m de su centro en el mismo lado del eje.
            if (C.Ramal || Dist(C.Mula,Actual)>540.) return Meta;
            Ruta.Situar(C.Mula);
            if (Ruta.Desvio>145. || Ruta.Estacion<=Ruta.Abscisas[1] || Ruta.Estacion>Ruta.Total()-117.) return Meta;
            const double M=Ruta.Estacion;
            const double Angulo=Eje(Ruta.Punto(M-35.),Ruta.Punto(M+35.));
            for (double Lado:{-1.,1.})
                if (Hueco(Avance(C.Mula,Angulo+Lado*Pi*.5,Radio+C.RadioMula),Radio)) return Meta;
            Ruta.Situar(Actual);
            const double Lado=Ruta.Estacion<M ? -1. : 1.;
            Ruta.Situar(Meta.Meta);
            if (Lado*(Ruta.Estacion-M)>=117.) return Meta;
            const auto Libre=Ruta.Punto(M+117.*Lado);
            return {Libre,Libre,Eje(Libre,C.Mula),false,true};
        }
        static bool Contacto(Sep::Estado& E,double Minuto,Pie Lope,Pie Domingo,bool Vista)
        {
            return Visita(Minuto) && Dist(Lope,Domingo)<290. && Vista &&
                   Sep::Conversar(E,Sep::Sitio::Lope,Sep::Sitio::Domingo,true);
        }
    };
    // Se tantean ambos lados sobre la normal local y se avanza a velocidad limitada.
    // La función Disponible incluye huellas, cápsulas de los demás y el resto de móviles.
    template<typename F,typename G>
    inline Caminante Caminar(Caminante Antes,Destino Meta,const Pareja& Actores,double Dt,
                             double Velocidad,F Disponible,G Barrido)
    {
        if (Antes.Presente && !(Dt>0.)) return Antes;
        const auto Ocupado=[&](Pie Q,double R)
        {
            return !Actores.Libre(Q,R) || !Disponible(Q,R);
        };
        const Pie Origen=Antes.Presente?Antes.Pos:Meta.Meta;
        Pie Objetivo=Meta.Meta;
        const auto& A=Actores.Elvira;
        const auto& B=Actores.Mula;
        // El porte necesita más anticipación para dejar libres la cabeza y
        // la cola de la pareja. Se considera todo el tramo previsto.
        const double Adelanto=Actores.Ramal ? 1.35 : .24;
        const Pie Futuro{A.X+Adelanto*Actores.Velocidad.X,A.Y+Adelanto*Actores.Velocidad.Y,A.Z};
        const bool Evitar=Dist(Origen,A)<120. || Dist(Origen,B)<155. ||
            AlSegmento(Objetivo,A,Futuro)<124. || Dist(Objetivo,B)<155. ||
            (Actores.Ramal && AlSegmento(Objetivo,A,B)<120.);
        // Cuando se aproxima un porte por detrás, mirar qué lado seguirá libre
        // en la rasante baja. Así hay tiempo de ceder el paso antes de la terraza.
        double Ceder=0.;
        if (Actores.Ramal && Dist(A,Origen)<470. &&
            Actores.Velocidad.X*std::cos(Meta.Giro)+Actores.Velocidad.Y*std::sin(Meta.Giro)>50.)
        {
            for (double Adelante:{0.,200.,400.,600.})
            {
                const Pie Centro=Avance(Meta.Centro,Meta.Giro,Adelante);
                const Pie L=Avance(Centro,Meta.Giro+Pi*.5,117.);
                const Pie R=Avance(Centro,Meta.Giro-Pi*.5,117.);
                if (Dist(PieTerraza(L),L)>10.) Ceder=-1.;
                if (Dist(PieTerraza(R),R)>10.) Ceder=1.;
            }
        }
        if ((!Meta.Fin && !Meta.Espera && (Evitar || Ceder!=0.)) || Ocupado(Objetivo,Radio+1.5))
        {
            constexpr double Intentos[]={0.,-29.,29.,-58.,58.,-72.,72.,-87.,87.,-104.,104.,-116.,116.,-145.,145.,-173.,173.,-202.,202.,-231.,231.,-260.,260.};
            double Mejor=-1.e9;
            for (double Lateral:Intentos)
            {
                const Pie Q=PieTerraza(Avance(Meta.Meta,Meta.Giro+Pi*.5,Lateral));
                if (Dist(Meta.Centro,Q)>180. || Ocupado(Q,Radio+1.5)) continue;
                const double Nota=-.5*std::abs(Lateral)-.7*Dist(Q,Origen)-4.5*std::fmax(0.,126.-AlSegmento(Q,A,Futuro))
                     -4.2*std::fmax(0.,139.-Dist(Q,B))-(Actores.Ramal?3.*std::fmax(0.,89.-AlSegmento(Q,A,B)):0.);
                const double Preferencia=Ceder==0. ? Nota :
                    Nota-1.6*Dist(Q,Avance(Meta.Centro,Meta.Giro+Pi*.5,Ceder*127.));
                if (Preferencia<=Mejor || !Barrido(Meta.Centro,Q,15.)) continue;
                Objetivo=Q;
                Mejor=Preferencia;
            }
            if (Mejor< -1.e8)
            {
                if (!Antes.Presente) return {};
                Objetivo=Origen;
            }
        }
        // Si un animal parado ocupa el eje, elige primero un costado por el que
        // quepa la cápsula. El arco corto de apoyo evita un corte de la cuerda
        // de la circunferencia. Frente a los dos costados cerrados se espera.
        const double RadioPaso=Actores.RadioMula+Radio;
        if (Antes.Presente && !Actores.Ramal && Dist(Origen,B)<RadioPaso+61. &&
            AlSegmento(B,Origen,Meta.Meta)<RadioPaso && Dist(Origen,Meta.Meta)>.1)
        {
            const double Sentido=Meta.Fin ? Eje(Origen,Meta.Meta) : Meta.Giro;
            const double R=RadioPaso+1.75;
            const double Actual=Eje(B,Origen);
            double Mejor=-1.e8;
            Objetivo=Origen;
            for (const int Lado:{-1,1})
            {
                bool Cabe=true;
                for (double Angulo:{1.57,1.08,2.06,.68,2.46})
                    if (Ocupado(Avance(B,Sentido+Lado*Angulo,R),Radio+.2)) {Cabe=false;break;}
                if (!Cabe) continue;
                const Pie Centro=Avance(B,Sentido+Lado*Pi*.5,R);
                // No rodear a la mula subiendo a la terraza de Barbacana.
                if (Dist(PieTerraza(Centro),Centro)>.5 && Centro.X>=-245.) continue;
                const double Nota=-Dist(Centro,Origen)-.15*Dist(Centro,Meta.Meta);
                if (Nota<=Mejor) continue;
                const Pie C=Avance(B,Actual-Lado*.22,R);
                if (Ocupado(C,Radio)) continue;
                Mejor=Nota;
                Objetivo=C;
            }
        }
        if (!Antes.Presente) return {Objetivo,Meta.Giro,0.,true};
        const double D=Dist(Origen,Objetivo),Paso=std::fmin(Velocidad*Dt,D);
        Pie Q=Origen;
        double Giro=Meta.Giro;
        if (Paso>.00001)
        {
            const double Base=Eje(Origen,Objetivo);
            constexpr double Giros[]={0.,-.23,.23,-.46,.46,-.69,.69,-.93,.93,-1.15,1.15,-1.4,1.4};
            for (const double Angulo:Giros)
            {
                const Pie C=Avance(Origen,Base+Angulo,Paso);
                if (Dist(C,Objetivo)>=D || Ocupado(C,Radio+.2) || !Barrido(Origen,C,Radio)) continue;
                Q=C;
                Giro=Base+Angulo;
                break;
            }
        }
        const double Delta=std::atan2(std::sin(Giro-Antes.Giro),std::cos(Giro-Antes.Giro));
        const double Rumbo=Antes.Giro+Limite(Delta,-4.9*Dt,4.9*Dt);
        return {Q,std::atan2(std::sin(Rumbo),std::cos(Rumbo)),Dist(Origen,Q)/Dt,true};
    }
}
