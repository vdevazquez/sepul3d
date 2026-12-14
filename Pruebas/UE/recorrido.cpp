// Simulador de control planar con los mismos ejes, seguimiento y ramal que los adaptadores UE.
// Comprueba holguras, tiempos y normal del terreno en el centro de los apoyos. No ejecuta Chaos.
#include "Nucleo/Guia.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Indicios.h"
#include "Nucleo/Oficios.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Encuentro.h"
#include "Nucleo/Enseres.h"
#include "rasante.h"
#include "linderos.h"
#include "apoyos.h"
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
    Rasante Suelo;
    SepGeo::Linderos Paredes;
    P Ines{},Grano{},Huellas{};
    static int Celda(double X){return int(std::floor(X/600.));}
    void Leer()
    {
        CargarLinderos(Paredes);
        Tramo T;
        while (std::cin>>T.Nombre>>T.Tipo>>T.A.X>>T.A.Y>>T.B.X>>T.B.Y>>T.R)
        {
            if (T.Tipo=='i')
            {
                if (T.Nombre=="grano") Grano=T.A;
                else if (T.Nombre=="huellas") Huellas=T.A;
                else assert(false);
                continue;
            }
            if (T.Nombre=="ines") Ines=T.A;
            const double M=480.+T.R;
            for (int I=Celda(std::min(T.A.X,T.B.X)-M); I<=Celda(std::max(T.A.X,T.B.X)+M); ++I)
            for (int J=Celda(std::min(T.A.Y,T.B.Y)-M); J<=Celda(std::max(T.A.Y,T.B.Y)+M); ++J)
                Celdas[{I,J}].push_back(Lista.size());
            Lista.push_back(T);
        }
        assert(std::cin.eof() && Lista.size()>5000 && Ines.Y>2000.);
        Suelo.Cargar(Abrir("Content/Datos/Suelo2025.spl"),Abrir("Content/Datos/Borde.spl"));
    }
    const std::vector<std::size_t>& Cerca(P Pie) const
    {
        return Celdas.at({Celda(Pie.X),Celda(Pie.Y)});
    }
    Lectura Leer(P Pie,bool Personas=true,bool SinLope=false) const
    {
        Lectura L;
        for (auto I:Cerca(Pie))
        {
            const auto& T=Lista[I];
            if (T.Tipo=='q' || (T.Tipo=='a' && !Personas) || (SinLope && T.Nombre=="lope")) continue;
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
            if (T.Tipo!='f' && T.Tipo!='b') continue;
            const double D=T.Distancia(A);
            if (D>330.) continue;
            if (D<6. || T.Distancia(B)<6. || S.Distancia(T.A)<T.R+6. || S.Distancia(T.B)<T.R+6.) return false;
            const auto Lado=[](P Q,P U,P W){return (U.X-Q.X)*(W.Y-Q.Y)-(U.Y-Q.Y)*(W.X-Q.X);};
            if (Lado(A,B,T.A)*Lado(A,B,T.B)<0. && Lado(T.A,T.B,A)*Lado(T.A,T.B,B)<0.) return false;
        }
        return true;
    }
    double Normal(P Centro) const {return Suelo.Leer(Centro).Angulo;}
};

