#pragma once

#include <algorithm>
#include <cmath>

// Control a pie de Elvira. Ejes geográficos Este y Norte en metros.
// Los ángulos crecen desde el Norte hacia el Este, en radianes.
// La cápsula del motor resuelve los choques entre Proponer y Aceptar.
namespace SepViraje
{
    struct Vector
    {
        double E=0., N=0.;
        double Largo() const { return std::hypot(E,N); }
        Vector operator+(Vector V) const { return {E+V.E,N+V.N}; }
        Vector operator-(Vector V) const { return {E-V.E,N-V.N}; }
        Vector operator*(double Escala) const { return {E*Escala,N*Escala}; }
        double Producto(Vector V) const { return E*V.E+N*V.N; }
    };
    struct Limites
    {
        double Acelerar=5.2, Frenar=8.4, Correr=4.2;
        double Giro=5.55, AcelerarGiro=36.6;
    };
    inline double Tope(double V,double Cota) { return std::clamp(V,-Cota,Cota); }
    inline double Angulo(double V) { return std::atan2(std::sin(V),std::cos(V)); }
    inline double Suave(double V)
    {
        V=std::clamp(V,0.,1.);
        return V*V*(3.-2.*V);
    }
    inline double Signo(double V) { return V<0.?-1.:V>0.?1.:0.; }
    inline double Lado(double Giro,double V)
    {
        return std::abs(Giro)>.1 ? Signo(Giro) : V>.48 ? 1. : -1.;
    }

    struct Orden
    {
        double Rumbo=0., Meta=0.;
    };

    struct Mando
    {
        Vector Velocidad{}, Aceleracion{};
        double Giro=0., Rozamiento=0.;

        // Al invertir la marcha, frenar el avance antes de desplazar el peso.
        // Si hay una pared, no forzar un paso lateral hacia ella.
        Vector Proponer(Vector Previa,double Cuerpo,Orden Peticion,double Dt,const Limites& C) const
        {
            if (!(Dt>0.)) return Previa;
            const double V=Previa.Largo();
            const double Diferencia=Angulo(Peticion.Rumbo-Cuerpo-Giro*.009);
            const double Error=std::abs(Diferencia);
            const double Apoyo=Suave((1.604-Error)/.926);
            const double Flexion=(1.-Suave(Rozamiento/.09))*Suave((Error-.53)/.98)*Suave((1.49-V)/.945);
            const double Lateral=Error>3.095?Lado(Giro,V):Signo(Diferencia);
            const double Corto=Flexion*(.22+.24*Suave(std::abs(Giro)/3.3));
            const double Meta=std::min(Peticion.Meta,std::max({.011*Suave(Rozamiento/.09),Corto,Peticion.Meta*Apoyo}));
            const double Compensar=(Error-std::min({Error,1.24,.32*Error+.27}))*Flexion;
            const double Eje=Peticion.Rumbo-Lateral*Compensar;
            const Vector Cambio=Vector{std::sin(Eje)*Meta,std::cos(Eje)*Meta}-Previa;
            const double Falta=Cambio.Largo();
            const bool Activa=Peticion.Meta>0.;
            if (Falta<1.e-8) return Activa?Previa:Vector{};
            const double Freno=Activa?Suave(-Previa.Producto(Cambio)/(Falta*.97)):1.;
            const double Carga=C.Acelerar+(C.Frenar-C.Acelerar)*Freno;
            const double Salida=Activa?.62+.38*Suave(V/.24):1.;
            const double Curva=Suave(V/1.1)*std::min(1.,(V*std::abs(Giro)+.19)/Carga);
            const double Llegada=Activa?std::max(Curva,.64+.36*Suave(Falta/.26)):.58+.42*Suave(Falta/.37);
            return Previa+Cambio*std::min(1.,Carga*Dt*std::min(Salida,Llegada)/Falta);
        }

        // La pelvis anticipa el giro sin girar de golpe el cuerpo entero.
        double Orientar(double Cuerpo,double V,double Eje,Orden Peticion,double Dt,const Limites& C) const
        {
            double Destino=Cuerpo;
            if (Peticion.Meta>0.)
            {
                double Resto=Angulo(Peticion.Rumbo-Eje);
                if (std::abs(Resto)>3.095) Resto=Lado(Giro,V)*std::abs(Resto);
                const double Apoyo=1.-Suave((V-.18)/2.05);
                const double Margen=.21+2.94*Apoyo*Apoyo;
                Destino=V>.06?Eje+Tope(Resto,Margen):Peticion.Rumbo;
            }
            else if (V>.08 && std::abs(Angulo(Eje-Cuerpo))<.39) Destino=Eje;
            double Error=Angulo(Destino-Cuerpo);
            if (std::abs(Error)>3.095) Error=Lado(Giro,V)*std::abs(Error);
            const double Impulso=C.AcelerarGiro;
            const double Inicio=std::abs(Error)+Giro*Giro/(2.*Impulso);
            const double Admisible=C.Giro*(.726+.274*Suave((Inicio-.44)/1.11));
            const double Techo=std::min(Admisible,std::sqrt(std::abs(Error)*1.62*Impulso));
            const double Pedido=Tope(Error*13.8,Techo);
            const double Siguiente=Giro+Tope(Pedido-Giro,Impulso*Dt);
            return std::abs(Siguiente)<.00001?Cuerpo:Cuerpo+Dt*Siguiente;
        }

