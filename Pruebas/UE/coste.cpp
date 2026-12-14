// Costes de funciones aisladas y geometría potencial en campo de visión. Sin UE ni dispositivo gráfico.
#include "Nucleo/Animacion.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Caliza.h"
#include "rasante.h"
#include "Nucleo/Relieve.h"
#include "Nucleo/Medicion.h"
#include <cassert>
#include <chrono>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <vector>
#include <array>
#if defined(__linux__)
#include <sys/resource.h>
#endif

using V=SepGeo::Posicion;
using Datos=std::vector<std::uint8_t>;
using Reloj=std::chrono::steady_clock;
static Datos Archivo(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}

struct Cubo {
    V Menor{1.e9,1.e9,1.e9},Mayor{-1.e9,-1.e9,-1.e9};
    std::size_t Triangulos=0;
    void Anadir(V P)
    {
        Menor={std::min(Menor.X,P.X),std::min(Menor.Y,P.Y),std::min(Menor.Z,P.Z)};
        Mayor={std::max(Mayor.X,P.X),std::max(Mayor.Y,P.Y),std::max(Mayor.Z,P.Z)};
    }
};
static V Sumar(V A,V B,double K=1.){return {A.X+K*B.X,A.Y+K*B.Y,A.Z+K*B.Z};}
static double Punto(V A,V B){return A.X*B.X+A.Y*B.Y+A.Z*B.Z;}
static bool Fuera(const Cubo& C,V Ojo,V Plano)
{
    const V Extremo{Plano.X>=0 ? C.Mayor.X:C.Menor.X,
                    Plano.Y>=0 ? C.Mayor.Y:C.Menor.Y,
                    Plano.Z>=0 ? C.Mayor.Z:C.Menor.Z};
    return Punto(Extremo,Plano)<Punto(Ojo,Plano);
}
static double MediaPorcentaje(const std::vector<Cubo>& Sectores,const SepGeo::Guia& Eje,
                              const Rasante& Suelo,int Sentido)
{
    const double Vertical=std::tan(28.*3.141592653589793/180.);
    const double Horizontal=Vertical*16./9.;
    const double Inclinacion=12.9*3.141592653589793/180.;
    double Suma=0.;
    std::size_t Numero=0;
    std::size_t Tri=0;
    for (const auto& C:Sectores) Tri+=C.Triangulos;
    for (double D=0.; D<Eje.Total(); D+=50.)
    {
        const double Abscisa=Sentido>0 ? D : Eje.Total()-D;
        const auto P=Eje.Punto(Abscisa),Q=Eje.Punto(Abscisa+300.*Sentido);
        const double Rumbo=std::atan2(Q.Y-P.Y,Q.X-P.X);
        const V X{std::cos(Rumbo)*std::cos(Inclinacion),std::sin(Rumbo)*std::cos(Inclinacion),-std::sin(Inclinacion)};
        const V Y{-std::sin(Rumbo),std::cos(Rumbo),0};
        const V Z{std::cos(Rumbo)*std::sin(Inclinacion),std::sin(Rumbo)*std::sin(Inclinacion),std::cos(Inclinacion)};
        const V Ojo=Sumar(Sumar({P.X,P.Y,Suelo.Leer(P).Altura+151.},X,-365.),Y,26.);
        const V Laterales[]={Sumar(Y,X,Horizontal),Sumar({-Y.X,-Y.Y,-Y.Z},X,Horizontal),
                              Sumar(Z,X,Vertical),Sumar({-Z.X,-Z.Y,-Z.Z},X,Vertical)};
        std::size_t Dentro=0;
        for (const auto& C:Sectores)
        {
            bool Visible=true;
            for (V Plano:Laterales) if (Fuera(C,Ojo,Plano)) { Visible=false; break; }
            if (Visible) Dentro+=C.Triangulos;
        }
        Suma+=100.*double(Dentro)/double(Tri);
        ++Numero;
    }
    return Suma/double(Numero);
}
template<typename F> static double Medir(const char* Nombre,int Pasadas,F Operacion)
{
    double Testigo=Operacion(0);
    std::vector<double> Intervalos;
#if defined(__linux__)
    std::vector<double> Trabajo;
#endif
    for (int I=1; I<=Pasadas; ++I)
    {
#if defined(__linux__)
        const auto Primero=std::clock();
#endif
        const auto Antes=Reloj::now();
        Testigo+=Operacion(I);
        const auto Despues=Reloj::now();
#if defined(__linux__)
        const auto Fin=std::clock();
        assert(Fin>=Primero && Primero>=0);
        Trabajo.push_back(1000.*double(Fin-Primero)/CLOCKS_PER_SEC);
#endif
        Intervalos.push_back(std::chrono::duration<double,std::milli>(Despues-Antes).count());
    }
    const auto R=SepMedir::Resumir(Intervalos.data(),Intervalos.size());
    std::cout<<Nombre<<" · "<<Pasadas<<" iteraciones · mediana "<<R.Mediana<<" ms · p95 "<<R.P95<<" ms · p99 "<<R.P99<<" ms\n";
#if defined(__linux__)
    const auto CPU=SepMedir::Resumir(Trabajo.data(),Trabajo.size());
    std::cout<<"   CPU del proceso · mediana "<<CPU.Mediana<<" ms · p95 "<<CPU.P95<<" ms · p99 "<<CPU.P99<<" ms\n";
#endif
    return Testigo;
}

