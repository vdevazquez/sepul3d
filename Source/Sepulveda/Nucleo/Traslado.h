#pragma once
#include "Malla.h"
#include "Mision.h"
#include <algorithm>
#include <array>
#include <limits>
#include <vector>

// Un saco, una reserva de interacción. Las muestras solo alteran la representación.
// Las coordenadas de las mallas y del camino son locales de UE, en cm y NEU.
namespace SepPorte
{
    using P=SepGeo::Posicion;
    constexpr double Pi=3.14159265358979323846;
    constexpr double Toma=.69,Levantar=.932,Salida=1.87;
    // La doble carga abarca el 11,7 % al principio y al final del paso.
    constexpr double ApoyoDoble=.117;
    constexpr double Grados=180./Pi;

    constexpr P operator+(P A,P B){return {A.X+B.X,A.Y+B.Y,A.Z+B.Z};}
    constexpr P operator-(P A,P B){return {A.X-B.X,A.Y-B.Y,A.Z-B.Z};}
    constexpr P operator*(P A,double K){return {A.X*K,A.Y*K,A.Z*K};}
    constexpr double Producto(P A,P B){return A.X*B.X+A.Y*B.Y+A.Z*B.Z;}
    constexpr P Cruz(P A,P B){return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X};}
    inline double Norma(P A){return std::sqrt(Producto(A,A));}
    inline P Uni(P A){return A*(1./std::max(1.e-14,Norma(A)));}
    inline double Plano(P A,P B){return std::hypot(B.X-A.X,B.Y-A.Y);}
    inline double Rumbo(P A,P B){return std::atan2(B.Y-A.Y,B.X-A.X);}
    inline double Delta(double A){return std::atan2(std::sin(A),std::cos(A));}
    inline double Sat(double T){return std::clamp(T,0.,1.);}
    inline double Curva(double T){const double F=Sat(T);return F*F*(3.-2.*F);}
    inline double Fase(double T,double A,double B){return Curva((T-A)/(B-A));}
    template<typename T> inline T Mezclar(T A,T B,double U){return A+(B-A)*U;}
    inline P Frente(double A){return {std::cos(A),std::sin(A),0.};}
    inline P Costado(double A){return {-std::sin(A),std::cos(A),0.};}
    inline P Avance(P A,double Giro,double Distancia){return A+Frente(Giro)*Distancia;}
    constexpr P Vertical{0.,0.,1.};

    // Cuaterniones sobre la misma base que FQuat. Un giro alrededor de Z
    // lleva el norte hacia el este. Los giros de la articulación van en radianes.
    struct Q
    {
        double X=0.,Y=0.,Z=0.,W=1.;
        Q Inversa() const{return {-X,-Y,-Z,W};}
        Q operator*(Q B) const
        {
            return {W*B.X+X*B.W+Y*B.Z-Z*B.Y,W*B.Y-X*B.Z+Y*B.W+Z*B.X,
                    W*B.Z+X*B.Y-Y*B.X+Z*B.W,W*B.W-X*B.X-Y*B.Y-Z*B.Z};
        }
        P Rotar(P A) const
        {
            const P U{X,Y,Z};
            const P V=Cruz(U,A);
            return A+(V*W+Cruz(U,V))*2.;
        }
        Q Unidad() const
        {
            const double M=std::sqrt(X*X+Y*Y+Z*Z+W*W);
            return M>1.e-12 ? Q{X/M,Y/M,Z/M,W/M} : Q{};
        }
        static Q Eje(P A,double Giro)
        {
            const double S=std::sin(.5*Giro);
            return {A.X*S,A.Y*S,A.Z*S,std::cos(.5*Giro)};
        }
        static Q Azimut(double A){return Eje(Vertical,A);}
        static Q Cabeceo(double A){return Eje({0.,-1.,0.},A);}
        static Q Inclinar(double A){return Eje({1.,0.,0.},A);}
        static Q Llevar(P A,P B)
        {
            const double D=1.+Producto(A,B);
            if (D<1.e-12)
            {
                const P E=Uni(Cruz(A,std::abs(A.Z)>.5?P{0.,1.,0.}:Vertical));
                return {E.X,E.Y,E.Z,0.};
            }
            const P E=Cruz(A,B);
            return Q{E.X,E.Y,E.Z,D}.Unidad();
        }
        static Q Interpolar(Q A,Q B,double T)
        {
            double D=A.X*B.X+A.Y*B.Y+A.Z*B.Z+A.W*B.W;
            const double Signo=D<0.?-1.:1.;
            D=std::min(1.,std::abs(D));
            const double R=std::acos(D),S=std::sin(R);
            const double F=S>1.e-8?std::sin((1.-T)*R)/S:1.-T;
            const double G=Signo*(S>1.e-8?std::sin(T*R)/S:T);
            return Q{A.X*F+B.X*G,A.Y*F+B.Y*G,A.Z*F+B.Z*G,A.W*F+B.W*G}.Unidad();
        }
    };
    struct Marco
    {
        P Pos{};
        Q Giro{};
        P Mundo(P A) const{return Pos+Giro.Rotar(A);}
        P Local(P A) const{return Giro.Inversa().Rotar(A-Pos);}
        Marco Componer(Marco B) const{return {Mundo(B.Pos),Giro*B.Giro};}
        Marco Inverso() const{return {Local({}),Giro.Inversa()};}
    };
    struct Bulto
    {
        Marco Base{};
        P Escala{1.,1.,1.};
        P Mundo(P A) const{return Base.Mundo({A.X*Escala.X,A.Y*Escala.Y,A.Z*Escala.Z});}
    };

    constexpr bool Cargar(Sep::Acto A){return A==Sep::Acto::CargarS1 || A==Sep::Acto::CargarS2;}
    constexpr bool Trasladar(Sep::Acto A)
    {
        return Cargar(A) || A==Sep::Acto::DescargarS1 || A==Sep::Acto::DescargarS2;
    }
    constexpr int Indice(Sep::Acto A)
    {
        return !Trasladar(A)?-1:(A==Sep::Acto::CargarS1 || A==Sep::Acto::DescargarS1?0:1);
    }
    struct Reserva
    {
        Sep::Acto Accion=Sep::Acto::Total;
        Sep::Sitio Lugar=Sep::Sitio::Total;
        int Revision=0;
        double Tiempo=0.,Duracion=0.;
        bool Activa() const{return Trasladar(Accion);}
        void Cancelar(){*this={};}
        bool Abrir(const Sep::Estado& E,Sep::Sitio S,Sep::Acto A,Sep::Contexto C,double Largo)
        {
            if (Activa() || !Trasladar(A) || !Sep::Permite(E,S,A,C) ||
                !(Largo>Salida && Largo<=45.)) return false;
            *this={A,S,E.Revision,0.,Largo};
            return true;
        }
        bool Avanzar(double Dt)
        {
            if (!Activa() || !(Dt>0.) || !std::isfinite(Dt)) return false;
            Tiempo=std::min(Duracion,Tiempo+Dt);
            return Tiempo>=Duracion;
        }
        // El controlador publica la copia solo si la entrega mantiene su turno
        // y su visibilidad al soltar. Cancelar o solicitar dos veces es inocuo.
        bool Confirmar(Sep::Estado& Copia,Sep::Contexto C,bool Accesible)
        {
            if (!Activa() || Tiempo<Duracion) return false;
            const auto Pendiente=*this;
            Cancelar();
            return Accesible && Pendiente.Revision==Copia.Revision &&
                   Sep::Aplicar(Copia,Pendiente.Lugar,Pendiente.Accion,C);
        }
    };

    struct Apoyo
    {
        P Pie{};
        double Giro=0.,Fondo=0.;
        Apoyo Hacia(Apoyo B,double T) const
        {
            return {Mezclar(Pie,B.Pie,T),Giro+Delta(B.Giro-Giro)*T,Mezclar(Fondo,B.Fondo,T)};
        }
        Apoyo Huella(int K) const
        {
            const double S=K?1.:-1.;
            return {Avance(Pie+Costado(Giro)*(11.2*S),Giro,-3.9*S),Giro+.083*S,0.};
        }
    };
    struct Perfil
    {
        P Centro{};
        double Angulo=0.,Ancho=0.,Frente=0.,Trasera=0.,Alto=0.;
        bool Cerca(P V,double R) const
        {
            const P D=V-Centro;
            const double L=Producto(D,Costado(Angulo)),U=Producto(D,SepPorte::Frente(Angulo));
            const double A=std::max(0.,std::abs(L)-Ancho);
            const double B=std::max({0.,U-Frente,-Trasera-U});
            return A*A+B*B<R*R;
        }
    };
    struct Paso
    {
        Apoyo Raiz{};
        double T=0.;
        Apoyo Botas[2]{};
    };
    struct Postura
    {
        Apoyo Raiz{};
        Apoyo Botas[2]{};
        // Fondo de cada huella indica en este instante cuánto se eleva la bota.
        double Vaiven=0.,Bote=0.,Tension=0.;
        int Intervalo=0;
    };
    struct Camino
    {
        Apoyo Inicio{},Fin{};
        std::vector<P> Ruta;
        std::vector<Paso> Pasos;
        double Margen=0.,Coste=0.,Marcha=0.,Llegada=0.,Deja=0.,Duracion=0.;
        // El contacto del pie ocurre al terminar el vuelo, antes de que
        // la pelvis se encuentre en el siguiente apoyo.
        double Pisada(std::size_t I) const
        {
            return Salida+Pasos[I].T-ApoyoDoble*(Pasos[I].T-Pasos[I-1].T);
        }
        Postura Leer(double Tiempo) const
        {
            const double T=Tiempo-Salida;
            std::size_t I=0;
            while (I+2<Pasos.size() && T>=Pasos[I+1].T) ++I;
            const auto& A=Pasos[I];
            const auto& B=Pasos[I+1];
            const double U=Sat((T-A.T)/(B.T-A.T)),V=Curva(U);
            const bool Giro=Plano(A.Raiz.Pie,B.Raiz.Pie)<1.;
            const double F=Giro?V:Mezclar(U,V,.28);
            const double Vuelo=Sat((U-ApoyoDoble)/(1.-2.*ApoyoDoble));
            const double Alza=std::sin(Pi*Vuelo);
            Postura R;
            R.Raiz=A.Raiz.Hacia(B.Raiz,F);
            R.Vaiven=(I%2? -1.:1.)*std::sin(Pi*U);
            R.Bote=(Giro?1.2:2.4)*R.Vaiven*R.Vaiven;
            R.Tension=-.019*R.Vaiven*R.Vaiven+.020*R.Vaiven;
            R.Intervalo=int(I);
            for (int J=0;J<2;++J)
            {
                R.Botas[J]=A.Botas[J].Hacia(B.Botas[J],Curva(Vuelo));
                if (int(I%2)==J)
                    R.Botas[J].Fondo=Alza*Alza*
                        std::min(8.5,4.4+.043*Plano(A.Botas[J].Pie,B.Botas[J].Pie));
            }
            return R;
        }
        void Pisar()
        {
            Pasos.clear();
            Pasos.push_back({Inicio,0.,{Inicio.Huella(0),Inicio.Huella(1)}});
            auto Agregar=[&](P Pie,double A,double Dt)
            {
                const auto& Anterior=Pasos.back();
                const double Giro=Anterior.Raiz.Giro+Delta(A-Anterior.Raiz.Giro);
                Pasos.push_back({{Pie,Giro,0.},Anterior.T+Dt,{}});
            };
            auto Girar=[&](P Pie,double A)
            {
                const double Antes=Pasos.back().Raiz.Giro;
                const double D=Delta(A-Antes);
                const int N=int(std::ceil((std::abs(D)-.42)/.92));
                for (int I=1;I<=N;++I) Agregar(Pie,Antes+D*I/N,.365+.103*std::abs(D)/N);
            };
            for (std::size_t I=1;I<Ruta.size();++I)
            {
                const P A=Ruta[I-1],B=Ruta[I];
                const double D=Plano(A,B);
                if (D<5.) continue;
                const double Giro=Rumbo(A,B);
                const int N=int(std::ceil(D/42.8));
                if (I==1 || std::abs(Delta(Giro-Pasos.back().Raiz.Giro))>1.14) Girar(A,Giro);
                for (int J=1;J<=N;++J) Agregar(Mezclar(A,B,double(J)/N),Giro,std::max(.496,D/N/77.4));
            }
            Girar(Fin.Pie,Fin.Giro);
            Agregar(Fin.Pie,Fin.Giro,.474);
            for (std::size_t I=1;I<Pasos.size();++I)
            {
                const int K=int((I-1)%2);
                const auto M=Pasos[I].Raiz.Hacia(Pasos[std::min(Pasos.size()-1,I+1)].Raiz,.5);
                Pasos[I].Botas[K]=M.Huella(K);
                Pasos[I].Botas[1-K]=Pasos[I-1].Botas[1-K];
            }
            Marcha=Pasos.back().T;
            Llegada=Salida+Marcha;
            Deja=Llegada+.97;
            Duracion=Deja+.75;
        }
    };
}
