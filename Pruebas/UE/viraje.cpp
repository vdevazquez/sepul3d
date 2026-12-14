#include "Nucleo/Viraje.h"
#include <iostream>
#include <iomanip>

// Ejecutar con viraje.mjs. Entradas y controles intermedios se intercambian
// en memoria. No hace falta cargar Unreal ni distribuir tablas de posiciones.
int main()
{
    using namespace SepViraje;
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    Limites C;
    if (!(std::cin>>C.Acelerar>>C.Frenar>>C.Correr>>C.Giro>>C.AcelerarGiro)) return 1;
    if (C.Acelerar<=0.||C.Frenar<=0.||C.Correr<=0.||C.AcelerarGiro<=0.||C.Giro<=0.) return 2;
    const auto Muestra=DesdeUnreal(140.,-280.);
    const auto Centro=HaciaUnreal(Muestra);
    if (std::abs(Muestra.E+2.8)>1.e-12 || std::abs(Muestra.N-1.4)>1.e-12 ||
        std::hypot(Centro.X-140.,Centro.Y+280.)>1.e-10) return 3;
    Mando M;
    Vector Inercia;
    double Cuerpo=0.;
    std::cout << std::setprecision(17);
    char Instruccion;
    int N=0,Series=0;
    double ErrorMax=0.;
    while (std::cin>>Instruccion)
    {
        if (Instruccion=='F')
        {
            int Filas,Casos;
            if (!(std::cin>>Filas>>Casos) || N!=Filas || Series!=Casos || N<19293) return 7;
            std::cout<<"149 OK  Viraje · "<<Series<<" series y "<<N<<" pasos. Error absoluto máximo C++ frente a Three.js "<<std::scientific<<std::setprecision(3)<<ErrorMax<<".\n";
            return 0;
        }
        if (Instruccion=='R')
        {
            if (!(std::cin>>Cuerpo>>Inercia.E>>Inercia.N)) return 4;
            ++Series;
            M={};
            M.Velocidad=Inercia;
            continue;
        }
        if (Instruccion!='P') return 5;
        double Dt;
        Orden Peticion;
        Vector Aceptada;
        if (!(std::cin>>Dt>>Peticion.Rumbo>>Peticion.Meta>>Aceptada.E>>Aceptada.N)) return 6;
        const auto V=HaciaUnreal(Inercia);
        const auto Propuesta=M.Proponer(DesdeUnreal(V.X,V.Y),Cuerpo,Peticion,Dt,C);
        const auto Medida=HaciaUnreal(Aceptada);
        Inercia=M.Aceptar(Propuesta,DesdeUnreal(Medida.X,Medida.Y),Cuerpo,Peticion,Dt,C);
        for (const double Calculado:{Propuesta.E,Propuesta.N,Cuerpo,Inercia.E,Inercia.N,M.Giro,M.Aceleracion.E,M.Aceleracion.N,M.Rozamiento})
        {
            double Referencia;
            if (!(std::cin>>Referencia)) return 8;
            const double Error=std::abs(Calculado-Referencia);
            if (!(Error<1.e-7))
            {
                std::cerr<<"Paso "<<N<<", serie "<<Series<<". C++ "<<Calculado<<" · Three.js "<<Referencia<<'\n';
                return 9;
            }
            ErrorMax=std::max(ErrorMax,Error);
        }
        ++N;
    }
    return 10;
}