int main()
{
    std::cout<<std::fixed<<std::setprecision(4);
    std::cout<<"Prueba C++20 en un hilo de CPU, lecturas sobre datos residentes. Se omite la primera iteración.\n";
    std::cout<<"Sin creación de componentes, Chaos, copia a GPU ni renderizado. Rendimiento de UE y FPS sin medir.\n";
    const auto Vistas=Archivo("Content/Datos/Ensayos.spl"),Cuerpos=Archivo("Content/Datos/Figuras.spl"),
               Mov=Archivo("Content/Datos/Movimientos.spl"),Lidar=Archivo("Content/Datos/Suelo2025.spl");
    Rasante Suelo;
    Suelo.Cargar(Lidar,Archivo("Content/Datos/Borde.spl"));
    std::vector<Cubo> Sectores;
    std::vector<SepGeo::Visual> Especiales;
    std::vector<SepGeo::Visual> Modelos;
    std::vector<SepGeo::Ciclo> Ciclos;
    Cubo Conjunto;
    assert(SepGeo::LeerEnsayo(Vistas.data(),Vistas.size(),[&](const SepGeo::Visual& M){
        Cubo Caja;
        for (std::uint32_t I=0; I<M.N; ++I) Caja.Anadir(M.Vertice(I).P);
        Caja.Triangulos=M.Tri;
        Sectores.push_back(Caja);
        if (M.Caliza() || M.Muro() || M.FirmeConMapa()) Especiales.push_back(M);
        Conjunto.Triangulos+=M.Tri;
        Conjunto.Anadir(Caja.Menor);
        Conjunto.Anadir(Caja.Mayor);
    }));
    assert(SepGeo::LeerEnsayo(Cuerpos.data(),Cuerpos.size(),[&](const SepGeo::Visual& M){Modelos.push_back(M);},true));
    assert(SepGeo::LeerCiclos(Mov.data(),Mov.size(),[&](const SepGeo::Ciclo& C){Ciclos.push_back(C);}));
    std::cout<<Sectores.size()<<" primitivas VIS1 · "<<Conjunto.Triangulos<<" triángulos · "<<Vistas.size()<<" bytes.\n";
    double Control=Medir("Validación del archivo VIS1",25,[&](int){
        double N=0;
        assert(SepGeo::LeerEnsayo(Vistas.data(),Vistas.size(),[&](const SepGeo::Visual& M){N+=M.N;}));
        return N;
    });
    Control+=Medir("Base tangente y canales UV de la piedra y del pavimento",40,[&](int){
        double Suma=0.;
        for (const auto& M:Especiales)
        {
            const double Periodo=M.Caliza()?SepCaliza::Periodo:1.;
            std::vector<SepCaliza::Derivadas> Base(M.N);
            assert(SepCaliza::Tangentes(M,Base.data(),Base.size(),[&](std::uint32_t I,V U,bool Invertir,bool Plano)
            {
                const auto Q=M.Vertice(I);
                const auto EjeU=SepCaliza::Desdoblar(float(Q.U/Periodo),M.Atlas());
                const auto EjeV=SepCaliza::Desdoblar(float(Q.V/Periodo),M.Atlas());
                Suma+=U.X+U.Y+U.Z+Invertir+Plano+EjeU.Grueso+EjeV.Grueso+EjeU.Fino+EjeV.Fino;
            }));
        }
        return Suma;
    });
    Control+=Medir("Interpolación de cinco marchas y siete esperas con transformación de posiciones y normales",900,[&](int I){
        double Suma=0.;
        for (const auto& C : Ciclos)
        {
            const auto& M=Modelos.at(C.Modelo);
            const float Fase=float(I)/(60.f*C.Duracion);
            for (std::uint32_t J=0; J<C.Partes; ++J)
            {
                const auto T=C.Pose(J,Fase,1.f);
                const auto Fin=C.Inicio(J)+C.Cantidad(J);
                for (auto K=C.Inicio(J); K<Fin; ++K)
                {
                    const auto P=M.Vertice(K);
                    const auto Q=T.Aplicar(P.P.X,P.P.Y,P.P.Z,true);
                    const auto N=T.Aplicar(P.Normal.X,P.Normal.Y,P.Normal.Z,false);
                    Suma+=Punto(Q,N)/std::sqrt(std::max(.000001,Punto(N,N)));
                }
            }
        }
        return Suma;
    });
    assert(std::isfinite(Control));
    std::cout<<"Suma de control "<<Control<<".\n";
    std::cout<<"Estimación geométrica sobre VIS1 con todas las capas visibles. Porcentaje de triángulos en cajas que tocan el campo visual.\n";
    std::cout<<"Muestras cada 0,5 m en la rasante con los ajustes de terreno. Cámara de control a 3,65 m, inclinación de 12,9 grados, campo vertical 56 grados y relación 16/9.\n";
    std::cout<<"Sin oclusión, maniobras, objetos móviles ni acortamiento del brazo. No se estiman milisegundos de GPU con esta prueba.\n";
    std::ifstream F("Pruebas/UE/guia.txt");
    for (int N=0; N<2; ++N)
    {
        SepGeo::Guia G;
        int Cantidad=0;
        assert(F>>Cantidad);
        for (int I=0; I<Cantidad; ++I)
        {
            double E=0,Y=0;
            assert(F>>E>>Y);
            assert(G.Incluir(SepGeo::Unreal(E,Y,0)));
        }
        for (int Dir:{1,-1})
        {
            if (N==0 && Dir<0) continue;
            const auto A=MediaPorcentaje({Conjunto},G,Suelo,Dir);
            const auto B=MediaPorcentaje(Sectores,G,Suelo,Dir);
            assert(B<=A && B>0.);
            std::cout<<(N==0?"Trigo al Museo":Dir>0?"Subida":"Bajada")<<" · caja única "<<A<<" % · cajas por sección "<<B<<" %\n";
        }
    }
#if defined(__linux__)
    struct rusage Uso{};
    if (getrusage(RUSAGE_SELF,&Uso)==0)
        std::cout<<"Máximo residente del proceso de prueba "<<double(Uso.ru_maxrss)/1024.<<" MiB.\n";
#endif
}