static void ProbarIndicios(const Planta& Ciudad,const SepGeo::Guia& Eje)
{
    const auto Datos=Abrir("Content/Datos/Figuras.spl");
    std::vector<SepGeo::Visual> Modelos;
    assert(SepGeo::LeerEnsayo(Datos.data(),Datos.size(),[&](const auto& F){Modelos.push_back(F);},true));
    assert(Modelos.size()==32 && Ciudad.Grano.X!=0. && Ciudad.Huellas.X!=0.);
    double Antes=0.,Despues=0.;
    std::uint32_t N=0,Enterrados=0,Sueltos=0;
    const auto Suelo=[&](P Pie){return Ciudad.Suelo.Leer(Pie).Altura;};
    const auto Adaptar=[&](P Pie,double Giro,int Modelo)
    {
        Pie.Z=Suelo(Pie);
        const SepGeo::PlanoIndicio Orientar(Pie,Giro);
        const auto& M=Modelos[Modelo];
        for (std::uint32_t I=0;I<M.N;++I)
        {
            const P Lugar=M.Vertice(I).P;
            const auto Bruto=Orientar.Mundo(Lugar);
            const auto Ajustado=Orientar.Mundo(Orientar.Apoyar(Lugar,Suelo));
            assert(Ajustado.X==Bruto.X && Ajustado.Y==Bruto.Y);
            const double Nivel=Suelo(Bruto);
            const double Error=Bruto.Z-Nivel-Lugar.Z;
            Enterrados+=(Bruto.Z<Nivel-.05);
            Sueltos+=(Error>.2);
            Antes=std::max(Antes,std::abs(Error));
            Despues=std::max(Despues,std::abs(Ajustado.Z-Nivel-Lugar.Z));
            assert(std::abs(Ajustado.Z-Nivel-Lugar.Z)<1.e-7);
            ++N;
        }
    };
    Adaptar(Ciudad.Grano,SepGeo::RumboGrano,8);
    Adaptar(Ciudad.Huellas,SepGeo::RumboHuellas,14);
    for (int I=0;I<24;++I)
    {
        P Pie=Eje.Punto(SepGeo::EstacionGrano(I));
        Pie.X+=SepGeo::DesvioGrano(I);
        Adaptar(Pie,SepGeo::RumboRastro(I),8);
    }
    assert(N==25*Modelos[8].N+Modelos[14].N && Antes>0.);
    std::cout<<std::fixed<<std::setprecision(4)<<"37 OK  Indicios · "<<N<<" vértices en 26 grupos. "
             <<Enterrados<<" antes enterrados >0.5 mm, "<<Sueltos<<" alzados >2 mm respecto al relieve propio. "
             <<"Desviación máxima del apoyo respecto al LiDAR "<<Antes*10.<<" → "<<Despues*10.<<" mm, misma XY.\n"
             <<std::setprecision(3);
}

#include "galibo.h"
#include "giro.h"

static void ProbarOficios(const Planta& Ciudad)
{
    const auto Datos=Abrir("Content/Datos/Figuras.spl");
    std::vector<SepGeo::Visual> Modelos;
    assert(SepGeo::LeerEnsayo(Datos.data(),Datos.size(),[&](const auto& F){Modelos.push_back(F);},true));
    int Caras=0;
    for (const int I:{10,23})
    {
        const auto Aro=SepOficio::Molinero(I);
        assert(Aro.EsCompatible(Modelos[I]));
        assert(!Aro.EsCompatible(Modelos[33-I]));
        Caras+=Aro.Tri;
    }
    assert(Caras==832);
    std::cout<<"42 OK  Aro sustituible · 384 caras junto a la cuenta y 448 en el molino. Índices separados sin vértices compartidos con el resto.\n";
    const auto Suelo=[&](P Pie){return Ciudad.Suelo.Leer(Pie).Altura;};
    int Mesas=0,Carros=0,Contactos=0;
    double MayorAntes=0.,MayorDespues=0.;
    const auto Apoyar=[&](const std::string& Nombre,int Modelo,double Angulo)
    {
        P Pie{};bool Visto=false;
        for (const auto& T:Ciudad.Lista)
            if (T.Nombre==Nombre) {Visto=true;Pie=T.A;break;}
        assert(Visto);
        Pie.Z=Suelo(Pie);
        const auto& M=Modelos[Modelo];
        const SepGeo::PlanoIndicio Base(Pie,Angulo);
        const bool Movil=SepOficio::Carro(Modelo);
        const auto R=Movil?SepOficio::Asentar(Base,M,Suelo):SepOficio::Apoyo{};
        if (Movil) { ++Carros;assert(std::abs(R.Balanceo)<.35 && std::abs(R.Cabeceo)<.35); }
        else { ++Mesas;assert(SepOficio::Mesa(Modelo)); }
        double Neg=1.e7,Pos=1.e7,Antes=0.,Despues=0.,Minimo=1.e7;
        for (std::uint32_t Vert=0;Vert<M.N;++Vert)
        {
            const auto Q=M.Vertice(Vert).P;
            const auto Inicial=Base.Mundo(Q);
            const auto Ajustado=Base.Mundo(Movil?R.Girar(R.Puntal(Base,Q,Suelo)):SepOficio::PataDeMesa(Base,Q,Suelo));
            const double Salto=Ajustado.Z-Suelo(Ajustado);
            if (Q.Z<.01 || (Movil && Q.Z<3.)) Antes=std::max(Antes,std::abs(Inicial.Z-Suelo(Inicial)-Q.Z));
            Minimo=std::min(Minimo,Salto);
            if (Movil && std::abs(Q.X)>40.)
            {
                double& Cota=Q.X>0.?Pos:Neg;
                Cota=std::min(Cota,Salto);
            }
            else if (Q.Z<.01)
            {
                Despues=std::max(Despues,std::abs(Salto));
                ++Contactos;
            }
        }
        if (Movil)
        {
            Despues=std::max({Despues,std::abs(Pos),std::abs(Neg)});
            Contactos+=2;
        }
        std::cout<<"   "<<Nombre<<" ["<<Modelo<<"] · máxima diferencia inicial de base "<<Antes
                 <<" cm, tras asentar por apoyos "<<Despues*10.<<" mm, vértice más bajo a "<<Minimo*10.<<" mm del suelo.\n";
        assert(Despues<.01 && Minimo>-.01);
        MayorAntes=std::max(MayorAntes,Antes);
        MayorDespues=std::max(MayorDespues,Despues);
    };
    constexpr double Pi=3.141592653589793;
    Apoyar("cuenta",10,SepOficio::GiroCuenta);
    Apoyar("puesto",18,Pi);
    Apoyar("carro",9,0.);
    Apoyar("corral",9,Pi);
    Apoyar("corral",22,Pi);
    assert(Mesas==2 && Carros==3 && MayorDespues<MayorAntes);
    std::cout<<"43 OK  Soportes de dos mesas y tres presentaciones de carro · "<<Contactos
             <<" contactos, corrección máxima inicial de la base "<<MayorAntes<<" cm, residuo "<<MayorDespues*10.<<" mm.\n";
    Sep::Estado Caso;
    for (const int I:{0,1})
    {
        const auto Sobre=SepOficio::EnPuesto(I),Bajo=SepOficio::EnCarro(I);
        const auto& M=Modelos[20+I];
        for (std::uint32_t Vert=0;Vert<M.N;++Vert)
        {
            const auto Q=M.Vertice(Vert).P;
            assert(std::abs(Sobre.Y+Q.Y)<90. && std::abs(Sobre.X+Q.X)<45.4 && Sobre.Z+Q.Z>=91.2);
            assert(std::abs(Bajo.Y+Q.Y)<65. && std::abs(Bajo.X+Q.X)<45. && Bajo.Z+Q.Z>=67.85);
        }
        Caso.Sacos[I]=Sep::Ubicacion::Horno;
        assert(SepOficio::Visible(Caso,I));
    }
    Caso.DiaDesenlace=1; Caso.Dia=2;
    for (const auto Salida:{Sep::Final::Privada,Sep::Final::Publica,Sep::Final::Silencio})
    {
        Caso.Resolucion=Salida;
        for (const int I:{0,1}) assert(!SepOficio::Visible(Caso,I));
    }
    Caso.Hechos|=Sep::Bit(Sep::Hecho::Reparar);
    for (const int I:{0,1}) assert(SepOficio::Visible(Caso,I));
    std::cout<<"44 OK  Sacos registrados en la mesa y el carro. Tras el desenlace se conserva el inventario y se despeja el puesto. Recuperación tardía comprobada.\n";
}

