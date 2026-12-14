// Mismas estaciones y desplazamientos de raíz que medir_apoyo.mjs.
// El cálculo de las extremidades y la lectura de la malla pertenecen a UE.
#include "Nucleo/Recorte.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Zancada.h"
#include <cassert>
#include <iostream>
#include <fstream>
#include <iterator>
#include <array>

using P=SepGeo::Posicion;
using Datos=std::vector<std::uint8_t>;
static Datos Leer(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}
static P Interpolar(P A,P B,double K)
{
    return {A.X+(B.X-A.X)*K,A.Y+(B.Y-A.Y)*K,A.Z+(B.Z-A.Z)*K};
}
static P SobreEje(double S,double D)
{
    // Perfil de medicion_desembarco.json, X norte e Y este en cm.
    constexpr double N=.4158885145348707,E=-.9094156054730854;
    return {3987.+100.*((S-92.829977)*N+D*E),-6007.+100.*((S-92.829977)*E-D*N),0.};
}

int main()
{
    std::cout<<std::unitbuf;
    const auto Nube=Leer("Content/Datos/Suelo2025.spl"),Borde=Leer("Content/Datos/Borde.spl");
    const auto F=Leer("Content/Datos/Figuras.spl"),M=Leer("Content/Datos/Movimientos.spl");
    const auto Presentacion=Leer("Content/Datos/Recorte.spl");
    SepGeo::Parche Perfil;
    SepGeo::Recorte R;
    SepGeo::Muestreo Marcha;
    SepTabicas::Contacto Visible;
    SepGeo::Visual Elvira;
    SepGeo::Ciclo Clip;
    Datos Huecos(SepGeo::CeldasLab),Tapadas(SepGeo::CarasLab);
    assert(SepGeo::LeerBorde(Borde.data(),Borde.size(),Huecos.data(),Huecos.size(),Perfil));
    assert(SepGeo::LeerRecorte(Presentacion.data(),Presentacion.size(),Tapadas.data(),Tapadas.size(),R));
    assert(!SepGeo::LeerRecorte(Presentacion.data(),Presentacion.size()-1,Tapadas.data(),Tapadas.size(),R));
    assert(Marcha.Preparar(Perfil));
    assert(R.Escalones.Compatible(Perfil) && Visible.Preparar(R.Escalones));
    assert(SepGeo::Interpolar(Nube.data(),Nube.size(),[&](P Q){Marcha.Anotar(Q);},[](int,int,int){}));
    assert(SepGeo::LeerEnsayo(F.data(),F.size(),[&](const auto& V){if(V.Parte==15)Elvira=V;},true));
    assert(SepGeo::LeerCiclos(M.data(),M.size(),[&](const auto& V){if(V.Modelo==15)Clip=V;}));
    const auto Fisica=[&](P Q){double Z=0.;assert(Marcha.Medir(Q,Z));return Z;};
    const auto Cota=[&](P Q){double Z=0.;return Visible.Medir(Q,Z)?Z:Fisica(Q);};
    assert(Clip.N==Elvira.N && Clip.N>3000);
    const auto& V=R.Escalones.Malla;
    int Doble=0,Caras=0;
    double Salto=0.;
    for (std::uint32_t I=0;I<V.Tri;++I)
    {
        const P A=V.Vertice(V.Indice(I,0)),B=V.Vertice(V.Indice(I,1)),C=V.Vertice(V.Indice(I,2));
        if (V.Indice(I,3)==0)
        {
            const auto Q=Interpolar(Interpolar(A,B,.5),C,1./3.);
            assert(std::abs(Cota(Q)-Q.Z)<1.e-5);
            ++Caras;
        }
        else for (auto U:{A,B,C})for (auto W:{A,B,C})if (U.X==W.X && U.Y==W.Y && U.Z>W.Z)
        {
            assert(std::abs(Cota(U)-U.Z)<1.e-5);
            ++Doble;
            Salto=std::max(Salto,U.Z-W.Z);
        }
    }
    assert(Caras==5002 && Doble>150);
    std::cout<<"129 OK  TAB1 · "<<Caras<<" centros y "<<Doble<<" pares verticales con apoyo superior, "
             <<"altura máxima "<<Salto<<" cm. Las 898 caras del perfil de control siguen en BOR1.\n";
    int Poses=0,Huellas=0,Elevadas=0,Antes=0,Despues=0;
    double PeorAntes=0.,PeorDespues=0.,Alza=0.;
    const double Yaw=std::atan2(-.9094156054730854,.4158885145348707);
    const auto Ensayo=[&](SepPaso::Zancada& Paso,double S,double D,double Rumbo,int K,bool Andando)
    {
        ++Poses;
        auto Pie=SobreEje(S,D);
        Pie.Z=Fisica(Pie);
        const auto Cos=std::cos(Rumbo),Sen=std::sin(Rumbo);
        const auto Mundo=[&](P Q){return P{Pie.X+Q.X*Cos-Q.Y*Sen,Pie.Y+Q.X*Sen+Q.Y*Cos,Pie.Z+Q.Z};};
        const double Distancia=K>0 && Andando?115./60.:0.;
        const double Peso=Andando?std::min(1.,.1*(K+1)):0.;
        Paso.Avanzar(Distancia,Andando?115.:0.,1./60.,true,Clip.Velocidad*Clip.Duracion);
        for (int I=0;I<2;++I)
        {
            const auto Modo=Paso.Momento(I);
            const auto J=I?9u:7u;
            const auto Postura=Clip.Pose(J,Modo.Fase,float(Peso));
            const auto Inicio=Clip.Inicio(J),N=Clip.Cantidad(J);
            const auto Bota=[&](std::uint32_t L)
            {
                const auto Q=Elvira.Vertice(Inicio+L).P;
                return Postura.Aplicar(Q.X,Q.Y,Q.Z,true);
            };
            assert(N==72);
            P Centro{};double Eje=0.;
            for (std::uint32_t L=0;L<N;++L)
            {
                const auto Q=Bota(L);
                Centro.X+=Q.X/N;Centro.Y+=Q.Y/N;Centro.Z+=Q.Z/N;
                Eje+=Elvira.Vertice(Inicio+L).P.X/N;
            }
            const auto Suela=Paso.Alinear(I,Centro,Eje,Peso,Pie,Rumbo,Cota);
            P Aro[12];
            P Baricentro{};
            for (int L=0;L<12;++L)
            {
                assert(std::abs(Elvira.Vertice(Inicio+L).P.Z)<.00001);
                const auto Q=Mundo(Suela.Aplicar(Bota(L)));
                Aro[L]=Q;
                Baricentro.X+=Q.X/12.;Baricentro.Y+=Q.Y/12.;Baricentro.Z+=Q.Z/12.;
            }
            const double Corregir=Visible.Despejar(Aro);
            Elevadas+=Corregir>.1;
            Alza=std::max(Alza,Corregir);
            double Maximo=0.;
            for (int L=0;L<12;++L) for (int H=0;H<3;++H)for(int G=1;G<=4;++G)
            {
                const auto Q=Interpolar(Baricentro,Interpolar(Aro[L],Aro[(L+1)%12],H/3.),G/4.);
                Maximo=std::max(Maximo,Cota(Q)-Q.Z);
                ++Huellas;
            }
            Antes+=Maximo>.1;
            Despues+=Maximo-Corregir>.1;
            PeorAntes=std::max(PeorAntes,Maximo);
            PeorDespues=std::max(PeorDespues,Maximo-Corregir);
            for(auto& Vertice:Aro) Vertice.Z+=Corregir;
            assert(Visible.Despejar(Aro)<1.e-6);
        }
    };
    // Centros de los fragmentos de Prueba_visible.json, sin extrapolarlos
    // a otros cantos ni modificar la pendiente del itinerario continuo.
    constexpr double Secuencias[][2]={
        {78.5737364481595,1.2254890803897123},{80.57433877511235,1.3791959544417747},
        {82.60889643029911,1.2635565939382518},{84.47881425180327,.4050728047732104},
        {86.60883789698448,1.5042886789043162}};
    for (const auto& S:Secuencias)for(int Sentido:{1,-1})
    {
        const double Giro=Yaw+(Sentido<0?SepPaso::DosPi*.5:0.);
        for(int L=-18;L<=18;++L)
        {
            SepPaso::Zancada Quieta;
            Ensayo(Quieta,S[0]+.02*L,S[1],Giro,0,false);
        }
        SepPaso::Zancada Caminando;
        for(int L=0;L<=84;++L)Ensayo(Caminando,S[0]+Sentido*(L-42)*1.15/60.,S[1],Giro,L,true);
    }
    SepPaso::Zancada Parada;
    Ensayo(Parada,78.665,1.16,Yaw-std::atan2(.09,1.8),0,false);
    std::cout<<"   Botas · "<<Poses<<" poses de raíz, "<<Huellas<<" sondas, "<<Elevadas<<" apoyos corregidos. "
             <<"Alza máxima "<<Alza<<" cm. Penetración >1 mm de "<<Antes<<" a "<<Despues
             <<" botas. Máximos "<<PeorAntes*10<<" y "<<PeorDespues*10<<" mm.\n";
    assert(Poses==1221 && Huellas==351648 && Antes>0 && !Despues && PeorDespues<.1 && Alza<24.);
    std::cout<<"130 OK  Subida · dos sentidos, marcha y parada en los cinco cantos. Corrección local de las suelas en cm. Sin mover la raíz ni el ojo.\n";
}
