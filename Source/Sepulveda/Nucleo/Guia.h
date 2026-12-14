#pragma once
#include "Malla.h"
#include <array>

// El ayudante solo propone una dirección y una mirada. El movimiento real sigue en manos de
// CharacterMovement. Las posiciones recibidas, en centímetros, ya incluyen su respuesta al terreno.
namespace SepGeo
{
    enum class ResultadoRuta { EnCurso, Meta, Detenido, Desviado, SinRamal, Interrumpido };
    struct Orientacion
    {
        double Rumbo=0, Mirada=0, Intensidad=0;
        bool Recoger=false, Soltar=false;
    };
    struct Guia
    {
        std::array<Posicion,128> Puntos{};
        std::array<double,128> Abscisas{};
        int Cantidad=0;
        bool Subida=false, Regreso=false, Porte=false;
        double Tiempo=0, Estacion=0, Desvio=0, MayorDesvio=0, Atasco=0, Espera=0;
        double Recogida=-1, Suelta=-1;
        ResultadoRuta Resultado=ResultadoRuta::EnCurso;

        bool Incluir(Posicion P) {
            if (Cantidad>=int(Puntos.size())) return false;
            if (Cantidad>0) {
                const auto Anterior=Puntos[Cantidad-1];
                const double Longitud=std::hypot(P.X-Anterior.X,P.Y-Anterior.Y);
                if (!(Longitud>.01)) return false;
                Abscisas[Cantidad]=Abscisas[Cantidad-1]+Longitud;
            }
            Puntos[Cantidad++]=P;
            return true;
        }
        double Total() const { return Cantidad ? Abscisas[Cantidad-1] : 0.; }
        Posicion Punto(double Distancia) const {
            if (Distancia<=0. || !Cantidad) return Puntos[0];
            for (int I=1; I<Cantidad; ++I) {
                if (Distancia>Abscisas[I]) continue;
                const auto P=Puntos[I-1],Q=Puntos[I];
                const double U=(Distancia-Abscisas[I-1])/(Abscisas[I]-Abscisas[I-1]);
                return {P.X+U*(Q.X-P.X),P.Y+U*(Q.Y-P.Y),0};
            }
            return Puntos[Cantidad-1];
        }
        void Situar(Posicion Pie) {
            Desvio=1.e10;
            for (int I=1; I<Cantidad; ++I) {
                const auto P=Puntos[I-1],Q=Puntos[I];
                const double X=Q.X-P.X, Y=Q.Y-P.Y;
                const double T=std::fmin(1.,std::fmax(0.,((Pie.X-P.X)*X+(Pie.Y-P.Y)*Y)/(X*X+Y*Y)));
                const double Error=std::hypot(Pie.X-P.X-X*T,Pie.Y-P.Y-Y*T);
                if (Error>=Desvio) continue;
                Desvio=Error;
                Estacion=Abscisas[I-1]+T*(Abscisas[I]-Abscisas[I-1]);
            }
            MayorDesvio=std::fmax(MayorDesvio,Desvio);
        }
        Orientacion Avanzar(Posicion Pie,double Dt) {
            Orientacion O;
            if (Resultado!=ResultadoRuta::EnCurso || !(Dt>0.)) return O;
            const double Previa=Estacion;
            Situar(Pie);
            if (Cantidad<2 || Desvio>150.) { Resultado=ResultadoRuta::Desviado; return O; }
            if (!Subida && !Porte && Recogida<0. && Tiempo+1.e-6>=55./60.) { Recogida=Tiempo; O.Recoger=true; }
            if (!Subida && !Porte && Suelta<0. && Tiempo+1.e-6>=47.) { Suelta=Tiempo; O.Soltar=true; }
            Tiempo+=Dt;
            if (std::abs(Estacion-Previa)<Dt*1.5 && Espera<=0.) Atasco+=Dt;
            else Atasco=0;
            if (Atasco>1.3) { Resultado=ResultadoRuta::Detenido; return O; }
            double Falta=Regreso ? Estacion : Total()-Estacion;
            if (Falta<=11. && Desvio<=16.) {
                if (!Subida || Regreso) { Resultado=ResultadoRuta::Meta; return O; }
                Regreso=true;
                Espera=.9;
                Falta=Estacion;
            }
            const double Sentido=Regreso ? -1. : 1.;
            const auto Andar=Punto(Estacion+Sentido*44.);
            const auto Mirar=Punto(Estacion+Sentido*300.);
            O.Rumbo=std::atan2(Andar.Y-Pie.Y,Andar.X-Pie.X);
            O.Mirada=std::atan2(Mirar.Y-Pie.Y,Mirar.X-Pie.X);
            if (!Subida && !Porte && Tiempo>=48. && Tiempo<50.) O.Mirada+=.73*std::fmin(Tiempo-48.,50.-Tiempo);
            if (Espera>0.) Espera-=Dt;
            else O.Intensidad=std::fmin(1.,std::fmax(.25,Falta/22.));
            return O;
        }
    };

    // Itinerario de control del segundo saco desde el punto 5. La línea de marcha pasa por
    // el eje de Barbacana en sentido inverso. Solo se separa para rodear la mula al arrancar
    // y entrar al puesto móvil de Inés en la plaza. No introduce ningún eje cartográfico.
    inline bool PrepararPorte(Guia& Destino,const Guia& Eje,Posicion Pie,Posicion Animal,Posicion Puesto)
    {
        if (Eje.Total()<16000. || Destino.Cantidad!=0) return false;
        Destino.Porte=true;
        const auto A=Eje.Punto(15800.), B=Eje.Punto(15350.);
        const double Rumbo=std::atan2(B.Y-A.Y,B.X-A.X);
        const Posicion Rodeo{Animal.X-130.*std::sin(Rumbo),Animal.Y+130.*std::cos(Rumbo),0.};
        if (!Destino.Incluir(Pie) || !Destino.Incluir(Rodeo) || !Destino.Incluir(B)) return false;
        for (int I=Eje.Cantidad-1; I>=0; --I)
        {
            if (Eje.Abscisas[I]>=15350. || Eje.Abscisas[I]<=2100.) continue;
            if (!Destino.Incluir(Eje.Puntos[I])) return false;
        }
        Puesto.X-=170.;
        return Destino.Incluir(Eje.Punto(2100.)) && Destino.Incluir(Puesto);
    }
}
