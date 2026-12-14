// Geometría efectiva en la cámara portátil y líneas hacia los objetos estáticos.
// No simula la respuesta de las cápsulas móviles ni el dibujo de la interfaz de Unreal.
#include "Nucleo/Rotulo.h"
#include "territorio.h"
#include <sstream>
#include <string>

using S=Sep::Sitio;
using Rayo=SepRotulo::Rayo;
using Grupo=SepRotulo::Grupo;

struct Lineas
{
    std::vector<const Superficie*> Capas;
    std::vector<Grupo> Cajas;
    void Anadir(const std::vector<Superficie>& Lotes)
    {
        for (const auto& M:Lotes)
        {
            SepRotulo::Agrupar(int(Capas.size()),int(M.Indices.size()),
                [&](int I){return M.Vertices[M.Indices[I]];},[&](Grupo G){Cajas.push_back(G);});
            Capas.push_back(&M);
        }
    }

    std::pair<Id,double> Limite(Rayo R,bool SinCajas=false) const
    {
        Id Pieza=0;
        double T=2.;
        for (const auto& G:Cajas)
        {
            if (!SinCajas && !G.Cruza(R)) continue;
            const auto& M=*Capas[G.Componente];
            const double F=G.PrimeraCara(R,[&](int I){return M.Vertices[M.Indices[I]];});
            if (F<T) { Pieza=M.Pieza; T=F; }
        }
        const P V=SepRotulo::Resta(R.B,R.A);
        return {Pieza,Pieza?4.+T*std::sqrt(SepRotulo::Dot(V,V)):0.};
    }
};

static void ControlBasico()
{
    const P A{-20,-20,0},B{20,-20,0},C{0,20,0};
    const Rayo R{{0,0,-12},{0,0,12}};
    assert(R.Fraccion(A,B,C)==.5 && R.Fraccion(C,B,A)==.5);
    assert(R.Fraccion(A,B,A)>1.);
    const Rayo Lejos{{0,0,-24},{0,0,-12}},Limite{{0,0,-12},{0,0,0}};
    assert(Lejos.Fraccion(A,B,C)>1. && Limite.Fraccion(A,B,C)>1.);
    const Grupo G{{-20,-20,0},{20,20,0},0,0,3};
    assert(G.Cruza(R) && G.Cruza(Limite) && !G.Cruza(Lejos));
    assert(!G.Cruza({{21,0,-12},{21,0,12}}));
    int N=0;
    for (int I=0;I<Sep::Id(S::Descanso);++I)
    {
        for (int Cortar:{0,1,2})
        {
            N=0;
            const bool Ver=SepRotulo::NombreVisible(S(I),{0,0,165},{200,0,0},[&](Rayo D){
                ++N;
                const double Z=N==1?SepRotulo::Alturas(S(I)).Alto:SepRotulo::Alturas(S(I)).Medio;
                assert(std::abs(std::hypot(D.A.X,D.A.Z-165)-4.)<1.e-10);
                assert(std::abs(std::hypot(D.B.X-200.,D.B.Z-Z)-1.8)<1.e-10);
                return N!=Cortar;
            });
            assert(Ver==(Cortar==0) && N==(Cortar==1?1:2));
        }
    }
    assert(!SepRotulo::NombreVisible(S::Cuenta,{0,0,160},{0,0,0},[](Rayo){return true;}));
    assert(!SepRotulo::NombreVisible(S::Escena,{0,0,165},{200,0,0},[](Rayo){return true;}));
}

