#include "rasante.h"
// Barrido geométrico de una sonda esférica sobre datos residentes. No invoca Chaos ni el render.
#include "Nucleo/Camara.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Enseres.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Medicion.h"
#include <algorithm>
#include <cassert>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <map>
#include <string>
#include <vector>

using P=SepGeo::Posicion;
using Datos=std::vector<std::uint8_t>;
static Datos Archivo(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}

static P operator+(P A,P B){return {A.X+B.X,A.Y+B.Y,A.Z+B.Z};}
static P operator-(P A,P B){return {A.X-B.X,A.Y-B.Y,A.Z-B.Z};}
static P operator*(P A,double K){return {A.X*K,A.Y*K,A.Z*K};}
static double Punto(P A,P B){return A.X*B.X+A.Y*B.Y+A.Z*B.Z;}
static P Cruz(P A,P B){return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X};}
static double Largo2(P A){return Punto(A,A);}
static constexpr double R=14.;

struct Triangulo
{
    P A,B,C;
    int Id=0;
    int Marca=0;
    static double Entrada(P U,P V)
    {
        const double C0=Largo2(U)-R*R;
        if (C0<=0.) return 0.;
        const double B0=Punto(U,V),A0=Largo2(V);
        const double D=B0*B0-A0*C0;
        if (B0>=0. || D<0. || A0<1.e-12) return 1.;
        return std::min(1.,C0/(-B0+std::sqrt(D)));
    }
    static double Borde(P O,P V,P Q,P T)
    {
        const P E=T-Q,H=O-Q;
        const double D=Largo2(E);
        const double Esfera=Entrada(H,V);
        if (D<1.e-12) return Esfera;
        const double U=Punto(H,E)/D,K=Punto(V,E)/D;
        const double Hito=Entrada(H-E*U,V-E*K);
        return (U+K*Hito>=0. && U+K*Hito<=1.) ? std::min(Hito,Esfera):Esfera;
    }
    double Fraccion(P O,P V) const
    {
        // Primer contacto con el desplazamiento del plano o con las tres cápsulas de borde.
        const P N=Cruz(B-A,C-A);
        const double L=std::sqrt(Largo2(N));
        if (L>1.e-9)
        {
            const double D=Punto(N,O-A),Vel=Punto(N,V);
            if ((D>R*L && D+Vel>R*L) || (D< -R*L && D+Vel< -R*L)) return 1.;
            const double T=std::abs(D)<=R*L ? 0. : (std::copysign(R*L,D)-D)/Vel;
            if (T>=0. && T<=1.)
            {
                const P W=O+V*T;
                if (Punto(Cruz(B-A,W-A),N)>=0. && Punto(Cruz(C-B,W-B),N)>=0. && Punto(Cruz(A-C,W-C),N)>=0.)
                    return T;
            }
        }
        return std::min({Borde(O,V,A,B),Borde(O,V,B,C),Borde(O,V,C,A)});
    }
};

struct Contacto
{
    double T=1.;
    int Parte=0;
};