static void RevisarMuebles(const Planta& Mundo)
{
    std::map<std::string,std::size_t> Indices;
    std::vector<SepGeo::HuellaMueble> Huellas;
    std::vector<std::size_t> Objetos;
    for (const auto& T:Mundo.Lista)
    {
        if (!T.Nombre.starts_with("D10") || T.Nombre.size()!=6) continue;
        if (!Indices.contains(T.Nombre))
        {
            if (T.Tipo=='b') Objetos.push_back(Huellas.size());
            Indices[T.Nombre]=Huellas.size();
            Huellas.emplace_back();
        }
        assert(Huellas[Indices.at(T.Nombre)].Incluir(T.A));
    }
    assert(Objetos.size()>=2);
    int Resueltos=0, SinEspacio=0;
    double Desplazamiento=0.;
    const auto Cruza=[](P A,P B,P C,P D)
    {
        const auto Lado=[](P P0,P U,P W){return (U.X-P0.X)*(W.Y-P0.Y)-(U.Y-P0.Y)*(W.X-P0.X);};
        return Lado(A,B,C)*Lado(A,B,D)<0. && Lado(C,D,A)*Lado(C,D,B)<0.;
    };
    for (auto Id:Objetos)
    {
        const auto& H=Huellas[Id];
        P Medio{};
        for (int I=0;I<H.Cantidad;++I)
        {
            Medio.X+=H.Vertices[I].X/H.Cantidad;
            Medio.Y+=H.Vertices[I].Y/H.Cantidad;
        }
        Medio.Z=Mundo.Suelo.Leer(Medio).Altura;
        assert(H.Invade(Medio,.001));
        for (const double Radio:{27.5,57.})
        {
            const P Otro{Medio.X-400.,Medio.Y,0.};
            double RadioInicio=Radio-.5;
            for (auto I:Mundo.Cerca(Medio))
            {
                const auto& T=Mundo.Lista[I];
                if (T.Tipo!='f' && T.Tipo!='b') continue;
                if (Indices.contains(T.Nombre) && Huellas[Indices.at(T.Nombre)].Invade(Medio,Radio)) continue;
                RadioInicio=std::min(RadioInicio,T.Distancia(Medio));
            }
            assert(RadioInicio>4.);
            const auto Libre=[&](P& Meta)
            {
                const auto Q=Mundo.Leer(Meta);
                if (Q.Margen<Radio || (Radio>50. && Q.Escalera)) return false;
                const Tramo Paso{"prueba",'t',Medio,Meta,0.};
                for (auto I:Mundo.Cerca(Medio))
                {
                    const auto& T=Mundo.Lista[I];
                    if (T.Tipo!='f' && T.Tipo!='b') continue;
                    if (Indices.contains(T.Nombre) && Huellas[Indices.at(T.Nombre)].Invade(Medio,Radio)) continue;
                    if (Cruza(Medio,Meta,T.A,T.B)) return false;
                    const double D=std::min({T.Distancia(Medio),T.Distancia(Meta),Paso.Distancia(T.A)-T.R,Paso.Distancia(T.B)-T.R});
                    if (D<RadioInicio-.0001) return false;
                }
                Meta.Z=Mundo.Suelo.Leer(Meta).Altura;
                return true;
            };
            P Pie=Medio;
            if (SepGeo::ApartarDeMueble(Huellas,Pie,Radio,Otro,84.5,Libre))
            {
                assert(Libre(Pie) && !H.Invade(Pie,Radio));
                const double Delta=Dist(Pie,Medio);
                assert(Delta<=220.01 && std::abs(Pie.Z-Medio.Z)<=35.);
                Desplazamiento=std::max(Desplazamiento,Delta);
                ++Resueltos;
                const auto Antes=Pie;
                assert(SepGeo::ApartarDeMueble(Huellas,Pie,Radio,Otro,84.5,Libre));
                assert(Dist(Pie,Antes)==0.);
            }
            else
            {
                // El centro de un mueble adosado puede ser ya intransitable
                // antes de colocar el mueble. Nunca se atraviesa el muro.
                assert(Dist(Pie,Medio)==0.);
                ++SinEspacio;
            }
            assert(!SepGeo::ApartarDeMueble(Huellas,Medio,Radio,Otro,84.5,[](P&){return false;}));
        }
    }
    assert(Resueltos>=4 && SinEspacio==0);
    std::cout<<"31 OK  Reubicación desde el centro de "<<Objetos.size()<<" muebles de las plazas en planta · "
             <<Resueltos<<" salidas, máximo "<<Desplazamiento<<" cm, "<<SinEspacio
             <<" sin salida libre. Se preserva el apoyo al bloquear todas las direcciones.\n";
}