int main()
{
    ControlBasico();
    Territorio Mundo;
    Mundo.Preparar();
    Lineas Vista;
    Vista.Anadir(Mundo.Compartida);
    Vista.Anadir(Mundo.Detalle);
    Vista.Anadir(Mundo.Vegetacion);
    std::map<std::string,S> Fijos={{"ines",S::Ines},{"grano",S::Grano},{"huellas",S::Huellas},
        {"martin",S::Martin},{"yusuf",S::Yusuf},{"sol",S::Sol},{"corral",S::Corral},
        {"domingo",S::Domingo},{"cuenta",S::Cuenta}};
    std::map<S,P> Apoyos;
    std::ifstream Lugar("Pruebas/UE/implantacion.csv");
    std::string Fila;
    assert(std::getline(Lugar,Fila));
    while (std::getline(Lugar,Fila))
    {
        std::replace(Fila.begin(),Fila.end(),';',' ');
        std::istringstream Valores(Fila);
        std::string Nombre;
        double E=0.,N=0.;
        assert(Valores>>Nombre>>E>>N);
        const auto It=Fijos.find(Nombre);
        if (It==Fijos.end()) continue;
        P Pie=Mundo.Ojo(SepGeo::Unreal(E,N,0.));
        Pie.Z-=165.;
        Apoyos[It->second]=Pie;
    }
    assert(Apoyos.size()==Fijos.size());
    std::ifstream Registro("Pruebas/UE/Control.csv");
    assert(std::getline(Registro,Fila));
    int Pares=0,Ocultos=0,Uno=0,Cerca=0,Cuenta=0,CercaCuenta=0,Muestra=0,Umbrales=0;
    std::map<S,std::pair<P,bool>> Anterior;
    while (std::getline(Registro,Fila))
    {
        std::replace(Fila.begin(),Fila.end(),',',' ');
        std::istringstream Valores(Fila);
        int Ruta=0;
        double T=0.,E=0.,N=0.,Z=0.,O=0.,L=0.,H=0.;
        assert(Valores>>Ruta>>T>>E>>N>>Z>>O>>L>>H);
        if (Ruta!=0) continue;
        const P Elvira=SepGeo::Unreal(E-437250.,N-4572050.,Z-900.);
        const P Lente=SepGeo::Unreal(O-437250.,L-4572050.,H-900.);
        for (const auto& [Sitio,Pie]:Apoyos)
        {
            const double Distancia=std::hypot(Elvira.X-Pie.X,Elvira.Y-Pie.Y);
            if (Distancia>=1500.) continue;
            std::array<std::pair<Id,double>,2> Rayos{};
            int I=0;
            const bool Prueba=Sitio==S::Cuenta && std::abs(T-97.50)<1.e-5;
            assert(SepRotulo::NombreVisible(Sitio,Lente,Pie,[&](Rayo R){
                Rayos[I]=Vista.Limite(R);
                if (Prueba) assert(Rayos[I]==Vista.Limite(R,true));
                ++I;
                return true;
            }) && I==2);
            const bool Tapado=Rayos[0].first || Rayos[1].first;
            I=0;
            assert(SepRotulo::NombreVisible(Sitio,Lente,Pie,[&](Rayo){return !Rayos[I++].first;})==!Tapado);
            // Los tiempos del CSV distan 0,10 s. En cada transición se busca
            // una pose intermedia donde solo uno de los dos anclajes asoma.
            auto Previo=Anterior.find(Sitio);
            if (Previo!=Anterior.end() && Previo->second.second!=Tapado)
            {
                auto V=Previo->second.first;
                auto W=Lente;
                for (int J=0;J<18;++J)
                {
                    const P Q{.5*(V.X+W.X),.5*(V.Y+W.Y),.5*(V.Z+W.Z)};
                    int Impactos=0;
                    assert(SepRotulo::NombreVisible(Sitio,Q,Pie,[&](Rayo R){
                        Impactos+=bool(Vista.Limite(R).first);
                        return true;
                    }));
                    if (Impactos==1)
                    {
                        assert(!SepRotulo::NombreVisible(Sitio,Q,Pie,[&](Rayo R){return !Vista.Limite(R).first;}));
                        ++Umbrales;
                        break;
                    }
                    if (bool(Impactos)==Tapado) W=Q;
                    else V=Q;
                }
            }
            Anterior[Sitio]={Lente,Tapado};
            ++Pares;
            Ocultos+=Tapado;
            Uno+=bool(Rayos[0].first)!=bool(Rayos[1].first);
            Cerca+=Distancia<=265. && !Tapado;
            if (Sitio==S::Cuenta)
            {
                Cuenta+=Tapado;
                CercaCuenta+=Distancia<=265. && !Tapado;
            }
            if (Prueba)
            {
                ++Muestra;
                std::cout<<"   Cuenta, 97,50 s · distancia de Elvira "<<Distancia*.01<<" m. Alto y medio";
                for (const auto& [Pieza,Metros]:Rayos) std::cout<<" · código "<<Pieza<<" a "<<Metros*.01<<" m";
                std::cout<<"\n";
                assert(Distancia>265. && Tapado);
                assert(Rayos[0].first==5591 && Rayos[1].first==5591);
            }
        }
    }
    assert(Pares>500 && Muestra==1 && Cuenta>0 && Cerca>0 && CercaCuenta>0 && Umbrales>0);
    std::cout<<"81 OK  Dos anclajes · "<<Pares<<" pares desde la lente, "<<Ocultos<<" con obstáculo, "
             <<Uno<<" en un solo rayo. "<<Cerca<<" despejados a ≤2,65 m, "<<CercaCuenta
             <<" de Cuenta. "<<Umbrales<<" transiciones interpoladas con una sola visual libre. "
             <<"Geometría fija del ensayo sin vehículos.\n";
}
