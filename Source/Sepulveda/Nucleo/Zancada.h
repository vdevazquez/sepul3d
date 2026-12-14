#pragma once
#include "Malla.h"

namespace SepPaso
{
    using Punto=SepGeo::Posicion;
    constexpr double DosPi=6.283185307179586;
    inline double Acotar(double D,double A,double B) {return std::fmax(A,std::fmin(B,D));}
    inline double Suave(double R) {const double T=Acotar(R,0.,1.);return T*T*(3.-2.*T);}
    struct Pie
    {
        float Fase=0;
        bool Apoyado=false;
        double Escala=1., Soltar=0., Elevar=0.;
    };
    struct Suela
    {
        // El giro más corto entre la vertical y la normal del apoyo conserva
        // las distancias de la suela sin deformarla por cizalla.
        Punto Anterior{},Centro{},N{0.,0.,1.};
        Punto Girar(Punto V) const
        {
            const double T=(N.X*V.X+N.Y*V.Y)/(1.+N.Z);
            return {V.X+N.X*(V.Z-T),V.Y+N.Y*(V.Z-T),N.Z*V.Z-(N.X*V.X+N.Y*V.Y)};
        }
        Punto Aplicar(Punto V) const
        {
            const auto Q=Girar({V.X-Anterior.X,V.Y-Anterior.Y,V.Z});
            return {Centro.X+Q.X,Centro.Y+Q.Y,Centro.Z+Q.Z};
        }
        Punto Tobillo() const
        {
            const auto T=Aplicar({Anterior.X-4.,Anterior.Y,9.});
            return {T.X-Anterior.X+4.,T.Y-Anterior.Y,T.Z-9.};
        }
        Punto AjustarPierna(Punto V,double AlturaInicial) const
        {
            const auto D=Tobillo();
            const double W=Suave((44.-AlturaInicial)/33.);
            return {V.X+W*D.X,V.Y+W*D.Y,V.Z+W*D.Z};
        }
    };
    struct Fijacion
    {
        bool Activa=false;
        Punto Fijo{};
        Punto Sujetar(Punto Q,const Pie& P,double Peso)
        {
            if (Peso<.97 || (!P.Apoyado && P.Soltar>=1.)) {Activa=false;return Q;}
            if (!Activa)
            {
                if (P.Apoyado) {Fijo=Q;Activa=true;}
                return Q;
            }
            const double X=Fijo.X-Q.X,Y=Fijo.Y-Q.Y;
            const double K=(1.-P.Soltar)*std::fmin(1.,8./std::fmax(.001,std::hypot(X,Y)));
            return {Q.X+X*K,Q.Y+Y*K,Q.Z};
        }
    };
    struct Zancada
    {
        double Fase=0., Carrera=0., Cuesta=0.;
        Fijacion Apoyos[2]{};
        int Contacto=-1;
        void Avanzar(double Distancia,double Velocidad,double Dt,bool Escalera,double Longitud)
        {
            Contacto=-1;
            if (!(Dt>0.) || Distancia>100. || Distancia<0.)
            {
                for (auto& V:Apoyos) V.Activa=false;
                return;
            }
            const double Cambio=Dt*4.;
            Carrera+=Acotar((Escalera?0.:Acotar((Velocidad-165.)/255.,0.,1.))-Carrera,-Cambio,Cambio);
            Cuesta+=Acotar((Escalera?1.:0.)-Cuesta,-Cambio,Cambio);
            const double Nueva=Fase+Distancia/(Longitud*Escala());
            const int Antes=int(2.*Fase),Despues=int(2.*Nueva);
            if (Despues!=Antes) Contacto=Despues%2;
            Fase=Nueva-std::floor(Nueva);
        }
        double Escala() const {return 1.+.72*Carrera-.30*Cuesta;}
        Pie Momento(int Lado) const
        {
            // El clip exportado de Elvira muestra una suela inmóvil entre los
            // cuadros 0 y 13 de 24. En el otro pie el desfase es medio ciclo.
            constexpr double ApoyoOriginal=13./24.;
            const double Inicio=Lado*.5;
            const double T=Fase-Inicio-std::floor(Fase-Inicio);
            const double Duracion=ApoyoOriginal-.22*Carrera;
            const double Vuelo=Acotar((T-Duracion)/(1.-Duracion),0.,1.);
            const double Retardo=T<=Duracion ? T*ApoyoOriginal/Duracion : ApoyoOriginal+Vuelo*(1.-ApoyoOriginal);
            const double Subir=(4.8*Carrera+2.7*Cuesta)*std::pow(std::sin(Vuelo*(DosPi*.5)),2);
            return {float(Retardo+Inicio),T<=Duracion,Escala()*Duracion/ApoyoOriginal,Suave(Vuelo/.38),Subir};
        }
        template<typename F>
        Suela Alinear(int Lado,Punto Centro,double EjeBase,double Peso,Punto Cuerpo,double Yaw,F Altura)
        {
            const auto M=Momento(Lado);
            const double C=std::cos(Yaw),S=std::sin(Yaw);
            const double X=Centro.X+(Centro.X-EjeBase)*(M.Escala-1.)*Peso;
            const double Y=Centro.Y;
            const auto Q=Apoyos[Lado].Sujetar({Cuerpo.X+C*X-S*Y,Cuerpo.Y+S*X+C*Y,Cuerpo.Z},M,Peso);
            const double Z=Altura(Q);
            const auto Medir=[&](double A,double B)
            {
                const double D=Altura(Punto{Q.X+C*A-S*B,Q.Y+S*A+C*B,Q.Z})-Z;
                // Un retorno elevado de pared no debe girar ni arrastrar una pierna.
                return std::abs(D)<1.17*std::hypot(A,B)+1. ? D : 0.;
            };
            constexpr double Largo=11.5, Ancho=4.5;
            const double Puntera=Medir(Largo,0.),Talon=Medir(-Largo,0.);
            const double Exterior=Medir(0.,Ancho),Interior=Medir(0.,-Ancho);
            const double GX=(Puntera-Talon)/(2.*Largo),GY=(Exterior-Interior)/(2.*Ancho);
            const double PesoSuelo=Acotar(1.-(Centro.Z-4.7)/14.,.15,1.);
            const double K=PesoSuelo*std::fmin(1.,.79/std::fmax(.001,std::hypot(GX,GY)));
            const double A=K*GX,B=K*GY;
            const double Ajuste=std::fmax(std::fmax(Puntera-A*Largo,Talon+A*Largo),
                                          std::fmax(Exterior-B*Ancho,Interior+B*Ancho));
            const double H=Acotar(Z-Cuerpo.Z,-31.,31.)+Acotar(Ajuste,0.,2.5)*PesoSuelo+Peso*M.Elevar;
            const double Inv=1./std::sqrt(1.+A*A+B*B);
            return {Centro,{C*(Q.X-Cuerpo.X)+S*(Q.Y-Cuerpo.Y),C*(Q.Y-Cuerpo.Y)-S*(Q.X-Cuerpo.X),H},
                           {-A*Inv,-B*Inv,Inv}};
        }
        // La saya ya lleva su animación de tela por hileras. Se recoge unos
        // centímetros junto a la rodilla alta. La cintura permanece inmóvil.
        double Recoger(Punto V,const Suela& Izquierda,const Suela& Derecha) const
        {
            const double Derecho=Suave((V.Y+10.)/20.);
            const double Z=(1.-Derecho)*Izquierda.Centro.Z+Derecho*Derecha.Centro.Z;
            const double Frente=Suave((V.X+12.)/23.);
            return Suave((61.-V.Z)/25.)*Frente*Acotar(.21*Z+1.6*Carrera,0.,5.8);
        }
    };
}
