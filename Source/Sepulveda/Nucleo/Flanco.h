#pragma once
#include "Testera.h"
#include "Enseres.h"
#include <map>
#include <vector>

namespace SepGeo
{
    // En planta NEU, en cm. La caja de búsqueda incluye 2 m alrededor de cada
    // celda, bastante para la mitad del tramo más largo y el radio adicional.
    // Las fachadas proceden de SPL1 y los apoyos exentos de las huellas físicas.
    struct Linderos
    {
        struct Arista
        {
            Posicion A{},B{};
            int Modo=0; // -1 referencia, 0 común, 1 laboratorio
            double Inferior=-1.e7,Superior=1.e7;
        };
        struct Limite
        {
            bool Hay=false;
            double Holgura=1.e6;
            Posicion Pared{},Eje{};
        };
        using Coleccion=std::vector<Arista>;
        std::map<int,Coleccion> Celdas;
        static int Celda(double P){return int(std::floor(P/800.));}
        void Incluir(Arista T)
        {
            if (T.A.X==T.B.X && T.A.Y==T.B.Y) return;
            const int X0=Celda(std::min(T.A.X,T.B.X)-200.),X1=Celda(std::max(T.A.X,T.B.X)+200.);
            const int Y0=Celda(std::min(T.A.Y,T.B.Y)-200.),Y1=Celda(std::max(T.A.Y,T.B.Y)+200.);
            for (int X=X0;X<=X1;++X)
            for (int Y=Y0;Y<=Y1;++Y) Celdas[1000*X+Y].push_back(T);
        }
        void Edificio(const Bloque& B)
        {
            if (B.Id==-1) return;
            const int Modo=B.Id==-2?1:B.Id==591?-1:0;
            double Base=1.e7;
            if (B.Id==-2) for (std::uint32_t I=0;I<B.N;++I) Base=std::min(Base,B.Vertice(I).Z);
            for (std::uint32_t I=0;I<B.Tri*3;I+=3)
            for (std::uint32_t J=0;J<3;++J)
            {
                const auto A=B.Vertice(B.Indice(I+J));
                const auto D=B.Vertice(B.Indice(I+(J+1)%3));
                const auto C=B.Vertice(B.Indice(I+(J+2)%3));
                if (A.Z==D.Z && A.Z<C.Z && A.Z<=Base) Incluir({A,D,Modo});
            }
        }
        void Enser(const HuellaMueble& H)
        {
            for (int I=0;I<H.Cantidad;++I)
                Incluir({H.Vertices[I],H.Vertices[(I+1)%H.Cantidad],1,H.Z0,H.Z1});
        }

        // Punto más cercano entre dos segmentos. Los extremos solos perderían
        // el cruce de dos aristas en la esquina de un edificio.
        template<typename F>
        Limite Tramo(EjeAnimal V,double Extra,bool Laboratorio,F Altura,double Vista=-1.e7) const
        {
            const auto A=V.Proximal,B=V.Distal;
            const int Indice=1000*Celda(.5*(A.X+B.X))+Celda(.5*(A.Y+B.Y));
            const auto Grupo=Celdas.find(Indice);
            if (Grupo==Celdas.end()) return {};
            const double R=V.Grosor+Extra,U=B.X-A.X,W=B.Y-A.Y;
            const double X0=std::min(A.X,B.X)-R,X1=std::max(A.X,B.X)+R;
            const double Y0=std::min(A.Y,B.Y)-R,Y1=std::max(A.Y,B.Y)+R;
            double Techo=-1.e7,Mejor=R*R;
            Limite Hallado;
            const auto Separar=[&](Posicion P,Posicion Q)
            {
                const double X=P.X-Q.X,Y=P.Y-Q.Y,D2=X*X+Y*Y;
                if (D2<Mejor) {Mejor=D2;Hallado={true,0.,P,Q};}
            };
            for (const auto& T:Grupo->second)
            {
                if ((Laboratorio?T.Modo<0:T.Modo>0) || std::min(T.A.X,T.B.X)>X1 || std::max(T.A.X,T.B.X)<X0 ||
                    std::min(T.A.Y,T.B.Y)>Y1 || std::max(T.A.Y,T.B.Y)<Y0) continue;
                if (T.Inferior>-1.e6)
                {
                    if (Vista> -1.e6 && Vista>T.Superior+13.) continue;
                    if (Techo< -1.e6) Techo=Vista> -1.e6?Vista+19.:std::max(Altura(A),Altura(B))+184.;
                    if (Techo<T.Inferior) continue;
                }
                const double X=T.B.X-T.A.X,Y=T.B.Y-T.A.Y;
                const double I=T.A.X-A.X,J=T.A.Y-A.Y,K=U*Y-W*X;
                if (K!=0.)
                {
                    const double S=(I*Y-J*X)/K,H=(I*W-J*U)/K;
                    if (S>=0. && S<=1. && H>=0. && H<=1.)
                    {
                        const Posicion P{A.X+U*S,A.Y+W*S,0.};
                        return {true,-V.Grosor,P,P};
                    }
                }
                Separar(T.A,V.Cercano(T.A));
                Separar(T.B,V.Cercano(T.B));
                const EjeAnimal Muro{T.A,T.B,true};
                Separar(Muro.Cercano(A),A);
                Separar(Muro.Cercano(B),B);
            }
            if (Hallado.Hay) Hallado.Holgura=std::sqrt(Mejor)-V.Grosor;
            return Hallado;
        }

