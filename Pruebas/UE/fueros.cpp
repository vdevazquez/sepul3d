// Contraste del rescate portable de Los Fueros. La referencia se obtiene con
// adaptarPlano() y los puntos del perfil de la calle, en centímetros NEU.
#include "rasante.h"
#include "Nucleo/Fueros.h"
#include <fstream>
#include <iterator>
#include <iostream>
#include <string>

static Rasante::Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}

int main()
{
    using namespace SepFueros;
    Rasante Suelo;
    Suelo.Cargar(Abrir("Content/Datos/Suelo2025.spl"),Abrir("Content/Datos/Borde.spl"));
    int Historicas=0;
    int N=0,Ajustes=0,Atadas=0,Hilos=0,Diferencias=0,Fallos=0,Repetidas=0;
    double Maximo=0.,Desfase=0.,Salto=0.;
    constexpr double RE=27.5,RM=57.;
    std::ifstream F("Pruebas/UE/fueros.txt");
    assert(F);
    std::string Tipo;
    bool Lab,Ramal,Hilo,Correccion;
    P A,B,U,V;
    const auto Aceptar=[](P&,P&){return true;};
    while (F>>Tipo>>Lab>>Ramal>>Hilo>>Correccion)
    {
        assert(F>>A.X>>A.Y>>A.Z>>B.X>>B.Y>>B.Z>>U.X>>U.Y>>U.Z>>V.X>>V.Y>>V.Z);
        ++N;
        const P X=A,Y=B;
        if (Lab) for (const auto& Actual:{X,Y})
        {
            if (!Cerca(Actual,90.)) continue;
            const P Previa{Actual.X,Actual.Y,CotaAnterior(Actual)};
            if (std::abs(Previa.Z-Actual.Z)<=200.) continue;
            assert(ApoyoAnterior(Previa,Actual,5,true));
            assert(!ApoyoAnterior(Previa,Actual,PrimerPretil,true));
            assert(!ApoyoAnterior(Previa,Actual,Plano,true));
            assert(!ApoyoAnterior(Previa,Actual,5,false));
            assert(!ApoyoAnterior({Previa.X,Previa.Y,Previa.Z+6.},Actual,5,true));
            ++Historicas;
        }
        auto R=Recuperar(A,B,1+N%5,Lab,Ramal,RE,RM,Aceptar);
        if (R==Resultado::Imposible || (R==Resultado::Reubicada)!=Correccion)
        {
            if (++Fallos<6) std::cout<<"Diferencia en "<<Tipo<<" · "<<N<<" esperaba "<<Correccion<<" y recibió "<<int(R)<<"\n";
            continue;
        }
        const double Error=std::sqrt(std::max(Dist2(A,U),Dist2(B,V)));
        if (Error>.0001)
        {
            if (++Diferencias<6)std::cout<<"Candidata distinta "<<Tipo<<" · "<<N<<" por "<<Error<<" cm.\n";
        }
        Maximo=std::max(Maximo,Error);
        if (R==Resultado::Reubicada)
        {
            ++Ajustes;
            Hilos+=Hilo;
            Atadas+=Ramal;
            assert(Lab && !Necesita(A,B,Ramal,RE,RM));
            if (Ramal) assert(RamalLibre(A,B) && Dist2(A,B)>=184.*184. && Dist2(A,B)<=310.*310.);
            const auto Validar=[&](P AntesDe,P Ahora)
            {
                const double D=std::sqrt(Dist2(AntesDe,Ahora));
                if (D==0.) return;
                assert(D<=380. && SinCasas(AntesDe,Ahora,4.5));
                Salto=std::max(Salto,D);
                Desfase=std::max(Desfase,std::abs(Suelo.Leer(Ahora).Altura-Ahora.Z));
            };
            Validar(X,A);
            Validar(Y,B);
            P C=X,D=Y;
            assert(Recuperar(C,D,5,true,Ramal,RE,RM,[](P&,P&){return false;})==Resultado::Imposible);
            assert(Dist2(C,X)==0. && Dist2(D,Y)==0.);
            assert(Recuperar(C,D,Plano,true,Ramal,RE,RM,Aceptar)==Resultado::Imposible);
        }
        const P T=A,W=B;
        assert(Recuperar(A,B,Plano,Lab,Ramal,RE,RM,Aceptar)==Resultado::SinCambio);
        assert(Dist2(T,A)==0. && Dist2(W,B)==0.);
        ++Repetidas;
    }
    assert(F.eof() && N>3800 && Atadas>850 && Hilos>130);
    std::cout<<"102 OK  Los Fueros · "<<N<<" partidas, "<<Ajustes<<" rescates, "<<Atadas<<" con ramal y "
             <<Hilos<<" en plena llegada. "<<Repetidas<<" reaperturas sin desplazar de nuevo. Máximo "<<Salto*.01<<" m.\n";
    std::cout<<"103 OK  Apoyos del pretil · mayor diferencia XY con el prototipo "<<Maximo*10.
             <<" mm. Desnivel máximo respecto a BOR1 "<<Desfase*10.<<" mm. Ajustes distintos "<<Diferencias<<" y fallos "<<Fallos<<".\n";
    assert(Fallos==0 && Diferencias==0 && Desfase<.012 && Historicas==7);
    std::cout<<"   "<<Historicas<<" cotas históricas con una diferencia superior a 2 m comprobadas en el plano de origen.\n";
}
