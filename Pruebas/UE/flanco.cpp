// Contrasta la separación a los muros reales de SPL1 y la propuesta web.
#include "rasante.h"
#include "linderos.h"
#include <iostream>

static Rasante::Datos LeerBinario(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}
int main()
{
    using namespace SepGeo;
    Linderos Muros;
    CargarLinderos(Muros);
    Rasante Terreno;
    Terreno.Cargar(LeerBinario("Content/Datos/Suelo2025.spl"),LeerBinario("Content/Datos/Borde.spl"));
    const auto Altura=[&](Posicion Q){return Terreno.Leer(Q).Altura;};
    std::ifstream F("Pruebas/UE/flanco.txt");
    int Total=0,Inversiones=0,Laterales=0,Retenidos=0,Discrepancias=0;
    double ErrorP=0.,ErrorG=0.,ErrorD=0.;
    F>>Total;
    assert(Total>=1024);
    const auto LeerPunto=[&]()
    {
        double X=0.,Y=0.;
        F>>X>>Y;
        return Unreal(X,Y,0.);
    };
    const auto Dist=[](Posicion A,Posicion B){return std::hypot(A.X-B.X,A.Y-B.Y);};
    for (int I=0;I<Total;++I)
    {
        const auto M=LeerPunto(),P=LeerPunto();
        double Giro=0.,Delta=0.,Paso=0.,Cambio=0.,Dt=0.,Fin=0.,Inicial=0.,Final=0.;
        F>>Giro>>Delta>>Paso>>Cambio>>Dt;
        const auto Meta=LeerPunto(),Salida=LeerPunto();
        F>>Fin>>Inicial>>Final;
        assert(F);
        const MarchaAnimal A{M,Giro};
        const auto D=Muros.Orientar(A,Delta,Paso,true,Altura);
        assert(std::abs(Cambio-D)<1.e-8);
        if (D*Delta<0) ++Inversiones;
        const auto Libre=[&](Posicion Q)
        {
            // El juego decide las colisiones de personajes aparte. En esta
            // tabla la candidata tiene paso en planta y 10 cm para la cuerda.
            return !Muros.Cerca(Q,57.,true,Altura);
        };
        const auto H=Muros.AdmitirGiro(A,{Meta,Giro+D},P,Dt,true,Altura,Libre);
        const auto V=Testera(A,Altura),W=Testera(H,Altura);
        const double Antes=std::min(24.,Muros.Espacio(V,true,Altura,24.).Holgura);
        const double Despues=std::min(24.,Muros.Espacio(W,true,Altura,24.).Holgura);
        if (std::abs(H.Giro-Giro-D)>1.e-8) ++Retenidos;
        else if (Dist(H.Centro,Meta)>.0001) ++Laterales;
        assert(Despues>=std::min(0.,Antes)-1.e-8);
        assert(W.Despeje(P)>=std::min(V.Despeje(P),.01)-1.e-8);
        ErrorD=std::max({ErrorD,std::abs(Antes-Inicial*100.),std::abs(Despues-Final*100.)});
        ErrorG=std::max(ErrorG,std::abs(H.Giro-Fin));
        ErrorP=std::max(ErrorP,Dist(H.Centro,Salida));
        if (Dist(H.Centro,Salida)>.02 || std::abs(H.Giro-Fin)>.001)
        {
            if (++Discrepancias<5) std::cerr<<"Caso "<<I<<", posición "<<Dist(H.Centro,Salida)
                <<", giro "<<H.Giro-Fin<<", distancia inicial "<<Antes<<" frente a "<<Inicial*100.<<'\n';
        }
    }
    F>>std::ws;
    assert(F.eof());
    std::cout<<"114 OK  Giro físico en plano · "<<Total<<" propuestas, "<<Inversiones<<" inversiones, "
             <<Laterales<<" pasos laterales, "<<Retenidos<<" giros acotados. Desvío máximo de apoyo "<<ErrorP*10
             <<" mm, rumbo "<<ErrorG<<" rad y distancia "<<ErrorD*10<<" mm."<<std::endl;
    assert(Inversiones>20 && Laterales>2 && Retenidos>20 && !Discrepancias);
    assert(ErrorP<.02 && ErrorD<.025 && ErrorG<.001);
}
