#pragma once
#include "Traslado.h"
#include <cstdint>
#include <iterator>

namespace SepPorte::Prenda
{
    // Los puños y dedos no dependen de la torsión de la manga. Su
    // triángulo de contacto se calcula en el espacio local del antebrazo.
    struct Punto
    {
        P Local;
        double Hilo[4];
        std::uint8_t R,G,B;
    };
    #include "PatronPorte.inl"

    constexpr unsigned Contorno=16,Filas=34,Manga=Contorno*Filas,Mano=368;
    constexpr unsigned PorLado=Manga+Mano,Total=PorLado*2;
    constexpr unsigned Indices=std::size(Triangulos);
    static_assert(Total==std::size(Puntadas) && Indices==10752);

    // Dos rotaciones de menor amplitud evitan el cambio repentino de eje
    // al levantar el codo por encima del hombro. La mano sigue en su sitio.
    inline Q Orientar(P Dir,double Lado,double Inclina,bool DesdeCarro)
    {
        const P Abajo{0.,0.,-1.};
        const Q Directa=Q::Llevar(Abajo,Dir);
        if (!DesdeCarro || Inclina<=.09) return Directa;
        const P Intermedia{.573576436351046,.8191520442889918*Lado,0.};
        const Q Desvio=Q::Llevar(Intermedia,Dir)*Q::Llevar(Abajo,Intermedia);
        return Q::Interpolar(Directa,Desvio,Fase(Dir.Z,-.4,1.)*Fase(Inclina,.09,.39));
    }

    // De la bocamanga al hombro. Cada hilera conserva el hilo del patrón,
    // aunque la tela se comprima dentro del codo y se redondee por fuera.
    template<typename F>
    inline void Posar(const Marco* Grupo,F Vertice)
    {
        constexpr double Antebrazo[]={21.6,19.3,16.8,14.9,12.8,11.1,9.6,8.4,7.7};
        constexpr double Brazo[]={7.7,8.7,9.9,11.1,13.,14.9,16.8,18.7,20.5,22.2,23.9,25.5,27.,28.4,29.8,31.3};
        constexpr P Abajo{0.,0.,-1.},Codo{0.,0.,-28.5};
        for (unsigned I=0;I<2;++I)
        {
            const unsigned Base=I*PorLado;
            const auto& Superior=Grupo[2+I*2];
            const auto& Bajo=Grupo[3+I*2];
            const Q Relativo=Superior.Giro.Inversa()*Bajo.Giro;
            const P Dir=Relativo.Rotar(Abajo);
            const double Alfa=std::acos(std::clamp(Producto(Abajo,Dir),-1.,1.));
            const P Axial=Cruz(Abajo,Dir);
            const P Eje=Producto(Axial,Axial)<1.e-10?P{0.,-1.,0.}:Uni(Axial);
            const P Interior=Cruz(Eje,Abajo);
            const double Radio=std::min(7.1,1.8/std::max(1.e-6,1./std::max(.01,std::cos(Alfa*.5))-1.));
            const double Tangente=Radio*std::tan(Alfa*.5);
            const P Centro=Codo-Abajo*Tangente+Interior*Radio;
            const P Orilla=Relativo.Rotar({0.,I?1.5:-1.5,0.});
            for (unsigned J=0;J<Filas;++J)
            {
                const bool Doblez=J>=9 && J<18;
                const double Fila=Doblez?double(J-9)/8.:0.;
                const double Angulo=J<9?Alfa:Doblez?Alfa*(1.-Fila):0.;
                const Q Giro=Q::Eje(Eje,Angulo);
                const P Normal=Giro.Rotar(Interior);
                double Flexion=1.;
                P Origen;
                if (Doblez) Origen=Centro-Interior*(Radio*std::cos(Angulo))+Abajo*(Radio*std::sin(Angulo));
                else
                {
                    const double Largo=J<9?Antebrazo[J]:Brazo[J-18];
                    const double Ajuste=Largo+(Tangente-5.8)*Fase(Largo,14.,6.);
                    Origen=Codo+(J<9?Dir:Vertical)*Ajuste;
                    if (J<9) Origen=Origen+Orilla*Fase(Ajuste,8.6,19.2);
                    Flexion=Fase(Largo,15.1,5.9);
                }
                for (unsigned K=0;K<Contorno;++K)
                {
                    const unsigned Indice=Base+J*Contorno+K;
                    const auto& H=Puntadas[Indice].Hilo;
                    const double Onda=100.*(1.+.035*std::cos(10.*Pi*K/Contorno+J*.67));
                    P V=Giro.Rotar({-H[2]*Onda,H[0]*Onda,0.});
                    const double R=Producto(V,Normal);
                    if (R>0.)
                    {
                        const double Factor=Flexion*Sat((6.7-Radio)/5.7)*Sat(R/5.);
                        V=V-Normal*(std::max(0.,R-.83*Radio)*Factor);
                    }
                    else if (Doblez) V=V-Normal*(1.1*std::sin(Fila*Pi)*Sat(-R/5.)*Sat(Alfa/1.26));
                    Vertice(Indice,Superior.Mundo(V+Origen));
                }
            }
            for (unsigned K=Base+Manga;K<Base+PorLado;++K) Vertice(K,Bajo.Mundo(Puntadas[K].Local));
        }
    }
}