static void Reapariciones(const Planta& Mundo)
{
    int Casos=0,Turnos=0;
    double DistanciaMaxima=0.,Hueco=1.e7;
    const auto Puesto=std::find_if(Mundo.Lista.begin(),Mundo.Lista.end(),[](const auto& O){return O.Nombre=="puesto";});
    assert(Puesto!=Mundo.Lista.end());
    const auto Mesa=Puesto->A;
    for (const auto& Sitio:Mundo.Lista)
    {
        if ((Sitio.Tipo!='a' && Sitio.Tipo!='q') ||
            std::abs(Sitio.R-25.7)>.01) continue;
        const bool Cola=Sitio.Nombre.starts_with("fila_");
        P Nominal=Sitio.A;
        Nominal.Z=Mundo.Suelo.Leer(Nominal).Altura;
        const P Lejos{Nominal.X+4600.,Nominal.Y,Nominal.Z};
        for (const bool OcupaElvira:{true,false})
        {
            const P Pie=OcupaElvira?Nominal:Lejos, Animal=OcupaElvira?Lejos:Nominal;
            const auto Libre=[&](P& Meta)
            {
                for (auto I:Mundo.Cerca(Meta))
                {
                    const auto& T=Mundo.Lista[I];
                    if (T.Tipo=='e' || T.Nombre==Sitio.Nombre) continue;
                    if (T.Distancia(Meta)<Sitio.R+2.3) return false;
                }
                Meta.Z=Mundo.Suelo.Leer(Meta).Altura;
                return Mundo.Cuerda(Nominal,Meta);
            };
            P Salida{},Repetir{};
            assert(SepGeo::BuscarSitio(Nominal,Nominal,Pie,Animal,Sitio.R,27.5,57.,Libre,Salida,false,Cola,Mesa));
            if (Cola) assert(!SepGeo::OcupaCabecera(Salida,Mesa));
            if (!OcupaElvira && Cola)
            {
                ++Turnos;
                Hueco=std::min(Hueco,Dist(Animal,Salida));
            }
            assert(Dist(Pie,Salida)>27.5+Sitio.R && Dist(Animal,Salida)>57.+Sitio.R &&
                   std::abs(Salida.Z-Nominal.Z)<=31. && Libre(Salida));
            assert(SepGeo::BuscarSitio(Nominal,Salida,Pie,Animal,Sitio.R,27.5,57.,Libre,Repetir,false,Cola,Mesa));
            assert(Dist(Salida,Repetir)<.01);
            ++Casos;
            DistanciaMaxima=std::max(DistanciaMaxima,Dist(Salida,Nominal));
        }
    }
    std::cout<<"   Al abrir Inés con la mula sobre cada puesto de la fila · "<<Turnos<<" turnos, hueco mínimo "<<Hueco<<" cm.\n";
    assert(Casos==28 && Turnos==7 && Hueco>=169.);
    for (const double Limite:{115.,125.,155.,199.})
    {
        const auto Admitir=[&](P Q){return Dist(Q,P{})<=Limite;};
        P Meta{};
        const bool Hay=SepGeo::BuscarSitio(P{},P{},P{420.,0.,0.},P{},25.7,27.5,57.,Admitir,Meta,true,true,Mesa);
        assert(Hay==(Limite>=122.));
        if (Hay) assert(std::abs(Dist(Meta,P{})-(Limite<130.?122.:Limite<169.?151.:181.))<.001);
    }
    double Minimo=1000.;
    for (int Hz:{30,60,120})
    for (int LadoProhibido:{-1,1})
    {
        P Pie{-196.,0.,0.}, Animal{};
        int Lado=0;
        for (int I=0;I<Hz*5 && Pie.X<255.;++I)
        {
            const double T=SepGeo::Bordear(Pie,Animal,std::atan2(-Pie.Y,400.-Pie.X),84.5,Lado,
                      [&](P Q){return LadoProhibido*Q.Y<0.;});
            Pie=Mover(Pie,148.*std::cos(T),148.*std::sin(T),1./Hz);
            Minimo=std::min(Minimo,Dist(Pie,Animal));
            assert(Pie.Y*LadoProhibido<=0.);
        }
        assert(Pie.X>=255. && Minimo>=84.5);
    }
    std::cout<<"29 OK  "<<Casos<<" reapariciones ocupadas en 7 puestos y 7 sitios de la cola, "
             <<"desplazamiento máximo "<<DistanciaMaxima<<" cm. Seis rodeos guiados, separación mínima "
             <<Minimo<<" cm.\n";
}

