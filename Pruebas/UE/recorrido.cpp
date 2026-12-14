// Simulador de control planar con los mismos ejes, seguimiento y ramal que los adaptadores UE.
// Comprueba holguras, tiempos y normal del terreno en el centro de los apoyos. No ejecuta Chaos.
#include "Nucleo/Guia.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Llegada.h"
#include "Nucleo/Puntos.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <iterator>
#include <vector>
#include <map>
#include <utility>
#include <string>

using P=SepGeo::Posicion;
using V=std::vector<std::uint8_t>;

static V Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return V(std::istreambuf_iterator<char>(F),{});
}

static double Dist(P A,P B)
{
    return std::hypot(A.X-B.X,A.Y-B.Y);
}

static P Mover(P A,double X,double Y,double Dt)
{
    return {A.X+X*Dt,A.Y+Y*Dt,0.};
}

struct Tramo
{
    std::string Nombre;
    char Tipo=' ';
    P A{},B{};
    double R=0.;
    double Distancia(P C) const
    {
        const double X=B.X-A.X,Y=B.Y-A.Y,H=C.X-A.X,K=C.Y-A.Y;
        const double T=std::clamp((X*H+Y*K)/std::max(.000001,X*X+Y*Y),0.,1.);
        return std::hypot(H-X*T,K-Y*T)-R;
    }
};

struct Planta
{
    struct Lectura
    {
        double Margen=1.e6;
        std::string Id;
        bool Escalera=false;
    };
    std::vector<Tramo> Lista;
    std::map<std::pair<int,int>,std::vector<std::size_t>> Celdas;
    V Suelo;
    P Ines{};
    static int Celda(double X){return int(std::floor(X/600.));}
    void Leer()
    {
        Tramo T;
        while (std::cin>>T.Nombre>>T.Tipo>>T.A.X>>T.A.Y>>T.B.X>>T.B.Y>>T.R)
        {
            if (T.Nombre=="ines") Ines=T.A;
            const double M=480.+T.R;
            for (int I=Celda(std::min(T.A.X,T.B.X)-M); I<=Celda(std::max(T.A.X,T.B.X)+M); ++I)
            for (int J=Celda(std::min(T.A.Y,T.B.Y)-M); J<=Celda(std::max(T.A.Y,T.B.Y)+M); ++J)
                Celdas[{I,J}].push_back(Lista.size());
            Lista.push_back(T);
        }
        assert(std::cin.eof() && Lista.size()>5000 && Ines.Y>2000.);
        Suelo=Abrir("Content/Datos/Suelo2025.spl");
        assert(Suelo.size()==8+611*611*4);
    }
    const std::vector<std::size_t>& Cerca(P Pie) const
    {
        return Celdas.at({Celda(Pie.X),Celda(Pie.Y)});
    }
    Lectura Leer(P Pie,bool Personas=true) const
    {
        Lectura L;
        for (auto I:Cerca(Pie))
        {
            const auto& T=Lista[I];
            if (T.Tipo=='a' && !Personas) continue;
            const double D=T.Distancia(Pie);
            if (T.Tipo=='e') { L.Escalera|=D<0.; continue; }
            if (D<L.Margen) { L.Margen=D; L.Id=T.Nombre; }
        }
        return L;
    }
    bool Cuerda(P A,P B) const
    {
        const Tramo S{"",'f',A,B,0.};
        for (auto I:Cerca(A))
        {
            const auto& T=Lista[I];
            if (T.Tipo!='f') continue;
            const double D=T.Distancia(A);
            if (D>330.) continue;
            if (D<6. || T.Distancia(B)<6. || S.Distancia(T.A)<T.R+6. || S.Distancia(T.B)<T.R+6.) return false;
            const auto Lado=[](P Q,P U,P W){return (U.X-Q.X)*(W.Y-Q.Y)-(U.Y-Q.Y)*(W.X-Q.X);};
            if (Lado(A,B,T.A)*Lado(A,B,T.B)<0. && Lado(T.A,T.B,A)*Lado(T.A,T.B,B)<0.) return false;
        }
        return true;
    }
    double Normal(P Centro) const
    {
        const double U=(15250.-Centro.X)/50., W=(15250.+Centro.Y)/50.;
        const int I=int(U),J=int(W);
        assert(I>=0 && J>=0 && I<610 && J<610);
        const auto Z=[&](int Y,int X){return double(SepGeo::Escalar<float>(Suelo.data()+8+(Y*611+X)*4));};
        const double Inicio=U-I+W-J<1. ? Z(I,J):Z(I+1,J+1);
        return std::atan2(std::hypot(Z(I+1,J)-Inicio,Z(I,J+1)-Inicio),.5)*57.29577951308232;
    }
};

