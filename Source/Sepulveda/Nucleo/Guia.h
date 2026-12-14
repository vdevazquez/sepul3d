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
    inline Posicion ObjetivoCuesta(Posicion Centro,double Estacion)
    {
        // Maniobra junto a la bajante del Teatro, sin desplazar el eje ni la cápsula.
        const double Lateral=20.*std::fmin(1.,std::fmax(0.,(600.-Estacion)/300.));
        Centro.X-=.9163*Lateral;
        Centro.Y-=.4004*Lateral;
        return Centro;
    }
    struct Guia
    {
        std::array<Posicion,128> Puntos{};
        std::array<double,128> Abscisas{};
        int Cantidad=0, LadoAnimal=0;
        bool Subida=false, Regreso=false, Porte=false, DesdeMuseo=false;
        int Cruce=0; // 1 hacia el Museo, -1 hacia la plaza, 0 para las rutas largas.
        double PK() const
        {
            if (DesdeMuseo || Cruce<0) return 18150.-Estacion;
            return Cruce>0?15400.+Estacion:Estacion;
        }
        double PrimerUmbral=-1.,SegundoUmbral=-1.;
        bool MarcarPuerta(Posicion Entrada,Posicion Salida)
        {
            for (int I=1;I<Cantidad;++I)
            {
                const auto A=Puntos[I-1],B=Puntos[I];
                if (std::hypot(A.X-Entrada.X,A.Y-Entrada.Y)>.5 || std::hypot(B.X-Salida.X,B.Y-Salida.Y)>.5) continue;
                PrimerUmbral=Abscisas[I-1];
                SegundoUmbral=Abscisas[I];
                return true;
            }
            return false;
        }
        double Influencia() const
        {
            if (PrimerUmbral<0.) return 0.;
            const auto Fundir=[](double A)
            {
                const double U=std::fmin(1.,std::fmax(0.,A));
                return U*U*(3.-2.*U);
            };
            return Fundir((Estacion-PrimerUmbral+750.)/550.)*Fundir((SegundoUmbral+750.-Estacion)/550.);
        }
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
            const double Tolerancia=Subida && Regreso ? 26. : 16.;
            if (Falta<=11. && Desvio<=Tolerancia) {
                if (!Subida || Regreso) { Resultado=ResultadoRuta::Meta; return O; }
                Regreso=true;
                Espera=.9;
                Falta=Estacion;
            }
            const double Sentido=Regreso ? -1. : 1.;
            auto Andar=Punto(Estacion+Sentido*44.);
            if (Subida) Andar=ObjetivoCuesta(Andar,Estacion);
            const auto Mirar=Punto(Estacion+Sentido*300.);
            O.Rumbo=std::atan2(Andar.Y-Pie.Y,Andar.X-Pie.X);
            O.Mirada=std::atan2(Mirar.Y-Pie.Y,Mirar.X-Pie.X);
            const double Peso=Influencia();
            if (Peso>0.)
            {
                // Se toma como referencia lo ya recorrido para mantener la
                // cámara entre las jambas sin girar el cuerpo ni cambiar el eje.
                const auto Tras=Punto(Estacion-(Porte?450.:365.));
                const double Giro=std::atan2(Pie.Y-Tras.Y,Pie.X-Tras.X)-O.Mirada;
                O.Mirada+=Peso*std::atan2(std::sin(Giro),std::cos(Giro));
            }
            if (Subida && Regreso && Estacion<500.)
            {
                const auto A=Punto(600.), B=Punto(0.);
                // Mira hacia la calle del Conde, 4,10 m antes de la unión de 292662908 con el pie.
                constexpr auto Calle=Unreal(17.59,-9.37,0.);
                const double Escala=410./std::hypot(Calle.X-B.X,Calle.Y-B.Y);
                const double Meta=std::atan2(B.Y-Pie.Y+(Calle.Y-B.Y)*Escala,
                                             B.X-Pie.X+(Calle.X-B.X)*Escala);
                const double Base=std::atan2(B.Y-A.Y,B.X-A.X);
                const double Delta=std::atan2(std::sin(Meta-Base),std::cos(Meta-Base));
                const double U=std::fmin(1.,std::fmax(0.,(500.-Estacion)/430.));
                O.Mirada=Base+std::fmin(.41,std::fmax(0.,Delta))*U*U*(3.-2.*U);
            }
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

    // Los cruces cortos dejan el estado de misión intacto en una copia de P5.
    inline bool PrepararCruce(Guia& Destino,const Guia& Eje,Posicion& Pie,Posicion& Animal,
                              double& Rumbo,int Sentido)
    {
        if ((Sentido!=1 && Sentido!=-1) || Eje.Total()<18340. || Eje.PrimerUmbral<0. || Destino.Cantidad!=0) return false;
        const double Inicio=Sentido>0?15400.:18150.,Fin=Sentido>0?18200.:15400.;
        Pie=Eje.Punto(Inicio);
        // La pendiente descendente adelanta la cabeza. A 1,80 m la testera
        // ocuparía 5,35 cm del disco inicial antes del primer paso de vuelta.
        Animal=Eje.Punto(Inicio+(Sentido>0?-180.:190.));
        const auto Delante=Eje.Punto(Inicio+Sentido*200.);
        Rumbo=std::atan2(Delante.Y-Pie.Y,Delante.X-Pie.X);
        Destino.Porte=true;
        Destino.Cruce=Sentido;
        if (!Destino.Incluir(Pie)) return false;
        for (int I=Sentido>0?0:Eje.Cantidad-1;I>=0 && I<Eje.Cantidad;I+=Sentido)
        {
            const double M=Eje.Abscisas[I];
            if (Sentido*(M-Inicio)<=0. || Sentido*(Fin-M)<=0.) continue;
            if (!Destino.Incluir(Eje.Puntos[I])) return false;
        }
        const auto A=Eje.Punto(Eje.PrimerUmbral),B=Eje.Punto(Eje.SegundoUmbral);
        return Destino.Incluir(Eje.Punto(Fin)) && Destino.MarcarPuerta(Sentido>0?A:B,Sentido>0?B:A);
    }

    // Variante de laboratorio. Modifica solo la posición inicial de la copia
    // temporal del punto 5. El depósito queda del lado de la plaza.
    inline bool PrepararRetorno(Guia& Destino,const Guia& Eje,Posicion& Pie,Posicion& Animal,
                                double& Rumbo,Posicion Puesto)
    {
        if (Eje.Total()<18340. || Eje.PrimerUmbral<0. || Destino.Cantidad!=0) return false;
        Pie=Eje.Punto(18150.);
        Animal=Eje.Punto(18340.);
        Rumbo=std::atan2(Pie.Y-Animal.Y,Pie.X-Animal.X);
        Destino.Porte=true;
        Destino.DesdeMuseo=true;
        if (!Destino.Incluir(Pie)) return false;
        for (int I=Eje.Cantidad-1;I>=0;--I)
        {
            if (Eje.Abscisas[I]>=18150. || Eje.Abscisas[I]<=2100.) continue;
            if (!Destino.Incluir(Eje.Puntos[I])) return false;
        }
        Puesto.X-=170.;
        return Destino.Incluir(Eje.Punto(2100.)) && Destino.Incluir(Puesto) &&
            Destino.MarcarPuerta(Eje.Punto(Eje.SegundoUmbral),Eje.Punto(Eje.PrimerUmbral));
    }
}