        template<typename F>
        Limite Espacio(const Cuello& V,bool Laboratorio,F Altura,double Extra=0.) const
        {
            auto H=Tramo(V,Extra,Laboratorio,Altura);
            for (const auto& Eje:{V.Grupa,V.Flanco})
            {
                const auto L=Tramo(Eje,Extra,Laboratorio,Altura);
                if (L.Holgura<H.Holgura) H=L;
            }
            return H;
        }

        template<typename F>
        bool Cerca(Posicion P,double R,bool Laboratorio,F Altura) const
        {
            return Tramo({P,P,true,R},0.,Laboratorio,Altura).Hay;
        }

        // Si es preciso girar casi media vuelta, escoge el arco con holgura.
        template<typename F>
        double Orientar(MarchaAnimal M,double Delta,double Paso,bool Laboratorio,F Altura) const
        {
            double Sentido=Delta<0.?-1.:1.;
            if (std::abs(Delta)>1.72 && Paso>0. && Cerca(M.Centro,194.,Laboratorio,Altura))
            {
                const auto Coste=[&](double Signo)
                {
                    double Hueco=24.;
                    for (const double D:{.47,.91,1.28})
                    {
                        const auto V=Testera({M.Centro,M.Giro+D*Signo},Altura);
                        Hueco=std::min(Hueco,Espacio(V,Laboratorio,Altura,24.).Holgura);
                    }
                    return Hueco;
                };
                const double Habitual=Coste(Sentido);
                if (Habitual<2.5 && Coste(-Sentido)>Habitual+7.) Sentido=-Sentido;
            }
            return Sentido*std::min(std::abs(Delta),Paso);
        }

        // Paso lateral máximo de 72 cm/s. El adaptador físico valida cuerda,
        // suelo, escalones y cápsulas de los personajes antes de aceptarlo.
        template<typename F,typename G>
        MarchaAnimal AdmitirGiro(MarchaAnimal M,MarchaAnimal Meta,Posicion Pie,double Dt,
                                 bool Laboratorio,F Altura,G Libre,double Radio=27.5) const
        {
            if (!(Dt>0.) || !Cerca(M.Centro,195.,Laboratorio,Altura)) return Admitir(M,Meta,Pie,Altura,Radio);
            const auto Antes=Testera(M,Altura);
            const double Tope=std::min(.01,Antes.Despeje(Pie,Radio));
            const double Inicial=std::min(0.,Espacio(Antes,Laboratorio,Altura).Holgura);
            const auto Pasa=[&](MarchaAnimal Prueba)
            {
                const auto V=Testera(Prueba,Altura);
                return V.Despeje(Pie,Radio)>=Tope && Espacio(V,Laboratorio,Altura).Holgura>=Inicial;
            };
            if (Pasa(Meta)) return Meta;
            const auto H=Espacio(Testera(Meta,Altura),Laboratorio,Altura);
            const auto Dist=[](Posicion A,Posicion B){return std::hypot(A.X-B.X,A.Y-B.Y);};
            if (H.Holgura<Inicial)
            {
                const auto Q=Dist(H.Eje,H.Pared)<.001 ? M.Centro:H.Eje;
                const double Separar=std::min(72.*Dt,.4-H.Holgura)/std::max(1.e-8,Dist(Q,H.Pared));
                const double X=Meta.Centro.X-M.Centro.X+(Q.X-H.Pared.X)*Separar;
                const double Y=Meta.Centro.Y-M.Centro.Y+(Q.Y-H.Pared.Y)*Separar;
                const double K=std::min(1.,std::max(72.*Dt,Dist(Meta.Centro,M.Centro))/std::max(1.e-8,std::hypot(X,Y)));
                const Posicion Otra{M.Centro.X+X*K,M.Centro.Y+Y*K,M.Centro.Z};
                if (Dist(Otra,Pie)<=LongitudRamal && Dist(Otra,Pie)>=57.+Radio && Libre(Otra)) Meta.Centro=Otra;
                if (Pasa(Meta)) return Meta;
            }
            const double Delta=std::remainder(Meta.Giro-M.Giro,6.283185307179586);
            const auto Mezclar=[&](double T)
            {
                return MarchaAnimal{{M.Centro.X+(Meta.Centro.X-M.Centro.X)*T,
                    M.Centro.Y+(Meta.Centro.Y-M.Centro.Y)*T,M.Centro.Z},M.Giro+Delta*T};
            };
            double Si=0.,No=1.;
            for (int I=0;I<10;++I)
            {
                const double T=(Si+No)*.5;
                if (Pasa(Mezclar(T))) Si=T; else No=T;
            }
            return Mezclar(Si);
        }

        template<typename F,typename G>
        MarchaAnimal Conducir(MarchaAnimal M,Posicion Pie,double Dt,bool Laboratorio,bool Cargada,
                             F Altura,G Libre,Posicion Entrada,Posicion Salida,double Rapidez,double Radio=27.5) const
        {
            const auto Meta=SeguirRamal(M.Centro,Pie,M.Giro,Dt,Cargada,Libre,Entrada,Salida,Rapidez,
                [&](double D,double Paso){return Orientar(M,D,Paso,Laboratorio,Altura);});
            return AdmitirGiro(M,Meta,Pie,Dt,Laboratorio,Altura,Libre,Radio);
        }
    };
}