struct Escena
{
    std::vector<Triangulo> Caras;
    std::map<std::pair<int,int>,std::vector<std::uint32_t>> Celdas;
    int Serie=0;
    static int Cell(double D){return int(std::floor(D/100.));}
    void Agregar(P A,P B,P C,int Id)
    {
        const double X0=std::min({A.X,B.X,C.X}),Y0=std::min({A.Y,B.Y,C.Y});
        const double X1=std::max({A.X,B.X,C.X}),Y1=std::max({A.Y,B.Y,C.Y});
        // Se incluyen el acceso por Los Fueros, el pórtico de 0396 y los dos
        // frentes del museo. Los prismas aislados se comprueban sin recorte.
        if (Id<10000 && (X1< -6300 || Y1< -10600 || X0>11500 || Y0>8900)) return;
        for (int I=Cell(X0-R);I<=Cell(X1+R);++I)
        for (int J=Cell(Y0-R);J<=Cell(Y1+R);++J) Celdas[{I,J}].push_back(std::uint32_t(Caras.size()));
        Caras.push_back({A,B,C,Id,0});
    }
    Contacto Barrer(P O,P V)
    {
        Contacto H;
        ++Serie;
        const P Fin=O+V;
        const double X0=std::min(O.X,Fin.X)-R,Y0=std::min(O.Y,Fin.Y)-R,Z0=std::min(O.Z,Fin.Z)-R;
        const double X1=std::max(O.X,Fin.X)+R,Y1=std::max(O.Y,Fin.Y)+R,Z1=std::max(O.Z,Fin.Z)+R;
        for (int I=Cell(X0);I<=Cell(X1);++I)
        for (int J=Cell(Y0);J<=Cell(Y1);++J)
        {
            const auto K=Celdas.find({I,J});
            if (K==Celdas.end()) continue;
            for (auto L:K->second)
            {
                auto& T=Caras[L];
                if (T.Marca==Serie) continue;
                T.Marca=Serie;
                if (std::max({T.A.Z,T.B.Z,T.C.Z})<Z0 || std::min({T.A.Z,T.B.Z,T.C.Z})>Z1 ||
                    std::max({T.A.X,T.B.X,T.C.X})<X0 || std::min({T.A.X,T.B.X,T.C.X})>X1 ||
                    std::max({T.A.Y,T.B.Y,T.C.Y})<Y0 || std::min({T.A.Y,T.B.Y,T.C.Y})>Y1) continue;
                const double U=T.Fraccion(O,V);
                if (U<H.T) H={U,T.Id};
            }
        }
        return H;
    }
};
static Rasante Suelo;
static double Altura(P A){return Suelo.Leer(A).Altura;}

static void Mobiliario(Escena& Logica)
{
    std::ifstream F("Pruebas/UE/prismas.txt");
    int Total=0,Muestra=0,PrismasAltos=0,Triangulos=0,Pruebas=0,Tapas=0;
    assert(F>>Total && Total>=43);
    for (int I=0;I<Total;++I)
    {
        int Id=0,Lote=0,N=0;
        double Base=0.,Alto=0.;
        assert(F>>Id>>Lote>>N>>Base>>Alto);
        assert(Id==10000+I && N>=3 && N<=32 && Alto>=.04 && Alto<=12.);
        std::array<P,64> Puntos{};
        SepGeo::HuellaMueble Planta;
        P Centro{};
        for (int J=0;J<N;++J)
        {
            double E=0.,Y=0.;
            assert(F>>E>>Y);
            P Q=SepGeo::Unreal(E,Y,Base);
            if (Base< -250.) Q.Z=Altura(Q);
            Puntos[J]=Q;
            Puntos[N+J]=Q+P{0.,0.,100.*Alto};
            Centro=Centro+Q*(1./N);
            assert(Planta.Incluir(Q));
        }
        Escena Unico;
        std::vector<std::pair<int,int>> Aristas;
        assert(SepGeo::TriangularPrisma(N,[&](int A,int B,int C)
        {
            assert(std::max({A,B,C})<2*N && std::min({A,B,C})>=0);
            const P S=Puntos[A],T=Puntos[B],U=Puntos[C];
            assert(Largo2(Cruz(T-S,U-S))>1.e-6);
            for (const auto Par: {std::array<int,2>{A,B},std::array<int,2>{B,C},std::array<int,2>{C,A}})
                Aristas.emplace_back(std::min(Par[0],Par[1]),std::max(Par[0],Par[1]));
            Logica.Agregar(S,T,U,Id);
            if (Base>=-250.) Unico.Agregar(S,T,U,Id);
            ++Triangulos;
        }));
        assert(int(Aristas.size())==3*(4*N-4));
        for (const auto& K:Aristas) assert(std::count(Aristas.begin(),Aristas.end(),K)==2);
        if (Base>=-250.)
        {
            assert(Planta.Acotar(Base*100.,(Base+Alto)*100.));
            assert(Planta.Invade(Centro,27.5));
            assert(!Planta.Invade(Centro-P{0.,0.,184.5},27.5));
            assert(!Planta.Invade(Centro+P{0.,0.,100.*Alto+.5},57.));
            ++PrismasAltos;
        }
        if (Base< -250.) continue;
        if (Lote==394) { ++Muestra; assert(Base>100. && N==4); }
        // Un balcón debe detener la cámara por encima y por debajo. El
        // gálibo bajo la losa queda libre si la esfera no alcanza la base.
        for (const double Signo:{-1.,1.})
        {
            const double Nivel=Signo>0. ? Alto*100. : 0.;
            const auto H=Unico.Barrer(Centro+P{0.,0.,Nivel+100.*Signo},P{0.,0.,-200.*Signo});
            assert(H.Parte==Id && std::abs(H.T-.43)<1.e-8);
            ++Tapas;
        }
        for (int J=0;J<N;++J)
        {
            const P A=Puntos[J],B=Puntos[(J+1)%N];
            const P Medio=(A+B)*.5;
            P Perpendicular=Cruz(B-A,{0.,0.,1.});
            Perpendicular=Perpendicular*(100./std::sqrt(Largo2(Perpendicular)));
            if (Punto(Perpendicular,Medio-Centro)<0.) Perpendicular=Perpendicular*(-1.);
            const P Inicio=Medio+Perpendicular,Recorrido=Perpendicular*(-2.);
            const auto H=Unico.Barrer(Inicio+P{0.,0.,Alto*50.},Recorrido);
            assert(H.Parte==Id && std::abs(H.T-.43)<1.e-8);
            for (const double Z:{-R-.05,Alto*100.+R+.05})
                assert(Unico.Barrer(Inicio+P{0.,0.,Z},Recorrido).T==1.);
            Pruebas+=3;
        }
    }
    assert(Muestra==2 && PrismasAltos>=287 && Pruebas>=287*9 && Tapas==2*PrismasAltos);
    std::cout<<"38 OK  Prismas de cámara · "<<Total<<" contornos, "<<Triangulos<<" caras, "
             <<PrismasAltos<<" pares de cotas absolutas. "<<Pruebas<<" barridos horizontales y "
             <<Tapas<<" verticales en aislamiento.\n";
}

