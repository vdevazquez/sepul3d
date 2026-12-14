// Las partidas de las tablas son sintéticas. La coordenada 0 es el norte en cm.
// No se invocan rutinas de Unreal ni se accede al directorio de guardados.
#include "Nucleo/Levante.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Fueros.h"
#include "rasante.h"
#include <fstream>
#include <iterator>
#include <iostream>
#include <limits>
#include <array>

using P=SepGeo::Posicion;
using R=SepRescate::Resultado;
#include "activacion.h"
static Rasante::Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}

static void Muestrear(SepGeo::Muestreo& M)
{
    const auto N=Abrir("Content/Datos/Suelo2025.spl"),B=Abrir("Content/Datos/Borde.spl");
    Rasante Control;
    Control.Cargar(N,B);
    double Z=0.,Error=0.;
    const P Centro{0.,0.,0.};
    assert(!M.Medir(Centro,Z));
    SepGeo::Parche Parche;
    assert(SepGeo::LeerBorde(B.data(),B.size(),Control.Ocultas.data(),Control.Ocultas.size(),Parche));
    assert(M.Preparar(Parche));
    assert(SepGeo::Interpolar(N.data(),N.size(),[&](P Q){M.Anotar(Q);},[](int,int,int){}));
    assert(!M.Medir({15250.001,0.,1.},Z));
    assert(!M.Medir({0.,-15250.001,1.},Z));
    assert(!M.Medir({std::numeric_limits<double>::quiet_NaN(),0.,1.},Z));
    int Nodos=0,Pruebas=0;
    auto Comparar=[&](P Q,double Referencia)
    {
        assert(M.Medir(Q,Z));
        Error=std::max(Error,std::abs(Z-Referencia));
        ++Pruebas;
    };
    for(const auto& T:Control.Parches)
    {
        const P Q{(T.A.X+T.B.X+T.C.X)/3.,(T.A.Y+T.B.Y+T.C.Y)/3.,0.};
        Comparar(Q,Control.Leer(Q).Altura);
    }
    for (const auto& Q:Control.Vertices)
    {
        const int I=std::clamp(int((15250.-Q.X)/50.),0,609),J=std::clamp(int((Q.Y+15250.)/50.),0,609);
        if (!Control.Ocultas[I*610+J]) {Comparar(Q,Q.Z);++Nodos;}
    }
    for (int I=0;I<10240;++I)
    {
        const P Q{double(I*8153%30499)-15249.274,double(I*4231%30499)-15249.969,0.};
        Comparar(Q,Control.Leer(Q).Altura);
    }
    std::cout<<"118 OK  Capa inactiva · "<<Nodos<<" nodos sin reemplazo, "<<Control.Parches.size()
             <<" centros de triángulos y 10240 sondas interiores. "<<Pruebas<<" contrastes, error máximo "<<Error*10.<<" mm.\n";
    assert(Nodos>300000 && Error<1.e-6);
}

