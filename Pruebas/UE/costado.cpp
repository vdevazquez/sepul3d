// Disposiciones autorizadas por World. La elección del recorrido, las
// transformaciones articulares y la lente se vuelven a calcular en C++.
#include "Nucleo/Cascos.h"
#include "mallas_porte.h"
#include <iostream>
#include <string>

namespace
{
    using namespace SepPorte;
    using namespace SepEnsayoPatio;
    struct Prueba
    {
        Banco Datos;
        Cascos H;
        std::vector<SepGeo::EjeAnimal> Escaleras;
        int Total=0,Desplazados=0,Muestras=0,Pivotes=0,Mal=0,Ensayos=0,Choques=0;
        double MayorOjo=0.,MayorGiro=0.,MayorPie=0.,MayorDesvio=0.,MayorTiempo=0.;
        double MayorPosicion[18]{},MayorAngular[18]{};
        Prueba()
        {
            assert(H.Preparar(Datos.ClipsUE[7],Datos.FiguraUE[7]));
            std::ifstream F("Pruebas/UE/contactos.txt");
            std::string Nombre;
            char Tipo=' ';
            SepGeo::EjeAnimal E;
            E.Presente=true;
            while (F>>Nombre>>Tipo>>E.Proximal.X>>E.Proximal.Y>>E.Distal.X>>E.Distal.Y>>E.Grosor)
                if (Tipo=='e') Escaleras.push_back(E);
            assert(F.eof() && !Escaleras.empty());
        }
        static Marco Grupo(std::istream& F)
        {
            return {Pie(F),{Leer<double>(F),Leer<double>(F),Leer<double>(F),Leer<double>(F)}};
        }
        void Caso(std::istream& F,bool Manual,int HzMallas)
        {
            const bool Carga=Leer<bool>(F);
            const int I=Leer<int>(F);
            const auto Radio=Leer<double>(F);
            const int Az=Leer<int>(F);
            const P A=Pie(F);
            const double Giro=Leer<double>(F);
            const P Origen=Pie(F);
            const double Reloj=Leer<double>(F);
            const bool Otra=Leer<bool>(F);
            Patio R;
            R.Elvira=Pie(F);
            R.Limite=Pie(F);
            const double RumboInicial=Leer<double>(F);
            R.Laboratorio=Leer<bool>(F);
            R.Ramal=Leer<bool>(F);
            R.Auxilio=Leer<bool>(F);
            const Bulto SobreMesa{Grupo(F)};
            const auto Suelo=[&](P V){return Datos.Z(V);};
            const auto Muro=[&](P V,double H0){return Datos.Lindes.Cerca(V,H0,R.Laboratorio,Suelo);};
            const auto Vista=[&](P V,double H0){return Datos.Lindes.Tramo({V,V,true,H0},0.,R.Laboratorio,Suelo,V.Z).Hay;};
            const auto Escalera=[&](P V){
                for (const auto& K:Escaleras) if (Plano(V,K.Cercano(V))<112.) return true;
                return false;
            };
            Disposicion D;
            D.Apoyo.Preparar(A,Giro,I,Otra,Reloj,Suelo);
            D.Situar(Carga,I,A,Giro,Origen,D.Apoyo.Situar(Carga?0.:1.,0.,I),SobreMesa);
            const bool EnBase=Leer<bool>(F);
            const int Vecinos=Leer<int>(F);
            std::vector<int> Modelos;
            for (int J=0;J<Vecinos;++J)
            {
                const P PiePersona=Pie(F);
                const int Modelo=Leer<int>(F);
                assert((Modelo>=0 && Modelo<7) || (Modelo>=25 && Modelo<32));
                Modelos.push_back(Modelo);
                D.Gente.push_back({PiePersona,22.6,Modelo==25,Leer<double>(F)});
            }
            const int Solidos=Leer<int>(F);
            for (int J=0;J<Solidos;++J) R.Solidos.push_back({Pie(F),Leer<double>(F),Leer<double>(F),Leer<double>(F)});
            const int Espera=Leer<int>(F);
            const P Destino=Pie(F);
            const double TPrevio=Leer<double>(F),Margen=Leer<double>(F),Duracion=Leer<double>(F);
            Retirada Paso;
            Camino M;
            const bool Hay=PrepararPatio(D,M,Paso,R,Datos.Lindes,Suelo,Escalera,Muro);
            ++Total;
            const double Desvio=Plano(D.Mula.Centro,Destino);
            const double Diferencia=std::abs(M.Duracion-Duracion);
            if (!Hay || Desvio>.01 || Espera!=Paso.Trancos || std::abs(TPrevio-Paso.Duracion())>.001 ||
                std::abs(M.Margen-Margen)>.01 || Diferencia>.001)
            {
                ++Mal;
                std::cout<<"Revisión "<<(Carga?"carga":"entrega")<<" S"<<I+1<<", radio "<<Radio<<", azimut "<<Az
                    <<" · paso "<<Paso.Trancos<<"/"<<Espera<<", desvío "<<Desvio<<" cm, tiempos "
                    <<M.Duracion<<"/"<<Duracion<<", margen "<<M.Margen<<"/"<<Margen<<" cm.\n";
            }
            MayorDesvio=std::max(MayorDesvio,Desvio);
            MayorTiempo=std::max(MayorTiempo,Diferencia);
            if (Manual)
            {
                std::cout<<(Carga?"Carga":"Entrega")<<" S"<<I+1<<". Mula E/N local "
                    <<A.Y*.01<<", "<<A.X*.01<<" m. "<<Paso.Trancos<<" trancos hasta "
                    <<D.Mula.Centro.Y*.01<<", "<<D.Mula.Centro.X*.01<<" m. "
                    <<"Preparación "<<Paso.Duracion()<<" s, traslado "<<M.Duracion<<" s, margen "<<M.Margen<<" cm.\n";
                for (auto V:M.Ruta) std::cout<<"  Elvira E/N/Z local "<<V.Y*.01<<" "<<V.X*.01<<" "<<Suelo(V)*.01<<" m\n";
            }
            if (Manual && Hay)
            {
                for (double Aspecto:{16./9.,9./16.}) for (bool Quieta:{false,true})
                {
                    Encuadre VistaPorte;
                    assert(VistaPorte.Elegir(D,M,Aspecto,Quieta,Suelo,Vista));
                    double Minimo=1.;
                    for (int K=0;K<=int(std::ceil(M.Duracion*60.));++K)
                    {
                        const double T=std::min(M.Duracion,K/60.);
                        const auto V=VistaPorte.Leer(M,T,Suelo,Vista);
                        Minimo=std::min(Minimo,V.Fraccion);
                    }
                    std::cout<<"  Cámara "<<(Aspecto>1.?"16∶9":"9∶16")<<(Quieta?" reducida":" normal")
                        <<" · giro "<<VistaPorte.Giro*Grados<<"°, brazo libre mínimo "<<100.*Minimo<<" %.\n";
                }
            }
            if (HzMallas && Hay)
            {
                Figura Base;
                assert(Base.Preparar(Datos.ClipsUE[15],Datos.FiguraUE[15],Datos.FiguraUE[20+I]));
                const auto Cliente=Ceder(D,M,Muro);
                if (!MedirMallas(Datos,D,M,Base,Cliente,Modelos,EnBase,HzMallas,R.Ramal,Manual))
                {
                    ++Choques;
                    std::cerr<<"Revisar intersecciones "<<(Carga?"carga":"entrega")<<" S"<<I+1<<", radio "
                        <<Radio<<", azimut "<<Az<<".\n";
                }
                Ensayos+=1+int(std::ceil(M.Duracion*HzMallas));
            }
            if (!Espera) return;
            const int Cantidad=Leer<int>(F);
            const auto Camara=PlanoRetirada(Paso,D,16./9.,RumboInicial,Suelo,Vista,Vista);
            for (int J=0;J<Cantidad;++J)
            {
                const double T=Leer<double>(F);
                const P Ojo=Pie(F),Direccion=Pie(F);
                GestoMula G;
                if (Hay) G.Muestra(H,Paso,D,M,T,R.Ramal,Suelo);
                if (Hay && Desvio<.01 && T<0.)
                {
                    MayorOjo=std::max(MayorOjo,Norma(Ojo-Camara.Ojo));
                    MayorGiro=std::max(MayorGiro,Norma(Direccion-Uni(Camara.Blanco-Camara.Ojo)));
                }
                for (int K=0;K<18;++K)
                {
                    const Marco V=Grupo(F),L=G.Raiz.Componer(G.Grupo[K]);
                    if (!Hay || Desvio>=.01) continue;
                    MayorPosicion[K]=std::max(MayorPosicion[K],Norma(V.Pos-L.Pos));
                    const Q W=V.Giro.Inversa()*L.Giro;
                    MayorAngular[K]=std::max(MayorAngular[K],2.*std::hypot(W.X,W.Y,W.Z));
                    ++Pivotes;
                }
                for (int K=0;K<4;++K)
                {
                    const double Altura=Leer<double>(F);
                    if (Hay && Desvio<.01) MayorPie=std::max(MayorPie,std::abs(Altura-G.Vuelo[K]));
                }
            }
            if (!Hay || !Paso.Activa()) return;
            ++Desplazados;
            // La fase cruza tres grupos de impacto por tranco. Dos cascos
            // centrales se oyen juntos, incluso si hay un cuadro entre ambos.
            for (int Hz:{24,60,120})
            {
                int Sonidos=0;
                for (int J=0;J<=int(std::ceil(Paso.Duracion()*Hz));++J)
                {
                    const unsigned Aviso=Paso.Golpes(double(J)/Hz,double(J+1)/Hz);
                    assert(!Aviso || !(Aviso&(Aviso-1)));
                    if (Aviso) ++Sonidos;
                }
                assert(Sonidos==3*Paso.Trancos);
            }
            // Durante la retirada siempre hay al menos dos cascos plantados.
            // Se comprueba cada muestra hasta el primer cuadro del porte.
            bool Apoyo[4]{};
            P Referencia[4]{};
            for (int J=0;J<=int(std::ceil(Paso.Duracion()*60.));++J)
            {
                const double T=std::min(0.,J/60.-Paso.Duracion());
                GestoMula G;
                G.Muestra(H,Paso,D,M,T,R.Ramal,Suelo);
                int Plantados=0;
                for (int K=0;K<4;++K)
                {
                    const P PieMundo=G.Raiz.Mundo(G.Grupo[7+K*3].Pos);
                    if (G.Vuelo[K]<1.e-6)
                    {
                        if (Apoyo[K]) MayorPie=std::max(MayorPie,Plano(PieMundo,Referencia[K]));
                        else Referencia[K]=PieMundo;
                        ++Plantados;
                    }
                    Apoyo[K]=G.Vuelo[K]<1.e-6;
                }
                assert(Plantados>=2 && !Muro(G.Raiz.Pos,56.9) && !Escalera(G.Raiz.Pos));
                ++Muestras;
            }
        }
        bool Comprobar()
        {
            double MaxPosicion=0.,MaxGiro=0.;
            for (int I=0;I<18;++I)
            {
                MaxPosicion=std::max(MaxPosicion,MayorPosicion[I]);
                MaxGiro=std::max(MaxGiro,MayorAngular[I]);
                if (MayorPosicion[I]>.005 || MayorAngular[I]>.0001)
                    std::cout<<"Revisión pieza "<<I<<" · "<<MayorPosicion[I]<<" cm, giro "<<MayorAngular[I]<<" rad.\n";
            }
            if (Total>1)
                std::cout<<(Mal?"Revisar":"142 OK ")<<" Costado · "<<Total<<" emplazamientos, "<<Desplazados<<" pasos previos, "<<Mal<<" desacuerdos. "
                    <<"Máximos de "<<MayorDesvio<<" cm y "<<MayorTiempo<<" s.\n";
            else std::cout<<(Mal?"Revisar el recorrido frente a Three.js.":"Trayectoria y duración coincidentes con Three.js.")<<"\n";
            if (Muestras) std::cout<<"   "<<Muestras<<" muestras a 60 Hz. Desvío de casco "<<MayorPie<<" cm. "
                <<Pivotes<<" pivotes. Errores de "<<MaxPosicion<<" cm y "<<MaxGiro<<" rad.\n"
                <<"   Plano previo · error del ojo "<<MayorOjo<<" cm, error de dirección "<<MayorGiro<<".\n";
            if (Ensayos) std::cout<<"   "<<Ensayos<<" poses por triángulos, "<<Choques<<" emplazamientos con cruces.\n";
            return !Mal && !Choques && MayorPie<.001 && MaxPosicion<.005 && MaxGiro<.0001 && MayorOjo<.01 && MayorGiro<.0001;
        }
    };
}

int main(int argc,char** argv)
{
    if (argc>2) return 2;
    const std::string Modo=argc==2?argv[1]:"";
    const bool Manual=!Modo.empty() && Modo!="--mallas" && Modo!="--mallas60";
    const int Hz=Manual || Modo=="--mallas60"?60:Modo=="--mallas"?12:0;
    std::ifstream F(Manual?argv[1]:"Pruebas/UE/costado.txt");
    if (!F) return 2;
    Prueba Ensayo;
    const int N=Leer<int>(F);
    assert(N>=1 && N<=192);
    for (int I=0;I<N;++I) Ensayo.Caso(F,Manual,Hz);
    F>>std::ws;
    assert(F.eof());
    return Ensayo.Comprobar()?0:1;
}