static void Preparar(Escena& Logica,Escena& Vista,bool SoloPrismas)
{
    const auto M=Archivo("Content/Datos/Maqueta.spl");
    Logica.Caras.reserve(600000);
    assert(SepGeo::Leer(M.data(),M.size(),[&](const SepGeo::Bloque& B)
    {
        if (B.Id==-1 || B.Id==591) return;
        for (std::uint32_t I=0;I<B.Tri*3;I+=3)
            Logica.Agregar(B.Vertice(B.Indice(I)),B.Vertice(B.Indice(I+1)),B.Vertice(B.Indice(I+2)),B.Id);
    }));
    const auto C=Archivo("Content/Datos/Borde.spl");
    SepGeo::Parche B;
    Datos Omitidas(SepGeo::CeldasLab);
    assert(SepGeo::LeerBorde(C.data(),C.size(),Omitidas.data(),Omitidas.size(),B));
    for (std::uint32_t I=0; I<B.Tri; ++I)
        Logica.Agregar(B.Vertice(B.Indice(I,0)),B.Vertice(B.Indice(I,1)),B.Vertice(B.Indice(I,2)),-3);
    const auto Nube=Archivo("Content/Datos/Suelo2025.spl");
    Suelo.Cargar(Nube,C);
    Mobiliario(Logica);
    if (SoloPrismas) return;
    std::vector<P> V;
    assert(SepGeo::Interpolar(Nube.data(),Nube.size(),[&](P Q){V.push_back(Q);},
        [&](int I,int J,int K){Logica.Agregar(V[I],V[J],V[K],-1);},Omitidas.data()));
    const auto Estudio=Archivo("Content/Datos/Ensayos.spl");
    Vista.Caras.reserve(1400000);
    assert(SepGeo::LeerEnsayo(Estudio.data(),Estudio.size(),[&](const SepGeo::Visual& S)
    {
        if (!SepVista::ProtegeFachada(S.Parte)) return;
        for (std::uint32_t I=0;I<S.Tri*3;I+=3)
            Vista.Agregar(S.Vertice(S.Indice(I)).P,S.Vertice(S.Indice(I+1)).P,S.Vertice(S.Indice(I+2)).P,int(S.Parte));
    }));
}