#include "convivencia.h"

static std::ofstream Traza;

static void Probar(const Planta& Geometria,SepGeo::Guia G,const Sep::PuntoControl& P5,int Hz,const SepGeo::Guia& Principal)
{
    MarchaControl Marcha(Abrir("Content/Datos/Figuras.spl"),Abrir("Content/Datos/Movimientos.spl"));
    const bool Porte=G.Porte, Subida=G.Subida;
    const int Carga=Porte?P5.Caso.Cantidad(Sep::Ubicacion::Mula):0;
    const bool ConCarga=Carga>0;
    const P Inicio=Porte ? P5.Pie:Subida ? SepGeo::Unreal(21.21,1.8867,0.):SepGeo::Unreal(19.,-43.,0.);
    P Pie=Inicio;
    Cruces Gente(Geometria,Principal);
    if (Porte)
    {
        Gente.Lope=P5.EnCalle[0];
        Gente.Vuelta=Gente.Lope.Presente;
        Gente.Vecinos[0]=P5.EnCalle[1];
        Gente.Vecinos[1]=P5.EnCalle[2];
    }
    if (Traza.is_open())
        Traza<<(G.Cruce>0?4:G.Cruce<0?5:G.DesdeMuseo?3:Porte?2:Subida?1:0)<<" "<<Hz<<" "<<Carga<<" "<<(Porte?P5.Distancia:365.)<<" "
             <<(Porte?P5.Mirada:(Subida?-65.:59.59)*.017453292519943295769)<<" "
             <<(Porte?P5.Inclinacion:12.9*.017453292519943295769)<<"\n";
    const bool Caminan=!Subida;
    double X=0.,Y=0.,TramoMula=8.24;
    int Lado=0;
    bool Ramal=Porte;
    SepGeo::MarchaAnimal M{Porte?P5.Animal:G.Punto(824.),Porte?P5.GiroMula:1.28};
    auto E=Porte?P5.Caso:Sep::Estado{};
    double MinCuello=1.e6,MinPie=1.e6,MinMula=1.e6,MinEntre=1.e6,MaxEntre=0.,MaxP=0.,MaxM=0.,Largo=0.;
    int Retenciones=0,Fuera=0;
    double MargenUmbral=1.e7;
    std::string IdPie,IdMula;
    double Fraccion=Porte?P5.Fraccion:0.;
    using R=SepGeo::ResultadoRuta;
    const double Dt=1./Hz;
    for (int I=0; I<Hz*210 && G.Resultado==R::EnCurso; ++I)
    {
        const auto Altura=[&](P Q){return Geometria.Suelo.Leer(Q).Altura;};
        const auto Perfil=!Subida && Dist(Pie,M.Centro)<270. ? SepGeo::Testera(M,Altura):SepGeo::Cuello{};
        auto Orden=G.Avanzar(Pie,Dt);
        if (G.Resultado!=R::EnCurso) break;
        if (Orden.Recoger) { assert(Dist(Pie,M.Centro)<=320.); Ramal=true; }
        if (Orden.Soltar) Ramal=false;
        if (!Subida) Orden.Rumbo=SepGeo::Bordear(Pie,M.Centro,Orden.Rumbo,84.5,G.LadoAnimal,[&](P Meta)
        {
            const auto L=Geometria.Leer(Meta);
            return L.Margen>=31.5 && (!Ramal || !L.Escalera);
        },Perfil);
        const double Vel=Orden.Intensidad*(Porte?(ConCarga?148.:165.):Subida?(G.Regreso?136.:115.):165.);
        const double Dx=std::cos(Orden.Rumbo)*Vel-X,Dy=std::sin(Orden.Rumbo)*Vel-Y;
        const double K=std::min(1.,Dt*520./std::max(.001,std::hypot(Dx,Dy)));
        X+=Dx*K;
        Y+=Dy*K;
        const auto Antes=Pie;
        const P DestinoPie=Mover(Pie,X,Y,Dt);
        const double FraccionAdmitida=SepGeo::FraccionPaso(Perfil,Pie,DestinoPie);
        const P Q{Pie.X+(DestinoPie.X-Pie.X)*FraccionAdmitida,Pie.Y+(DestinoPie.Y-Pie.Y)*FraccionAdmitida,DestinoPie.Z};
        const auto Paso=Geometria.Leer(Q,!Subida,true);
        const bool HayPaso=Paso.Margen>=27.5 && (Subida || Dist(Q,M.Centro)>=84.5) &&
                           (!Caminan || Gente.EntreVecinos(Q,27.5));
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
        if (Hz==60 && !G.Cruce) Marcha.Medir(Geometria.Suelo,Pie,Antes,Paso.Escalera,Dt);
        auto EscribirMuestra=[&]()
        {
            if (!Traza.is_open()) return;
            // Una sola trayectoria dirige el ensayo de marcha y el barrido
            // de cámara. Se exporta al final de resolver el apoyo del pie.
            const bool Estrecho=Subida && Paso.Margen<58.;
            Traza<<G.Tiempo<<" "<<Pie.X<<" "<<Pie.Y<<" "<<X<<" "<<Y<<" "<<Orden.Mirada<<" "
                 <<Ramal<<" "<<Estrecho<<" "<<G.Influencia()<<" "<<G.PK()<<" "
                 <<M.Centro.X<<" "<<M.Centro.Y<<" "<<M.Giro<<" "<<(G.Estacion-G.SegundoUmbral)<<" "<<(G.Estacion-G.PrimerUmbral)<<"\n";
        };
        if (Subida) { EscribirMuestra();continue; }
        const P AntesMula=M.Centro;
        if (!Ramal && G.Recogida<0.)
        {
            M=SepGeo::EntradaSegura(TramoMula,Dt,M,G.Cantidad,[&](int J){return G.Puntos[J];},Pie,Lado,nullptr,Altura);
        }
        if (Ramal)
        {
            const auto Libre=[&](P C){
                const auto Margen=Geometria.Leer(C);
                return Margen.Margen>=57. && !Margen.Escalera && Geometria.Cuerda(C,Pie) &&
                       (!Caminan || Gente.EntreVecinos(C,57.));
            };
            M=Geometria.Paredes.Conducir(M,Pie,Dt,true,ConCarga,Altura,Libre,
                Principal.Punto(Principal.PrimerUmbral),Principal.Punto(Principal.SegundoUmbral),Dist(Pie,Antes)/Dt);
            MinEntre=std::min(MinEntre,Dist(Pie,M.Centro));
            MaxEntre=std::max(MaxEntre,Dist(Pie,M.Centro));
        }
        if (Dist(Pie,M.Centro)<270.)
            MinCuello=std::min(MinCuello,SepGeo::Testera(M,Altura).Despeje(Pie));
        if (Hz==60 && !G.Cruce) Marcha.MedirCascos(Dist(AntesMula,M.Centro),Dist(Pie,M.Centro),Dt);
        EscribirMuestra();
        const auto Margen=Geometria.Leer(M.Centro);
        if ((G.DesdeMuseo && G.Estacion>=450. && G.Estacion<=2400.) ||
            (G.Cruce && G.PK()>=16100. && G.PK()<=17700.))
            for (auto Id:Geometria.Cerca(M.Centro)) if (Geometria.Lista[Id].Nombre=="D591")
                MargenUmbral=std::min(MargenUmbral,Geometria.Lista[Id].Distancia(M.Centro)-57.);
        if (Margen.Margen-57.<MinMula) {MinMula=Margen.Margen-57.;IdMula=Margen.Id;}
        MaxM=std::max(MaxM,Geometria.Normal(M.Centro));
        Sep::Reloj(E,Fraccion,Dt,false);
        const SepCalle::Pareja Actores{Pie,M.Centro,{X,Y,0.},27.5,57.,Ramal};
        Gente.MoverLope(Actores,E.Minuto%60+Fraccion,Dt);
        Gente.Peatones(Principal,Actores,G.Tiempo+(Porte?P5.Tiempo:0.),Dt);
    }
    if (Traza.is_open()) Traza<<"-1\n";
    if (G.DesdeMuseo || G.Cruce)
    {
        assert(MargenUmbral>8. && MargenUmbral<100.);
        std::cout<<"   Paso entre los dos umbrales, margen mínimo de la mula ante 0591 "<<MargenUmbral<<" cm.\n";
    }
    if (G.Cruce) std::cout<<"   "<<Carga<<(Carga==1?" saco, ":" sacos, ");
    std::cout<<(G.Cruce>0?"Cruce hacia el Museo":G.Cruce<0?"Cruce hacia el Trigo":G.DesdeMuseo?"Retorno Azogue":Porte?"Porte S2":Subida?"Subida y regreso":"Trigo al Museo")<<" "<<Hz<<" Hz · "
             <<G.Tiempo<<" s · "<<Largo*.01<<" m · holgura pie "<<MinPie<<" cm en "<<IdPie
             <<" · inclinación máxima de cara "<<MaxP<<"° · muestras sobre límite "<<Fuera;
    if (MinCuello<1.e6) std::cout<<" · envolvente "<<MinCuello<<" cm";
    if (!Subida) std::cout<<" · mula "<<MinMula<<" cm en "<<IdMula<<" · "<<MaxM<<"° · ramal "<<MinEntre<<"–"<<MaxEntre<<" cm";
    std::cout<<" · retenciones "<<Retenciones<<" · resultado "<<int(G.Resultado)<<"\n";
    if (G.Resultado!=R::Meta)
        std::cerr<<"Bloqueo en pie EN "<<Pie.Y*.01<<","<<Pie.X*.01<<" y mula EN "
                 <<M.Centro.Y*.01<<","<<M.Centro.X*.01<<" estación "<<G.Estacion*.01<<"\n";
    assert(G.Resultado==R::Meta);
    if (Hz==60 && !G.Cruce) Marcha.Resumen();
    if (Caminan)
    {
        const double T=Porte?P5.Tiempo:0.;
        std::cout<<"   Viandantes · encuentros a "<<std::min(Gente.Encuentro[0],Gente.Encuentro[1])-T
                 <<" s y "<<std::max(Gente.Encuentro[0],Gente.Encuentro[1])-T
                 <<" s. Con Lope, "<<Gente.Muestras<<" apoyos, margen junto al ramal "<<Gente.MargenMin
                 <<" cm, holgura frente a Elvira "<<Gente.SeparacionPie<<" cm y a mula "<<Gente.SeparacionMula<<" cm.\n";
        assert(Gente.MargenMin>0. && Gente.SeparacionMula>0. && Gente.SeparacionPie>0. && Retenciones==0);
        if (!Porte) assert(Gente.Distancia[0]<210. && Gente.Distancia[1]<210. && Gente.Encuentro[1]<Gente.Encuentro[0]);
    }
    assert(MinCuello>=-.001);
    assert(MinPie>0. && (Subida || (MinMula>=0. && MaxEntre<=315.)));
    if (G.Cruce)
    {
        assert(std::abs(G.PK()-(G.Cruce>0?18200.:15400.))<13.);
        assert(E.Cantidad(Sep::Ubicacion::Mula)==Carga);
    }
    else if (Porte)
    {
        const double DP=Dist(Pie,Geometria.Ines), DM=Dist(M.Centro,Geometria.Ines);
        std::cout<<"   Inés a "<<DP<<" cm de Elvira y "<<DM<<" cm de la mula.\n";
        assert(DP<=265. && Geometria.Cuerda(Pie,Geometria.Ines));
        assert(Sep::Aplicar(E,Sep::Sitio::Ines,Sep::Acto::DescargarS2,{DM<=440. && Geometria.Cuerda(M.Centro,Geometria.Ines),0,true}));
        assert(E.Resolucion==Sep::Final::Privada && E.Cantidad(Sep::Ubicacion::Horno)==2);
    }
}

