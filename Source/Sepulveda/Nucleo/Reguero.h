#pragma once
#include "Llegada.h"
#include <array>
#include <cmath>

namespace SepTrigo
{
    using P=SepGeo::Posicion;
    // Impulso horizontal en cm/s. Solo una llegada libre puede llevar inercia
    // al reanudar. La primera lectura la consume incluso si se ha soltado la tecla.
    struct Impulso
    {
        double X=0.,Y=0.;
        bool Valido(int Version,bool Libre,double Correr) const
        {
            if (!std::isfinite(X) || !std::isfinite(Y) || !std::isfinite(Correr) || Correr<=0.) return false;
            if (Version<4 || !Libre) return X==0. && Y==0.;
            return std::hypot(X,Y)<=Correr+.001;
        }
        P Tomar(bool Avanza,bool Reubicada=false)
        {
            const P Velocidad=Avanza && !Reubicada ? P{X,Y,0.} : P{};
            X=Y=0.;
            return Velocidad;
        }
    };
    inline constexpr int Maximo=36,Capacidad=10+2*Maximo;
    inline constexpr double Gravedad=980.665; // cm/s²
    inline constexpr double Espacio=80.;       // separación entre desprendimientos, en cm
    inline double Distancia(P A,P B) {return std::hypot(B.X-A.X,B.Y-A.Y);}
    inline P Local(P O,double Rumbo,double Lado,double Atras)
    {
        const double C=std::cos(Rumbo),S=std::sin(Rumbo);
        return {O.X-S*Lado-C*Atras,O.Y+C*Lado-S*Atras,0.};
    }
    struct Caida
    {
        P Salida{},Final{};
        double Tiempo=0.,Duracion=0.;
        bool Activa() const {return Duracion>0.;}
        double Proporcion() const {return Activa()?std::fmin(1.,Tiempo/Duracion):0.;}
        P Centro() const
        {
            const double U=Proporcion();
            return {Salida.X+(Final.X-Salida.X)*U,Salida.Y+(Final.Y-Salida.Y)*U,
                    Salida.Z-.5*Gravedad*Tiempo*Tiempo};
        }
    };

    struct Rastro
    {
        bool Libre=false;
        double Previo=0.; // metros restantes hasta el PK 0 del Trigo
        double Acumulado=0.; // centímetros recorridos desde el último desprendimiento
        Caida Vuelo;
        int Cantidad=0;
        std::array<P,Maximo> Posiciones{};