struct Serie
{
    std::vector<double> Longitudes;
    std::map<int,int> Riesgos;
    P Minimo{};
    double Segundo=0.,Corto=1000.,Cambio=0.,Instante=0.;
    std::size_t Cerca=0,Acortados=0;
    void Anadir(P Pie,double T,double D,int Riesgo)
    {
        if (!Longitudes.empty() && std::abs(Longitudes.back()-D)>Cambio)
        {
            Cambio=std::abs(Longitudes.back()-D);
            Instante=T;
        }
        Longitudes.push_back(D);
        if (D<Corto) {Corto=D;Segundo=T;Minimo=Pie;}
        if (D<64.) ++Cerca;
        if (Riesgo!=0) {++Acortados;++Riesgos[Riesgo];}
    }
    void Imprimir(const char* Nombre)
    {
        const auto M=SepMedir::Resumir(Longitudes.data(),Longitudes.size());
        std::cout<<Nombre<<" · "<<Longitudes.size()<<" muestras · mediana "<<M.Mediana<<" cm · mínimo "<<Corto
                 <<" cm a los "<<Segundo<<" s, EN local "<<Minimo.Y*.01<<' '<<Minimo.X*.01
                 <<" · menores de 64 cm "<<Cerca<<" · mayor cambio "<<Cambio<<" cm a los "<<Instante<<" s";
        if (Acortados) std::cout<<" · acortamientos extra >2 cm "<<Acortados;
        for (const auto& K:Riesgos) std::cout<<" ["<<K.first<<" = "<<K.second<<"]";
        std::cout<<"\n";
    }
};
static double Limitar(double Giro,double Meta,double Paso)
{
    const double Delta=std::atan2(std::sin(Meta-Giro),std::cos(Meta-Giro));
    return Giro+std::clamp(Delta,-Paso,Paso);
}

struct Fotograma
{
    double T=0.,X=0.,Y=0.,VX=0.,VY=0.,Mirada=0.;
    bool Ramal=false,Estrecho=false;
    double Influencia=0.,Estacion=0.,MX=0.,MY=0.,GiroAnimal=0.,Fase=0.,DesdeEntrada=0.;
};
struct Trayectoria
{
    int Ruta=0,Hz=0,Carga=0;
    double Distancia=0.,Mirada=0.,Inclinacion=0.;
    std::vector<Fotograma> Traza;
    bool Leer(std::ifstream& F)
    {
        if (!(F>>Ruta>>Hz>>Carga>>Distancia>>Mirada>>Inclinacion)) return false;
        assert(Ruta>=0 && Ruta<=5 && Carga>=0 && Carga<=2 && (Hz==30 || Hz==60 || Hz==120));
        Fotograma Q;
        while (F>>Q.T && Q.T>0.)
        {
            assert(F>>Q.X>>Q.Y>>Q.VX>>Q.VY>>Q.Mirada>>Q.Ramal>>Q.Estrecho>>Q.Influencia>>Q.Estacion>>Q.MX>>Q.MY>>Q.GiroAnimal>>Q.Fase>>Q.DesdeEntrada);
            assert(std::abs(Q.T*Hz-double(Traza.size()+1))<.001);
            Traza.push_back(Q);
        }
        assert(Q.T<0. && Traza.size()>std::size_t(Hz)*(Ruta>=4?15:90));
        return true;
    }
};