        // Resolver con la componente realmente admitida por el suelo y los muros.
        // La velocidad de retorno es el impulso que se conserva al próximo paso.
        Vector Aceptar(Vector Propuesta,Vector Aceptada,double& Cuerpo,Orden Peticion,double Dt,const Limites& C)
        {
            if (!(Dt>0.)) return Propuesta;
            const double Beta=1.-std::exp(-Dt/.07);
            const Vector D=(Aceptada-Velocidad)*(1./Dt);
            Aceleracion=Aceleracion+(Vector{Tope(D.E,16.),Tope(D.N,16.)}-Aceleracion)*Beta;
            Velocidad=Aceptada;
            const double Eje=std::atan2(Aceptada.E,Aceptada.N);
            const double V=Aceptada.Largo();
            const bool Roce=(Aceptada-Propuesta).Largo()>.012;
            Rozamiento=Roce?.196:std::max(0.,Rozamiento-Dt);
            if (Roce && V>.025 && Peticion.Meta>0.)
            {
                const double Diferencia=Angulo(Peticion.Rumbo-Eje);
                if (std::abs(Diferencia)<1.852) Peticion.Rumbo=Eje+Tope(Diferencia,.112);
            }
            const double Antes=Cuerpo;
            Cuerpo=Orientar(Cuerpo,V,Eje,Peticion,Dt,C);
            Giro=(Cuerpo-Antes)/Dt;
            if (!Roce) return Propuesta;
            return V<.009 ? Vector{} : Aceptada*std::min(1.,C.Correr/V);
        }
    };
    // Un fotograma lento puede incluir varios apoyos. Se entrega al motor
    // el promedio que recorre la distancia de esos pasos y se conserva la
    // velocidad final solo después de comprobar el desplazamiento efectivo.
    struct Marcha
    {
        Mando Actual{}, Ensayo{};
        double Rumbo=0., Inicio=0., Tiempo=0.;
        Vector Media{}, Final{};
        Limites Ajustes{};
        Orden Peticion{};
        bool Pendiente=false;

        Vector Solicitar(Vector V,double A,Orden P,double Dt,Limites C)
        {
            if (!(Dt>0.)) return V;
            Inicio=A;
            Ajustes=C;
            Peticion=P;
            Tiempo=Dt;
            Ensayo=Actual;
            Rumbo=Inicio;
            Final=V;
            Vector Distancia{};
            // Tolerancia para 1/60 y 1/30 en el reloj float de CharacterMovement.
            const int Pasos=static_cast<int>(std::ceil(std::clamp(Dt*60.-.00001,1.,30.)));
            const double H=Dt/Pasos;
            for (int I=0;I<Pasos;I++)
            {
                const Vector Siguiente=Ensayo.Proponer(Final,Rumbo,P,H,C);
                Distancia=Distancia+Siguiente*H;
                Final=Ensayo.Aceptar(Siguiente,Siguiente,Rumbo,P,H,C);
            }
            Pendiente=true;
            Media=Distancia*(1./Dt);
            return Media;
        }
        Vector Confirmar(Vector Delta)
        {
            if (!Pendiente) return Final;
            Pendiente=false;
            const Vector Aceptada=Delta*(1./Tiempo);
            if ((Aceptada-Media).Largo()>.012)
            {
                Rumbo=Inicio;
                Final=Actual.Aceptar(Media,Aceptada,Rumbo,Peticion,Tiempo,Ajustes);
            }
            else
            {
                Actual=Ensayo;
                // El siguiente cálculo debe partir de la medida del movimiento.
                Actual.Velocidad=Tiempo<.016668?Aceptada:Final;
            }
            return Final;
        }
    };
    // Único límite de unidades entre el motor y la simulación.
    inline Vector DesdeUnreal(double X,double Y) { return {Y*.01,X*.01}; }
    struct Centimetros { double X,Y; };
    inline Centimetros HaciaUnreal(Vector V) { return {V.N*100.,V.E*100.}; }
}
