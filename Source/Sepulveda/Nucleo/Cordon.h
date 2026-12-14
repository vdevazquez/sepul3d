#pragma once
#include "Animacion.h"
#include "Flanco.h"
#include <algorithm>
#include <array>
#include <cmath>

// Simulación visual del ramal en el espacio NEU de Unreal (cm). Se evalúa
// tras las dos poses. Nunca mueve actores ni participa en su navegación.
namespace SepCordon
{
    constexpr int N=10;
    struct Punto
    {
        double X=0.,Y=0.,Z=0.;
        Punto operator+(Punto B) const {return {X+B.X,Y+B.Y,Z+B.Z};}
        Punto operator-(Punto B) const {return {X-B.X,Y-B.Y,Z-B.Z};}
        Punto operator*(double K) const {return {X*K,Y*K,Z*K};}
        double Largo() const {return std::sqrt(X*X+Y*Y+Z*Z);}
        SepGeo::Posicion NEU() const {return {X,Y,Z};}
    };
    inline Punto De(SepGeo::Posicion P) {return {P.X,P.Y,P.Z};}
    inline Punto Entre(Punto A,Punto B,double F) {return A+(B-A)*F;}
    inline double Suave(double T)
    {
        const double F=std::clamp(T,0.,1.);
        return F*F*(3.-2.*F);
    }
    struct Tope
    {
        int Figura,Parte,Saco;
        Punto Centro;
        double Radio,Inf,Sup;
    };
#include "Cordon.inl"