// Referencia de cálculo para contrastar la telemetría de Elvira::RegistrarCuadro.
// El visor real añade inercia, actores y resolución de colisiones de UE.
#include "optica.h"
static std::ofstream Registro;
static void Recorrer(const Trayectoria& G,Escena& Logica,Escena& Vista,bool Reducir)
{
    Serie Original,ConDetalle,Adaptada,Protegida,Paso;
    double DetalleMax=0.,SaltoPaso=0.,InstanteMax=0.;
    double Rumbo=G.Mirada,Incl=-G.Inclinacion-SepVista::AlzarEnTrigo(0.,G.Ruta==0);
    double Seguimiento=0.,Lado=0.,Alterno=0.,Util=-1.,Retoma=0.;
    const double Dt=1./G.Hz;
    const bool Completa=G.Hz==60 && !Reducir;
    P Anterior{};
    Encuadre Control;
    const auto Comienzo=Logica.Serie;
    for (const auto& O:G.Traza)
    {
        const P Pie{O.X,O.Y,0.};
        const P Pivote{Pie.X,Pie.Y,Altura(Pie)+154.};
        const bool HayMula=G.Ruta!=1;
        const P Animal{O.MX,O.MY,HayMula?Altura({O.MX,O.MY,0.}):0.};
        if (HayMula) Control.Figura.Avanzar(Animal,Dt);
        const double Previo=Rumbo;
        Rumbo=HayMula?SepVista::OrientarGuia(Rumbo,O.Mirada,Dt,O.Ramal,
                      SepVista::PresenciaMula(Pie.X,Pie.Y,Animal.X,Animal.Y,Rumbo)):
                      Limitar(Rumbo,O.Mirada,235.*SepVista::Radianes*Dt);
        const double Angular=Util<0. ? 0. : std::clamp((Rumbo-Previo)/Dt,-1.65,1.65);
        const int Sentido=G.Ruta==4?1:(G.Ruta==3 || G.Ruta==5)?-1:0;
        const SepVista::PasoGuiado Portal{O.Influencia,O.Fase,O.DesdeEntrada,Sentido};
        const double Reduccion=Portal.Acortar();
        const double Pendiente=Portal.Inclinacion(12.9*SepVista::Radianes+SepVista::AlzarEnTrigo(O.T,G.Ruta==0),Pivote.Z,G.Distancia+(O.Ramal?102.:0.)-Reduccion);
        Incl=Limitar(Incl,-Pendiente,235.*SepVista::Radianes*Dt);
        const double Peso=HayMula?SepVista::PresenciaMula(Pie.X,Pie.Y,Animal.X,Animal.Y,Rumbo):0.;
        SepVista::Acompanar(Seguimiento,Alterno,Dt,O.Ramal,Util<0.,Peso);
        const double D=G.Distancia+Seguimiento*102.-Reduccion;
        const P Frente{std::cos(Incl)*std::cos(Rumbo),std::cos(Incl)*std::sin(Rumbo),std::sin(Incl)};
        const P Derecha{-std::sin(Rumbo),std::cos(Rumbo),0.};
        const P Brazo=Frente*(-D);
        const double Maximo=26.+118.*Seguimiento;
        const bool Izq=O.Estrecho && std::cos(Rumbo+1.15)>.88;
        if (Completa)
        {
            const std::array<double,3> Pos={Izq?-32.:Maximo,Izq?-18.:.6*Maximo,Izq?0.:.3*Maximo};
            double Mejor=0.;
            for (double Q:Pos) if (Logica.Barrer(Pivote,Brazo+Derecha*Q).T>=1.) {Mejor=Q;break;}
            Lado=SepVista::Amortiguar(Lado,Mejor,Dt,10.);
            const P Deseado=Brazo+Derecha*Lado;
            const double Largo=std::sqrt(Largo2(Deseado));
            const auto H=Logica.Barrer(Pivote,Deseado);
            const auto M=Vista.Barrer(Pivote,Deseado);
            Original.Anadir(Pie,O.T,Largo*H.T,0);
            ConDetalle.Anadir(Pie,O.T,Largo*std::min(H.T,M.T),Largo*(H.T-M.T)>2.?M.Parte:0);
        }
        const bool Mover=O.VX*O.VX+O.VY*O.VY>=.01 || std::abs(Angular)>=.01;
        const auto Sonda=[&](double Q,double T)
        {
            const P Arranque{Pivote.X+O.VX*T,Pivote.Y+O.VY*T,Pivote.Z};
            const double A=Rumbo+Angular*std::min(T,.26);
            const P Futura{std::cos(Incl)*std::cos(A),std::cos(Incl)*std::sin(A),std::sin(Incl)};
            const P Futuro=Futura*(-D)+P{-std::sin(A),std::cos(A),0.}*Q;
            const double Trazado=std::min(Logica.Barrer(Arranque,Futuro).T,Vista.Barrer(Arranque,Futuro).T);
            return HayMula?std::min(Trazado,BarrerCapsulaMula(Arranque,Futuro,Animal)):Trazado;
        };
        const double Limite=SepVista::MargenOptico(D,SepVista::Horizontal(56.,16./9.));
        const bool SalidaLibre=SepVista::FueraDelVano(Portal);
        const double Hombro=Portal.Hombro(SepVista::AnticiparHombro(Seguimiento,Izq,Limite,Mover,Sonda,SalidaLibre));
        Alterno=std::clamp(SepVista::Retomar(Alterno,Hombro,Dt,Retoma,SalidaLibre),-Limite,Limite);
        const double Largo=std::hypot(Alterno,D);
        const double Tope=Sonda(Alterno,0.);
        Adaptada.Anadir(Pie,O.T,Largo*Tope,0);
        Util=SepVista::Longitud(Util,Largo,Dt,Reducir,[&](double T)
        {
            return T==0. ? Tope : Mover ? Sonda(Alterno,T) : 1.;
        });
        assert(Util<=Largo*Tope+.00001 && Util>=0.);
        const auto Camara=Pivote+(Brazo+Derecha*Alterno)*(Util/Largo);
        const double Desplazamiento=Protegida.Longitudes.empty()?0.:std::sqrt(Largo2(Camara-Anterior));
        Anterior=Camara;
        if (Desplazamiento>DetalleMax){DetalleMax=Desplazamiento;InstanteMax=O.T;}
        Protegida.Anadir(Pie,O.T,Util,0);
        const double PK=O.Estacion;
        const bool Encuentro=G.Ruta==0 && (O.T<=4. || (O.T>=45.5 && O.T<=52.));
        if (Encuentro || (G.Ruta>=4 && PK>=16100. && PK<=17700.))
        {
            const double Vel=std::max(.01,std::hypot(O.VX,O.VY));
            Control.Anadir(Camara,Animal,{Pie.X,Pie.Y,Pivote.Z-154.},O.VX/Vel,O.VY/Vel,Rumbo,Incl+Portal.Encuadrar(Util),PK,Desplazamiento,O.GiroAnimal,G.Carga);
        }
        if (Completa && (G.Ruta<4 || G.Carga==1) && Registro.is_open() &&
            (&O==&G.Traza.front() || &O==&G.Traza.back() || Protegida.Longitudes.size()%6==0))
        {
            Registro<<G.Ruta<<","<<O.T<<","<<437250.+Pie.Y*.01<<","<<4572050.+Pie.X*.01
                <<","<<900.+(Pivote.Z-154.)*.01<<","<<437250.+Camara.Y*.01
                <<","<<4572050.+Camara.X*.01<<","<<900.+Camara.Z*.01<<","<<Util<<","<<PK*.01<<"\n";
        }
        if ((G.Ruta==0 || G.Ruta>=3) && PK>=16100. && PK<=17700.)
        {
            SaltoPaso=std::max(SaltoPaso,Desplazamiento);
            Paso.Anadir(Pie,O.T,Util,0);
        }
    }
    if (G.Ruta>=4)
    {
        Control.Resumen(G,Reducir,Paso.Corto,Paso.Cambio);
        return;
    }
    if (G.Ruta==0)
    {
        std::cout<<"   Encuentro "<<G.Hz<<" Hz "<<(Reducir?"reducido":"normal")<<" n="<<Control.N
            <<" salto="<<Control.Salto<<" altura="<<Control.OjoMin<<"/"<<Control.OjoMax
            <<" ojo_mula_xy="<<Control.AnimMin<<" ojo_mula_z="<<Control.MargenMin
            <<" pie_grados="<<Control.BajoMin<<" choques="<<Control.Choque<<" cortes="<<Control.Recorte
            <<" oculta="<<Control.Oculta<<" cara_fig="<<Control.CaraMalla<<" pecho_fig="<<Control.PechoMalla<<"\n";
    }
    const char* Nombres[]={"Trigo al Museo","Subida y regreso","Porte S2","Retorno Azogue"};
    std::cout<<Nombres[G.Ruta]<<" "<<G.Hz<<" Hz"<<(Reducir?" · sin retardo":"")<<"\n";
    if (Completa)
    {
        Original.Imprimir("Envolvente");
        ConDetalle.Imprimir("Envolvente y estudios");
        Adaptada.Imprimir("Estudios y hombro adaptado");
    }
    Protegida.Imprimir("Anticipación y salida suave");
    std::cout<<"   Mayor desplazamiento espacial "<<DetalleMax<<" cm a los "<<InstanteMax<<" s. "
             <<double(Logica.Serie-Comienzo)/G.Traza.size()<<" previsiones geométricas por muestra.\n";
    if (!Paso.Longitudes.empty())
        std::cout<<"   Azogue 161 a 177 m · mínimo "<<Paso.Corto<<" cm, máximo cambio de brazo "<<Paso.Cambio
                 <<" cm, desplazamiento espacial máximo "<<SaltoPaso<<" cm.\n";
    assert(Adaptada.Corto>0.);
    // En las rutas largas se protege también el codo de salida de la plaza
    // (instante de control 33,2 s), sin asociar ningún ajuste a ese lugar.
    assert(Protegida.Cambio*G.Hz<=400.);
}