int main(int Cantidad,char** Argumentos)
{
    if (Cantidad>1)
    {
        assert(Cantidad==3 && std::string(Argumentos[1])=="--traza");
        Traza.open(Argumentos[2]);
        assert(Traza);
        Traza<<std::setprecision(16);
    }
    std::cout<<std::fixed<<std::setprecision(3)<<std::unitbuf;
    Planta G;
    G.Leer();
    Reapariciones(G);
    RevisarMuebles(G);
    ComprobarCadencia();
    EnsayarVuelos();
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
    GiroSalvador(G,Escalones);
    int Auxiliares=0;
    assert(F>>Auxiliares && Auxiliares==3);
    P Ref[3]{};
    for (auto& Q:Ref)
    {
        double Este=0,Norte=0;assert(F>>Este>>Norte);
        Q=SepGeo::Unreal(Este,Norte,0.);
    }
    assert(Blanca.MarcarPuerta(Ref[0],Ref[1]) && Dist(Ref[2],G.Ines)<.01);
    ProbarRonda(G,Blanca);
    ProbarCambioCapa(G,Blanca);
    ProbarCortes(G,Blanca);
    ProbarVecinos(G,Blanca);
    PaseoCompleto(G,Blanca);
    ProbarIndicios(G,Blanca);
    ProbarOficios(G);
    ProbarGalibo(G,Blanca);
    const auto Puntos=Abrir("Content/Datos/Puntos.spl");
    Sep::PuntoControl P5;
    assert(Sep::LeerPunto(Puntos.data(),Puntos.size(),5,P5));
    assert(P5.Caso.Ramal && P5.Caso.Cantidad(Sep::Ubicacion::Mula)==1);
    assert(SepGeo::PrepararPorte(Porte,Blanca,P5.Pie,P5.Animal,G.Ines));
    for (auto Guion:{Blanca,Escalones,Porte}) for (int Hz:{30,60,120}) Probar(G,Guion,P5,Hz,Blanca);
    SepGeo::Guia Retorno;
    auto Copia=P5;
    assert(SepGeo::PrepararRetorno(Retorno,Blanca,Copia.Pie,Copia.Animal,Copia.Rumbo,G.Ines));
    Copia.GiroMula=Copia.Mirada=Copia.Rumbo;
    for (int Hz:{30,60,120}) Probar(G,Retorno,Copia,Hz,Blanca);
    for (int Sentido:{1,-1}) for (int Carga=0;Carga<=2;++Carga)
    {
        auto Variante=P5;
        auto& Sacos=Variante.Caso.Sacos;
        // Las cargas 0 y 2 son variantes geométricas. No se exportan como partidas.
        if (Carga==0) Sacos[1]=Sep::Ubicacion::Corral;
        if (Carga==2) Sacos[0]=Sep::Ubicacion::Mula;
        SepGeo::Guia Corta;
        assert(SepGeo::PrepararCruce(Corta,Blanca,Variante.Pie,Variante.Animal,Variante.Rumbo,Sentido));
        Variante.GiroMula=Variante.Mirada=Variante.Rumbo;
        for (int Hz:{30,60,120}) Probar(G,Corta,Variante,Hz,Blanca);
    }
    std::cout<<"48 OK  Dieciocho cruces del Azogue. Ambos sentidos, tres cargas y tres frecuencias. Mismo eje. P5 sin sobrescribir.\n";
    if (Traza.is_open()){Traza.close();assert(Traza);}
    std::cout<<"39 OK  Prueba adicional desde el lado del Museo al Trigo con la mula cargada. El punto 5 se conserva.\n";
    std::cout<<"24 OK  Ejes y entrega S2 en planta con obstáculos, dos viandantes y Lope. Sin integración física en altura, sin Chaos ni motor.\n";
}
