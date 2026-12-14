#pragma once
#include "visuales.h"
// El cuerpo en ACalle tiene radio 57 cm, semialtura 77 cm y centro 77 cm
// sobre el terreno. Se suma el radio de barrido para medir el primer contacto.
static double BarrerCapsulaMula(P Origen,P Vector,P Animal,double Sonda=14.)
{
    const P V=Origen-Animal;
    const double Radio=57.+Sonda;
    double Contacto=1.;
    const auto Raiz=[&](P A,P D)
    {
        const double C=Largo2(A)-Radio*Radio;
        if (C<=0.) return 0.;
        const double B=Punto(A,D),K=Largo2(D),Resto=B*B-K*C;
        if (K<=1.e-10 || B>0. || Resto<0.) return 1.;
        return std::clamp((-B-std::sqrt(Resto))/K,0.,1.);
    };
    for (double Extremo:{57.,97.})
        Contacto=std::min(Contacto,Raiz(V-P{0.,0.,Extremo},Vector));
    const double Cilindro=Raiz({V.X,V.Y,0.},{Vector.X,Vector.Y,0.});
    const double Z=V.Z+Vector.Z*Cilindro;
    return Z>=57. && Z<=97.?std::min(Contacto,Cilindro):Contacto;
}

struct Encuadre
{
    double OjoMin=1.e7,OjoMax=0.,AnimMin=1.e7,MargenMin=1.e7;
    double BajoMin=1.e7,PkAnim=0.,PkBajo=0.,Distancia=1.e7,Salto=0.;
    int N=0,Recorte=0,Choque=0,Tapada=0,Interpuesta=0,CaraMalla=0,PechoMalla=0;
    int Proxima=0,Oculta=0;
    double AlturaCerca=1.e7,VerticalCerca=1.e7,CabezaCerca=1.e7;
    MulaEnVista Figura;
    void Anadir(P Camara,P Animal,P Elvira,double FrenteX,double FrenteY,double Rumbo,double Incl,
                double PK,double Movimiento,double GiroAnimal,int Carga)
    {
        ++N;
        const double Horizontal=std::hypot(Camara.X-Animal.X,Camara.Y-Animal.Y);
        const double H=Camara.Z-Altura(Camara);
        OjoMin=std::min(OjoMin,H);
        OjoMax=std::max(OjoMax,H);
        if (Horizontal<AnimMin) { AnimMin=Horizontal;PkAnim=PK; }
        MargenMin=std::min(MargenMin,Camara.Z-Animal.Z);
        Salto=std::max(Salto,Movimiento);
        const P Pie{Elvira.X-FrenteX*43.,Elvira.Y-FrenteY*43.,0.};
        const P Izq{Pie.X,Pie.Y,Altura(Pie)};
        const P Arriba{-std::sin(Incl)*std::cos(Rumbo),-std::sin(Incl)*std::sin(Rumbo),std::cos(Incl)};
        const P Frente{std::cos(Incl)*std::cos(Rumbo),std::cos(Incl)*std::sin(Rumbo),std::sin(Incl)};
        const double Fuga=std::atan2(Punto(Arriba,Izq-Camara),Punto(Frente,Izq-Camara))/SepVista::Radianes;
        if (28.+Fuga<BajoMin) { BajoMin=28.+Fuga;PkBajo=PK; }
        if (Fuga< -28.) ++Recorte;
        if (H<14. || BarrerCapsulaMula(Camara,{},Animal,13.99)<1.) ++Choque;
        // Ejes de línea de vista al rostro y al pecho de Elvira. Las cifras
        // expresan interposición geométrica de la cápsula, no oclusión de píxeles.
        const auto Cabeza=Elvira+P{0.,0.,155.};
        const auto Pecho=Elvira+P{0.,0.,115.};
        if (BarrerCapsulaMula(Camara,Cabeza-Camara,Animal,0.)<1.) ++Tapada;
        if (BarrerCapsulaMula(Camara,Pecho-Camara,Animal,0.)<1.) ++Interpuesta;
        Figura.Situar(GiroAnimal,Carga);
        if (Horizontal<128.)
        {
            ++Proxima;
            AlturaCerca=std::min(AlturaCerca,Camara.Z-Animal.Z);
            for (int I=0;I<3;++I)
            {
                if (I && I<3-Carga) continue;
                for (const auto& Vertice:Figura.Vertices[I]) VerticalCerca=std::min(VerticalCerca,Camara.Z-Vertice.Z);
            }
            const double D=std::sqrt(Largo2(Camara-Figura.Testera));
            CabezaCerca=std::min(CabezaCerca,D);
            if (SepVista::OcultaMula(Horizontal,Camara.Z-Animal.Z,D)) ++Oculta;
        }
        CaraMalla+=Figura.Corta(Camara,Cabeza,Carga);
        PechoMalla+=Figura.Corta(Camara,Pecho,Carga);
        Distancia=std::min(Distancia,std::sqrt(Largo2(Camara-Cabeza)));
    }
    void Resumen(const Trayectoria& G,bool Reducir,double Corto,double Cambio) const
    {
        std::cout<<"Paso "<<(G.Ruta==4?"ida":"vuelta")<<" carga="<<G.Carga<<" "<<G.Hz<<" Hz "
                 <<(Reducir?"reducido":"normal")<<" n="<<N<<" brazo="<<Corto<<" variacion="<<Cambio
                 <<" salto="<<Salto<<" altura="<<OjoMin<<"/"<<OjoMax<<" ojo_mula_xy="<<AnimMin<<" pk="<<PkAnim*.01
                 <<" ojo_mula_z="<<MargenMin<<" pie_grados="<<BajoMin<<" pk="<<PkBajo*.01
                 <<" proxima="<<Proxima<<" altura_cerca="<<(Proxima?AlturaCerca:0.)<<" vertical_cerca="<<(Proxima?VerticalCerca:0.)<<" cabeza_cerca="<<(Proxima?CabezaCerca:0.)<<" oculta="<<Oculta
                 <<" cortes="<<Recorte<<" choques="<<Choque<<" cara="<<Tapada<<" pecho="<<Interpuesta<<" cara_fig="<<CaraMalla<<" pecho_fig="<<PechoMalla<<"\n";
        assert(N>8*G.Hz);
    }
};