int main(int Cantidad,char** Argumentos)
{
    const Triangulo Test{{-100,-100,0},{100,-100,0},{0,100,0},0,0};
    assert(std::abs(Test.Fraccion({0,0,100},{0,0,-200})-.43)<1.e-8);
    assert(Test.Fraccion({0,0,15},{10,0,0})==1.);
    assert(Test.Fraccion({0,0,13},{10,0,0})==0.);
    assert(std::abs(Test.Fraccion({0,-114,100},{0,0,-200})-.5)<1.e-8);
    assert(std::abs(Test.Fraccion({0,114,100},{0,0,-200})-.5)<1.e-8);
    std::cout<<std::fixed<<std::setprecision(3);
    Escena Logica,Vista;
    const bool Corto=Cantidad==2 && std::string(Argumentos[1])=="--prismas";
    Preparar(Logica,Vista,Corto);
    if (Corto) return 0;
    assert(Cantidad>=2);
    std::cout<<std::unitbuf<<"Sonda de 14 cm. Prueba geométrica, sin UE ni renderizado.\n"
             <<"Se incluyen SPL1, LDR1, BOR1 y los prismas de mobiliario. Se compara con VIS1 de arquitectura, sin coches, árboles, firmes ni cierres enterrados.\n"
             <<"El giro y la velocidad provienen de la marcha en planta. Todos los recorridos con mula incluyen su cápsula móvil. Se omiten los demás cuerpos, el retardo del brazo y la respuesta del controlador.\n";
    std::cout<<"Encuentro de 0 a 4 s y de 45,5 a 52 s. Cruces cortos del PK 161 al 177 m. Distancias en cm, tiempos en s, PK en m, ángulos en grados. "
             <<"Los campos cara y pecho usan la cápsula. El sufijo _fig indica prueba con las mallas animadas.\n";
    std::ifstream F(Argumentos[1]);
    assert(F);
    Trayectoria G;
    int N=0;
    const bool Muestra=Cantidad>=3 && std::string(Argumentos[2])=="--muestra";
    const bool PasoSolo=Muestra || (Cantidad>=3 && std::string(Argumentos[2])=="--paso");
    const bool Rapida=Cantidad>=3 && std::string(Argumentos[2])=="--rapida";
    const int Entrada=Rapida || PasoSolo?3:2;
    if (Cantidad>Entrada)
    {
        assert(Cantidad==Entrada+2 && std::string(Argumentos[Entrada])=="--registro");
        Registro.open(Argumentos[Entrada+1]);
        assert(Registro);
        Registro<<std::fixed<<std::setprecision(5)
            <<"ruta,s,este_m,norte_m,cota_pies_m,camara_este_m,camara_norte_m,camara_cota_m,brazo_cm,pk_m\n";
    }
    while (G.Leer(F))
    {
        if (Muestra && (G.Hz!=60 || G.Carga!=1)) {++N;G={};continue;}
        if ((!PasoSolo || G.Ruta>=4) && (!Rapida || G.Hz==60)) Recorrer(G,Logica,Vista,false);
        if (!Rapida && !Muestra && (G.Ruta>=4 || (!PasoSolo && G.Hz==60))) Recorrer(G,Logica,Vista,true);
        ++N;
        G={};
    }
    assert(N==30 && F.eof());
    if (Registro.is_open()){Registro.close();assert(Registro);}
}