static void Probar(const Planta& Geometria,SepGeo::Guia G,const Sep::PuntoControl& P5,int Hz)
{
    const bool Porte=G.Porte, Subida=G.Subida;
    const P Inicio=Porte ? P5.Pie:Subida ? G.Puntos[0]:SepGeo::Unreal(19.,-43.,0.);
    P Pie=Inicio;
    double X=0.,Y=0.,TramoMula=8.24;
    int Lado=0;
    bool Ramal=Porte;
    SepGeo::MarchaAnimal M{Porte?P5.Animal:G.Punto(824.),Porte?P5.GiroMula:1.28};
    auto E=P5.Caso;
    double MinPie=1.e6,MinMula=1.e6,MinEntre=1.e6,MaxEntre=0.,MaxP=0.,MaxM=0.,Largo=0.;
    int Retenciones=0,Fuera=0;
    std::string IdPie,IdMula;
    double Fraccion=P5.Fraccion;
    using R=SepGeo::ResultadoRuta;
    const double Dt=1./Hz;
    for (int I=0; I<Hz*210 && G.Resultado==R::EnCurso; ++I)
    {
        const auto Orden=G.Avanzar(Pie,Dt);
        if (G.Resultado!=R::EnCurso) break;
        if (Orden.Recoger) { assert(Dist(Pie,M.Centro)<=320.); Ramal=true; }
        if (Orden.Soltar) Ramal=false;
        const double Vel=Orden.Intensidad*(Porte?148.:Subida?(G.Regreso?136.:115.):165.);
        const double Dx=std::cos(Orden.Rumbo)*Vel-X,Dy=std::sin(Orden.Rumbo)*Vel-Y;
        const double K=std::min(1.,Dt*520./std::max(.001,std::hypot(Dx,Dy)));
        X+=Dx*K;
        Y+=Dy*K;
        const P Q=Mover(Pie,X,Y,Dt);
        const auto Paso=Geometria.Leer(Q,!Subida);
        const bool HayPaso=Paso.Margen>=27.5 && (Subida || Dist(Q,M.Centro)>=84.5);
        const bool Tensa=Ramal && !SepGeo::PermitirPaso(Pie,Q,M.Centro,Paso.Escalera,Geometria.Cuerda(Q,M.Centro));
        if (HayPaso && !Tensa)
        {
            if (Paso.Margen-27.5<MinPie) {MinPie=Paso.Margen-27.5;IdPie=Paso.Id;}
            Largo+=Dist(Pie,Q);
            Pie=Q;
            const double Angulo=Geometria.Normal(Pie);
            MaxP=std::max(MaxP,Angulo);
            if (Angulo>(Paso.Escalera?46.5:40.)) ++Fuera;
        }
        else {++Retenciones;X=Y=0.;}
        if (Subida) continue;
        if (!Ramal && G.Recogida<0.)
            M.Centro=SepGeo::Siguiente(TramoMula,Dt,M.Centro,G.Cantidad,[&](int J){return G.Puntos[J];},&Pie,&Lado);
        if (Ramal)
        {
            const auto Libre=[&](P C){
                const auto Margen=Geometria.Leer(C);
                return Margen.Margen>=57. && !Margen.Escalera && Geometria.Cuerda(C,Pie);
            };
            M=SepGeo::SeguirRamal(M.Centro,Pie,M.Giro,Dt,Porte,Libre);
            MinEntre=std::min(MinEntre,Dist(Pie,M.Centro));
            MaxEntre=std::max(MaxEntre,Dist(Pie,M.Centro));
        }
        const auto Margen=Geometria.Leer(M.Centro);
        if (Margen.Margen-57.<MinMula) {MinMula=Margen.Margen-57.;IdMula=Margen.Id;}
        MaxM=std::max(MaxM,Geometria.Normal(M.Centro));
        if (Porte) Sep::Reloj(E,Fraccion,Dt,false);
    }
    std::cout<<(Porte?"Porte S2":Subida?"Subida y regreso":"Trigo al Museo")<<" "<<Hz<<" Hz · "
             <<G.Tiempo<<" s · "<<Largo*.01<<" m · holgura pie "<<MinPie<<" cm en "<<IdPie
             <<" · inclinación máxima de cara "<<MaxP<<"° · muestras sobre límite "<<Fuera;
    if (!Subida) std::cout<<" · mula "<<MinMula<<" cm en "<<IdMula<<" · "<<MaxM<<"° · ramal "<<MinEntre<<"–"<<MaxEntre<<" cm";
    std::cout<<" · retenciones "<<Retenciones<<" · resultado "<<int(G.Resultado)<<"\n";
    if (G.Resultado!=R::Meta)
        std::cerr<<"Bloqueo en pie EN "<<Pie.Y*.01<<","<<Pie.X*.01<<" y mula EN "
                 <<M.Centro.Y*.01<<","<<M.Centro.X*.01<<" estación "<<G.Estacion*.01<<"\n";
    assert(G.Resultado==R::Meta);
    assert(MinPie>0. && (Subida || (MinMula>=0. && MaxEntre<=315.)));
    if (Porte)
    {
        const double DP=Dist(Pie,Geometria.Ines), DM=Dist(M.Centro,Geometria.Ines);
        std::cout<<"   Inés a "<<DP<<" cm de Elvira y "<<DM<<" cm de la mula.\n";
        assert(DP<=265. && Geometria.Cuerda(Pie,Geometria.Ines));
        assert(Sep::Aplicar(E,Sep::Sitio::Ines,Sep::Acto::DescargarS2,{DM<=440. && Geometria.Cuerda(M.Centro,Geometria.Ines),0,true}));
        assert(E.Resolucion==Sep::Final::Privada && E.Cantidad(Sep::Ubicacion::Horno)==2);
    }
}