        void Comenzar()
        {
            *this=Rastro{};
            Libre=true;
            Previo=SepGeo::LongitudPrevia();
        }
        int Cercano(P Pie) const
        {
            double D=1.e12;
            int Indice=-1;
            for (int I=0;I<Cantidad;++I)
            {
                const double R=Distancia(Pie,Posiciones[I]);
                if (R<D) {D=R; Indice=I;}
            }
            return Indice;
        }
        // La salida es la costura derecha de la cubierta. La altura del próximo
        // apoyo modifica el tiempo de caída y la distancia de avance del grano.
        template<typename FZ,typename FM>
        void Avanzar(P Antes,P Ahora,double Rad,double Dt,bool Entrando,FZ Altura,FM Pared)
        {
            if (!Libre || !(Dt>0.)) return;
            if (Vuelo.Activa())
            {
                Vuelo.Tiempo+=Dt;
                if (Vuelo.Tiempo>=Vuelo.Duracion)
                {
                    Posiciones[Cantidad++]=Vuelo.Final;
                    Vuelo=Caida{};
                }
            }
            if (!Entrando || Cantidad>=Maximo) return;
            const double D=Distancia(Antes,Ahora);
            if (D<1.e-6) return;
            Acumulado=std::fmin(Espacio+2.5,Acumulado+D);
            if (Vuelo.Activa() || Acumulado<Espacio-1.e-8) return;
            Acumulado=std::fmax(0.,Acumulado-Espacio);
            Vuelo.Salida=Local(Ahora,Rad,35.3,25.5);
            Vuelo.Salida.Z=Altura(Ahora)+113.;
            const double Deriva=7.6+3.8*std::sin((Cantidad+1)*1.94);
            const double Rapidez=std::fmin(132.,D/Dt);
            Vuelo.Duracion=.47;
            for (int J=0;J<4;++J)
            {
                P Q=Local(Vuelo.Salida,Rad,Deriva,-.8*Rapidez*Vuelo.Duracion);
                if (Pared(Q,21.)) Q={.68*Vuelo.Salida.X+.32*Ahora.X,.68*Vuelo.Salida.Y+.32*Ahora.Y,0.};
                Vuelo.Duracion=std::sqrt(2.*std::fmax(30.,Vuelo.Salida.Z-Altura(Q))/Gravedad);
                Vuelo.Final=Q;
            }
        }
        // Las versiones 1–3 y las guías sin guardado carecen de este bloque.
        // En v4 la primera palabra contiene el número de impactos consumados.
        int Escribir(double* B,int N) const
        {
            if (!Libre) return 0;
            if (!B || Cantidad<0 || Cantidad>Maximo || N<10+Cantidad*2) return -1;
            B[0]=Cantidad; B[1]=Previo; B[2]=Acumulado;
            B[3]=Vuelo.Salida.X; B[4]=Vuelo.Salida.Y; B[5]=Vuelo.Salida.Z;
            B[6]=Vuelo.Final.X; B[7]=Vuelo.Final.Y;
            B[8]=Vuelo.Tiempo; B[9]=Vuelo.Duracion;
            for (int I=0;I<Cantidad;++I)
            {
                B[10+2*I]=Posiciones[I].X;
                B[11+2*I]=Posiciones[I].Y;
            }
            return 10+Cantidad*2;
        }
        template<typename FZ>
        bool Leer(int Version,const double* B,int N,SepGeo::Guia Eje,FZ Altura)
        {
            if (Version<1 || Version>4 || (Version<4 && N>0)) return false;
            if (!N) {*this=Rastro{};return true;}
            if (!B || N<10 || N>Capacidad || Eje.Cantidad<3) return false;
            for (int I=0;I<N;++I) if (!std::isfinite(B[I])) return false;
            if (B[0]<0. || B[0]>Maximo || std::floor(B[0])!=B[0] || N!=10+int(B[0])*2 ||
                B[1]<0. || B[1]>SepGeo::LongitudPrevia()+1.e-8 || B[2]<0. || B[2]>Espacio+3.) return false;
            Rastro S;
            S.Libre=true; S.Cantidad=int(B[0]); S.Previo=B[1]; S.Acumulado=B[2];
            S.Vuelo={{B[3],B[4],B[5]},{B[6],B[7],0.},B[8],B[9]};
            const auto EnCalle=[&](P A)
            {
                if (std::abs(A.X)>75000. || std::abs(A.Y)>75000.) return false;
                Eje.Situar(A);
                return Eje.Desvio<310.;
            };
            if (!S.Vuelo.Activa())
            {
                for (int I=3;I<=9;++I) if (B[I]!=0.) return false;
            }
            else if (S.Cantidad>=Maximo || !EnCalle(S.Vuelo.Salida) || !EnCalle(S.Vuelo.Final) ||
                Distancia(S.Vuelo.Salida,S.Vuelo.Final)>=95. || B[8]<0. || B[8]>=B[9] || B[9]<=.23 || B[9]>=.75 ||
                !(std::abs(B[5]-Altura(S.Vuelo.Salida))<240.)) return false;
            for (int I=0;I<S.Cantidad;++I)
            {
                S.Posiciones[I]={B[10+2*I],B[11+2*I],0.};
                if (!EnCalle(S.Posiciones[I])) return false;
            }
            *this=S;
            return true;
        }
    };
}