int main(int argc,char** argv)
{
    using namespace SepLevante;
    std::cout<<std::unitbuf;
    SepGeo::Muestreo M;
    Muestrear(M);
    Activacion(M);
    const auto Cota=[&](P Q){double Z=0.;assert(M.Medir(Q,Z));return Z;};
    std::ifstream F(argc>1 ? argv[1] : "Pruebas/UE/levante.txt");
    int Total=0,Alternas=0,Giros=0,ConRamal=0,Controles=0;
    std::array<int,10> Grupos{};
    std::array<int,8> Planos{};
    double Maxima=0.,Error=0.,ErrorGiro=0.,Centro=1.e9,MargenLibre=1.e9;
    assert(F>>Total);
    for(int I=0;I<Total;++I)
    {
        bool Ramal=false;
        int Modo=0;
        double Giro=0.,Objetivo=0.;
        P A{},B{},X{},Y{};
        F>>Ramal>>Modo>>Giro>>Objetivo>>A.X>>A.Y>>B.X>>B.Y>>X.X>>X.Y>>Y.X>>Y.Y;
        assert(F && Modo>=0 && Modo<10);
        A.Z=Cota(A);B.Z=Cota(B);
        const P Inicio=A,Animal=B;
        const double Original=Giro;
        const bool Mixto=Modo>=4 && Modo<=7;
        const int Plano=Mixto?1:1+I%7;
        ++Grupos[Modo];++Planos[Plano];
        ConRamal+=Ramal;
        assert(Estorba(A,B,Giro,Ramal,Cota));
        assert(Recuperar(A,B,Giro,Ramal,Plano,false,Cota)==R::SinCambio);
        assert(!Dist2(A,Inicio) && !Dist2(B,Animal) && Giro==Original);
        if(Mixto)
        {
            const auto Medir=[&](P& Q,double,bool){ Q.Z=Cota(Q);return true;};
            const auto R1=SepRescate::Recuperar(A,B,true,false,RadioPie,RadioMula,Medir,[](P,P){return true;});
            const auto R2=SepFueros::Recuperar(A,B,Plano,true,false,RadioPie,RadioMula,[](P&,P&){return true;});
            assert((R1==R::Reubicada)==(Modo<6) && (R2==R::Reubicada)==(Modo>=6));
        }
        const auto Estado=Recuperar(A,B,Giro,Ramal,Plano,true,Cota);
        assert(Estado==R::Reubicada);
        const double Dist=std::sqrt(std::max(Dist2(Inicio,A),Dist2(Animal,B)));
        const double Dif=std::sqrt(std::max(Dist2(A,X),Dist2(B,Y)));
        Maxima=std::max(Maxima,Dist);
        Error=std::max(Error,Dif);
        ErrorGiro=std::max(ErrorGiro,std::abs(Objetivo-Giro));
        Giros+=(Original!=Giro);
        if (Dif>.001 || std::abs(Objetivo-Giro)>1.e-8)
        {
            if(++Alternas<8)std::cout<<"   Variante "<<I<<" grupo "<<Modo<<" desplazamiento "<<Dif
                                    <<" cm, giro "<<Objetivo-Giro<<" rad.\n";
        }
        const auto Perfil=SepGeo::Testera({B,Giro},Cota);
        Centro=std::min(Centro,std::sqrt(Dist2(A,B)));
        MargenLibre=std::min(MargenLibre,Perfil.Despeje(A));
        assert(std::sqrt(Dist2(A,B))>=84.5-.0000001);
        if(Ramal)assert(std::sqrt(Dist2(A,B))>=184.-.0000001 && std::sqrt(Dist2(A,B))<=310.+.0000001 &&
                        !ContraFrente(A,B,10.) && !Preexistente(A,B,10.));
        assert(!Estorba(A,B,Giro,Ramal,Cota));
        assert(Recuperar(A,B,Giro,Ramal,8,true,Cota)==R::SinCambio);
        assert(Recuperar(A,B,Giro,Ramal,Plano,true,Cota)==R::SinCambio);
        ++Controles;
    }
    F>>std::ws;
    assert(F.eof() && Total>=15000);
    const int Mixtos=Grupos[4]+Grupos[5]+Grupos[6]+Grupos[7];
    std::cout<<"   Levante · distancia mínima "<<Centro<<" cm, holgura de las tres cápsulas "<<MargenLibre
             <<" cm, desplazamiento máximo "<<Maxima<<" cm. Variantes "<<Alternas<<", diferencias máximas "
             <<Error<<" cm y "<<ErrorGiro<<" rad.\n";
    assert(!Alternas && Error<.001 && MargenLibre>=-.050001);
    for(int K=1;K<=7;++K)assert(Planos[K]>100);
    if(argc==1) for(auto N:Grupos)assert(N>0);
    std::cout<<"119 OK  Levante · planos 1 a 7, "<<Total<<" rescates sobre la rasante real de ensayo. "
             <<ConRamal<<" con ramal, "<<Giros<<" giros y "<<Mixtos<<" ajustes dobles. "<<Grupos[8]<<" y "<<Grupos[9]<<" tangencias en ambos extremos. "
             <<Controles<<" controles de referencia y segundas lecturas sin desplazamiento.\n";
}