int main()
{
    std::cout<<std::fixed<<std::setprecision(3)<<std::unitbuf;
    Planta G;
    G.Leer();
    std::ifstream F("Pruebas/UE/guia.txt");
    SepGeo::Guia Blanca,Escalones,Porte;
    for (auto* Guion:{&Blanca,&Escalones})
    {
        int N=0;assert(F>>N);
        for (int I=0;I<N;++I)
        {
            double Este=0,Norte=0;assert(F>>Este>>Norte);
            assert(Guion->Incluir(SepGeo::Unreal(Este,Norte,0.)));
        }
    }
    Escalones.Subida=true;
    const auto Puntos=Abrir("Content/Datos/Puntos.spl");
    Sep::PuntoControl P5;
    assert(Sep::LeerPunto(Puntos.data(),Puntos.size(),5,P5));
    assert(P5.Caso.Ramal && P5.Caso.Cantidad(Sep::Ubicacion::Mula)==1);
    assert(SepGeo::PrepararPorte(Porte,Blanca,P5.Pie,P5.Animal,G.Ines));
    for (auto Guion:{Blanca,Escalones,Porte}) for (int Hz:{30,60,120}) Probar(G,Guion,P5,Hz);
    std::cout<<"24 OK  Ejes y entrega S2 en planta con obstáculos estáticos. Sin integración física en altura, sin Chaos ni motor.\n";
}