    struct Muro
    {
        Punto Centro{},Normal{};
        bool Activo=false;
        void Separar(Punto& Q) const
        {
            if(!Activo) return;
            const Punto D=Q-Centro;
            const double K=D.X*Normal.X+D.Y*Normal.Y;
            if(K>=5.2) return;
            Q=Q+Normal*(std::min(8.2,5.2-K)*Suave((1.18-(D.X*D.X+D.Y*D.Y)*.0001)*1.65));
        }
    };
    inline Muro Lado(Punto A,Punto B,const SepGeo::Linderos& Planta,bool Lab,double Radio,double H)
    {
        const auto D=Planta.Tramo({A.NEU(),A.NEU(),true,Radio},0.,Lab,[&](auto){return A.Z+H-184.;});
        if(!D.Hay) return {};
        const auto C=De(D.Pared);
        const auto U=A-C,V=B-C;
        const auto P=U.X*V.X+U.Y*V.Y<0. ?
            De(SepGeo::EjeAnimal{A.NEU(),B.NEU(),true}.Cercano(C.NEU())) : A;
        const double L=std::hypot(P.X-C.X,P.Y-C.Y);
        return L>.001 ? Muro{C,{(P.X-C.X)/L,(P.Y-C.Y)/L,0.},true} : Muro{};
    }
    struct Postura
    {
        const SepGeo::Ciclo* Ciclo=nullptr;
        Punto Pie{};
        float Fase=0.,Peso=0.;
        double Coseno=1.,Seno=0.;
        Punto Mundo(Punto P) const
        {
            return Pie+Punto{P.X*Coseno-P.Y*Seno,P.Y*Coseno+P.X*Seno,P.Z};
        }
        Punto Posar(int Parte,Punto Base) const
        {
            return Mundo(De(Ciclo->Pose(Parte,Fase,Peso).Aplicar(Base.X,Base.Y,Base.Z,true)));
        }
        Punto Ancla() const {return Mundo(De(Ciclo->Ancla(Fase,Peso)));}
    };
    struct Escena
    {
        std::array<Tope,15> Apoyos{};
        Muro Bordes[2]{};
        Punto Mano{},Anilla{},PalmaActual{};
        int Activos=0;
        double Detras=0.,Suelo=0.;
        void Preparar(const Postura& Pie,const Postura& Animal,bool S1,bool S2,
                      const SepGeo::Linderos& Planta,bool Lab)
        {
            Mano=Pie.Ancla();
            PalmaActual=Pie.Posar(3,Palma);
            Anilla=Animal.Ancla();
            const auto D=Pie.Pie-Animal.Pie;
            Detras=D.X*Pie.Coseno+D.Y*Pie.Seno;
            Suelo=Animal.Pie.Z;
            Bordes[0]=Lado(Pie.Pie,Animal.Pie,Planta,Lab,91.,84.);
            Bordes[1]=Lado(Animal.Pie,Pie.Pie,Planta,Lab,114.,104.);
            Activos=0;
            for (auto G:Topes)
            {
                if ((G.Saco==1 && !S1) || (G.Saco==2 && !S2)) continue;
                G.Centro=(G.Figura==0?Pie:Animal).Posar(G.Parte,G.Centro);
                Apoyos[Activos++]=G;
            }
        }
        static void Repeler(const Tope& G,Punto& A,Punto& B,bool FijaA,bool FijaB)
        {
            const auto D=B-A,V=G.Centro-A;
            const double L=D.X*D.X+D.Y*D.Y;
            const double F=std::clamp((D.X*V.X+D.Y*V.Y)/(L>0.?L:1.),FijaA?.33:0.,FijaB?.67:1.);
            const Punto P=D*F-V;
            const double H=P.X*P.X+P.Y*P.Y;
            if(H>=G.Radio*G.Radio || P.Z<G.Inf || P.Z>G.Sup) return;
            const double X=FijaA?0.:1.-F,Y=FijaB?0.:F,K=X*X+Y*Y;
            const double R=std::max(std::sqrt(H),.0001);
            const auto Empuje=Punto{P.X,P.Y,0.}*(std::min(8.8,(G.Radio-R)/(K>0.?K:1.))/R);
            A=A+Empuje*X;
            B=B+Empuje*Y;
        }
        template<class Conjunto>
        void Despejar(Conjunto& P,int Fin,bool Atada) const
        {
            for(int I=0;I<Fin;++I)
                for(int J=0;J<Activos;++J)
                    Repeler(Apoyos[J],P[I],P[I+1],Atada && !I,I+1==Fin);
            for(int I=Atada?1:0;I<Fin;++I)
                for(const auto& B:Bordes) B.Separar(P[I]);
        }
    };
    struct Cabo
    {
        using Curva=std::array<Punto,N+1>;
        Curva Puntos{},Nudos{},Previos{};
        std::array<double,N> Largos{};
        bool Activo=false,Suelto=false,Anclado=false;
        int Tramos=0;
        double Paso=0.,Tiempo=1.,Demora=0.,Velocidad=0.;
        static double Arco(int I) {return std::sin(3.14159265358979323846*I/N);}
        template<class Cota>
        void Formar(const Escena& E,Punto Mano,double Flecha,double Dt,Cota Altura)
        {
            const auto A=Mano,B=E.Anilla;
            const auto DA=A-Puntos[0],DB=B-Puntos[N];
            Puntos[0]=Nudos[0]=A;
            Puntos[N]=Nudos[N]=B;
            Curva Base{};
            for(int I=1;I<N;++I)
            {
                const double T=double(I)/N;
                const auto Q=Entre(A,B,T)-Punto{0.,0.,Arco(I)*Flecha};
                Base[I]=Nudos[I]+Entre(DA,DB,T);
                Nudos[I]=Anclado ? Entre(Base[I],Q,1.-std::exp(-1.75*Dt)) : Q;
            }
            for(int Vuelta=0;Vuelta<7;++Vuelta)
            {
                for(int I=1;I<N;++I)
                {
                    auto Q=Entre(Nudos[I-1],Nudos[I+1],.5);
                    Q.Z-=Arco(I)*Flecha*.04894348370484647;
                    Nudos[I]=Entre(Nudos[I],Q,.68);
                    if(I==1) Nudos[I]=Entre(Nudos[I],E.PalmaActual,.77);
                }
                E.Despejar(Nudos,N,true);
                for(int I=1;I<N;++I)
                {
                    if(Vuelta==3 || Vuelta==6)
                        Nudos[I].Z=std::max(Nudos[I].Z,Altura(Nudos[I].NEU())+2.5);
                    if(Anclado)
                    {
                        const auto D=Nudos[I]-Base[I];
                        const double K=D.Largo();
                        if(K>Dt*256.) Nudos[I]=Base[I]+D*(Dt*256./K);
                    }
                }
            }
            const double Largo=(A-B).Largo(),Tensa=Suave((Largo-131.)/66.);
            for(int I=2;I<N;++I)
            {
                const auto Q=Entre(Nudos[I-1],Nudos[I+1],.5);
                Puntos[I]=Entre(Nudos[I],Q,std::min(I<=3?.09*Tensa:.64,3.3/std::max(.0001,(Nudos[I]-Q).Largo())));
            }
            Puntos[1]=Entre(Entre(A,Puntos[2],.48),Nudos[1],.073*(1.-Tensa));
            Puntos[1].Z=std::min(Puntos[1].Z-2.3,A.Z-4.2+1.3*Tensa);
            for(int I=2;I<5;++I) Puntos[I].Z-=(.5+1.3*Tensa)*(5-I);
            const double Larga=Suave((Largo-207.)/82.);
            if(Larga>0.)
            {
                std::array<double,N+1> Longitudes{};
                for(int I=1;I<=N;++I) Longitudes[I]=Longitudes[I-1]+(Puntos[I]-Puntos[I-1]).Largo();
                for(int I=1;I<N;++I)
                {
                    const double F=Longitudes[I]/Longitudes[N];
                    Puntos[I].Z+=Larga*(A.Z+(B.Z-A.Z)*F-26.2*std::sin(F*3.14159265358979323846)-Puntos[I].Z);
                }
            }
            // Tras el alisado vuelve a comprobar la altura de cada tramo.
            for(int I=1;I<N;++I) Puntos[I].Z=std::max(Puntos[I].Z,Altura(Puntos[I].NEU())+2.5);
            Anclado=true;Suelto=false;Tramos=N;
        }
        void Empezar(const Escena& E)
        {
            // Al pasar de diez a nueve piezas se quita el nudo que menos acorta la línea.
            int Omitir=1;
            double Menor=1.e8;
            if(Anclado)
                for(int I=1;I<N;++I)
                {
                    const double D=(Puntos[I]-Puntos[I-1]).Largo()+(Puntos[I+1]-Puntos[I]).Largo()-
                                   (Puntos[I+1]-Puntos[I-1]).Largo();
                    if (D<Menor) {Menor=D;Omitir=I;}
                }
            for(int I=0;I<N;++I)
            {
                if(Anclado) Puntos[I]=Puntos[I+(I>=Omitir?1:0)];
                else
                {
                    const double T=1.-double(I)/(N-1);
                    Puntos[I]=E.Anilla-Punto{0.,5.5*T,84.*T};
                    Puntos[I].Z=std::max(Puntos[I].Z,E.Suelo+2.8);
                }
                Previos[I]=Puntos[I];
                if(I) Largos[I-1]=(Puntos[I]-Puntos[I-1]).Largo();
            }
            Tramos=N-1;
            Anclado=false;Suelto=true;Paso=0.;
        }
        template<class Cota>
        void Caer(const Escena& E,double Dt,Cota Altura)
        {
            const auto Inicial=Puntos[Tramos];
            const int Pasos=std::max(1,int(std::ceil(120.*Dt-.00001)));
            const double H=Dt/Pasos,Freno=std::exp(-2.92*H);
            const double Factor=Paso>0.?H/Paso*Freno:0.;
            Paso=H;
            for(int K=0;K<Pasos;++K)
            {
                Puntos[Tramos]=Entre(Inicial,E.Anilla,double(K+1)/Pasos);
                for (int I=0;I<Tramos;++I)
                {
                    const auto D=(Puntos[I]-Previos[I])*(K?Freno:Factor);
                    Previos[I]=Puntos[I];
                    Puntos[I]=Puntos[I]+D-Punto{0.,0.,981.*H*H};
                }
                for(int Vuelta=0;Vuelta<7;++Vuelta)
                    for(int I=0;I<Tramos;++I)
                    {
                        const auto D=Puntos[I+1]-Puntos[I];
                        const double L=D.Largo();
                        if(L<.00001) continue;
                        const double F=(L-Largos[I])/L;
                        Puntos[I]=Puntos[I]+D*(I+1==Tramos?F:F*.5);
                        if(I+1<Tramos) Puntos[I+1]=Puntos[I+1]-D*(F*.5);
                    }
                E.Despejar(Puntos,Tramos,false);
                for(int I=0;I<Tramos;++I)
                {
                    auto& P=Puntos[I];auto& V=Previos[I];
                    const double Z=Altura(P.NEU())+2.2;
                    if(P.Z<Z)
                    {
                        P.Z=V.Z=Z;
                        V.X+=(P.X-V.X)*.44;
                        V.Y+=(P.Y-V.Y)*.44;
                    }
                }
            }
        }
        template<class Cota>
        void Avanzar(const Escena& E,bool Cogido,double Rapidez,double Dt,Cota Altura)
        {
            if(Dt<0. || Dt>.24) { *this={};Dt=0.; }
            if(Activo!=Cogido)
            {
                Demora=!Cogido && Anclado && std::max(Rapidez,Velocidad)>20. &&
                    !E.Bordes[0].Activo && !E.Bordes[1].Activo && E.Detras>110. ? .36:0.;
                Activo=Cogido;Tiempo=0.;
            }
            else Tiempo+=Dt;
            if(Dt>0.) Velocidad=Rapidez;
            if(Cogido || Tiempo<Demora)
            {
                auto A=E.Mano;
                if(!Cogido)
                {
                    const double K=Suave((Tiempo/Demora-.62)/.38);
                    const auto D=E.Anilla-A;
                    A=A+D*(9.3*K/std::max(.0001,D.Largo()))-Punto{0.,0.,9.2*K};
                }
                const double Flecha=3.2+19.3*(1.-Suave(((A-E.Anilla).Largo()-81.)/62.))+
                    (Cogido?9.2*(1.-Suave(Tiempo/.237)):0.);
                if (!Anclado || Dt>0.) Formar(E,A,Flecha,Dt,Altura);
            }
            else
            {
                if(!Suelto) Empezar(E);
                if(Dt>0.) Caer(E,Dt,Altura);
            }
        }
    };
}
