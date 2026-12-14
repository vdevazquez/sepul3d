#pragma once
#include "Animacion.h"
#include <algorithm>

// Fila del puesto de Inés. Siete siluetas propias entre las claves 25 y 31.
// Las desviaciones están en radianes respecto a la persona anterior.
// Distancias en centímetros en el sistema norte, este, arriba.
namespace SepEspera
{
    using P=SepGeo::Posicion;
    inline constexpr int Primero=25,Total=7;
    struct Vecino
    {
        double Desvio;
        unsigned Zapato[2];
        P Puesto;
        double Orientacion;
    };
    inline constexpr Vecino Figuras[Total]={
        {.19,  {9,12},{-3740.,2565.,0.},76.92370913290742},
        {.78,  {8,10},{-3779.,2483.,0.},109.25449163978685},
        {-.39, {8,10},{-3818.,2401.,0.},42.218429609480516},
        {.42,  {8,11},{-3857.,2319.,0.},88.6280110150772},
        {-.51, {8,11},{-3896.,2237.,0.},35.34293606791064},
        {1.014,{8,10},{-3935.,2155.,0.},122.66170404584811},
        {-.17, {8,11},{-3974.,2073.,0.},54.82350110235904}
    };
    constexpr double Grados=57.295779513082320876;
    inline double Mirar(int I,P Actual,P Frente)
    {
        return Grados*(std::atan2(Frente.Y-Actual.Y,Frente.X-Actual.X)+Figuras[I].Desvio);
    }
    inline P Posicionar(P Origen,double Yaw,P Pie)
    {
        const double C=std::cos(Yaw/Grados),S=std::sin(Yaw/Grados);
        return {Origen.X+C*Pie.X-S*Pie.Y,Origen.Y+S*Pie.X+C*Pie.Y,Origen.Z};
    }

    // Las botas del GLB ya tienen la inclinación de su lugar al alba. Tras un
    // desvío de la cola hay que aplicar solo la diferencia entre ambos suelos.
    // La aproximación afín emplea cinco sondas por bota y se reutiliza en reposo.
    struct Calce
    {
        double Alto=0.,X=0.,Y=0.;
        P Centro{};
        double Elevar(P Punto) const
        {
            return Alto+X*(Punto.X-Centro.X)+Y*(Punto.Y-Centro.Y);
        }
    };
    template<typename F,typename G>
    Calce Alinear(P Pie,int I,P Pos,double Rumbo,F Referencia,G Piso)
    {
        const auto& Perfil=Figuras[I];
        auto Inicial=Perfil.Puesto;
        Inicial.Z=Referencia(Inicial);
        const auto Diferencia=[&](double X,double Y)
        {
            const P Q{Pie.X+X,Pie.Y+Y,0.};
            const auto Antes=Posicionar(Inicial,Perfil.Orientacion,Q);
            const auto Ahora=Posicionar(Pos,Rumbo,Q);
            return (Piso(Ahora)-Pos.Z)-(Referencia(Antes)-Inicial.Z);
        };
        return {std::clamp(Diferencia(0.,0.),-15.,15.),
                std::clamp((Diferencia(9.,0.)-Diferencia(-9.,0.))/18.,-.3,.3),
                std::clamp((Diferencia(0.,4.)-Diferencia(0.,-4.))/8.,-.3,.3),Pie};
    }

    // Mantener la fase aunque una figura salga del encuadre. Se interpolan
    // las diez poses por segundo. La cola no activa audio de pasos.
    struct Reloj
    {
        double Tiempo=0.,Acumulado=0.;
        bool Pulso(double Dt,double Distancia,bool Mostrar,bool Reubicar)
        {
            Tiempo=std::fmod(Tiempo+std::max(0.,Dt),12.);
            Acumulado+=std::max(0.,Dt);
            if (!Mostrar) return false;
            const double Hz=Distancia<800.?30.:Distancia<1800.?15.:Distancia<3350.?6.:0.;
            if (!Reubicar && (Hz<=0. || Acumulado*Hz<1.-1.e-7)) return false;
            Acumulado=Hz>0.?std::fmod(Acumulado+1.e-9,1./Hz):0.;
            return true;
        }
    };
}
