#pragma once
#include "Nucleo/Guardar.h"
#include "Nucleo/Ensamblaje.h"
#include "Nucleo/EncuadrePorte.h"
#include "Nucleo/Flanco.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Voces.h"

namespace SepEnsayoManiobra
{
    // Punto de control de descargarS2 en Pruebas/Porte/Maniobras.
    // Se mide sobre los datos binarios que lee el cliente, sin cargar un nivel.
    struct Registro
    {
        int Cuadros=0;
        double Duracion=0.,PasoLateral=0.,Planta=0.,Palma=0.,Recorte=1.,Giro=0.,GiroSuave=0.;
    };
    inline bool Ensayar(const SepGeo::Muestreo& Suelo,const SepGeo::Linderos& Muros,
                        const SepGeo::Ciclo& Marcha,const SepGeo::Visual& Elvira,const SepGeo::Visual& Saco,
                        Sep::Estado& E,Registro& R)
    {
        using namespace SepPorte;
        using S=Sep::Sitio;
        using A=Sep::Acto;
        const Sep::Contexto Cerca{true,0,true};
        bool Local=true;
        const auto Cota=[&](P V){double Z=0.;if (!Suelo.Medir(V,Z)) Local=false;return Z;};
        const auto Pared=[&](P V,double Radio){return Muros.Cerca(V,Radio,true,Cota);};
        const auto Limite=[&](P V,double Radio){return Muros.Tramo({V,V,true,Radio},0.,true,Cota,V.Z).Hay;};
        const auto Terreno=[&](P V){V.Z=Cota(V);return V;};
        const P Animal=Terreno({-3856.851220800764,2894.810186451712,0.});
        const P Puesto=Terreno({-3565.,2700.,0.});
        const double GiroMula=11.013217367653;
        Disposicion D;
        D.Apoyo.Preparar(Animal,GiroMula,1,false,552.95,Cota);
        const Marco Mesa{Puesto,Q::Azimut(Pi)};
        D.Situar(false,1,Animal,GiroMula,Puesto,D.Apoyo.Situar(1.,0.,1),
                 Bulto{{Mesa.Mundo(SepOficio::EnPuesto(1)),Mesa.Giro}});
        D.Gente.push_back({Terreno({-3680.,2700.,0.}),22.6,false,3.091668599982});
        for (int I=0;I<3;++I)
        {
            const auto& O=SepEspera::Figuras[I];
            D.Gente.push_back({Terreno(O.Puesto),22.6,I==0,O.Orientacion/Grados});
        }
        Figura Datos;
        Camino M;
        Encuadre Camara,Suave;
        if (!Datos.Preparar(Marcha,Elvira,Saco) || !Buscar(D,M,Pared) ||
            !Camara.Elegir(D,M,16./9.,false,Cota,Limite) || !Suave.Elegir(D,M,16./9.,true,Cota,Limite)) return false;
        const auto Paso=Ceder(D,M,Pared);
        R={};
        R.Duracion=M.Duracion;
        R.PasoLateral=Paso.Largo;
        R.Giro=Camara.Giro;
        R.GiroSuave=Suave.Giro;
        if (std::abs(M.Duracion-13.239834953970)>.001 || std::abs(Paso.Largo-51.)>.01 ||
            std::abs(Paso.Atras-7.)>.01 || std::abs(Suave.Giro)>.524) return false;
        const auto Antes=Sep::Guardar(E);
        Reserva Oferta;
        if (!Oferta.Abrir(E,S::Ines,A::DescargarS2,Cerca,M.Duracion) ||
            Oferta.Avanzar(1.2) || Oferta.Confirmar(E,Cerca,true)) return false;
        Oferta.Cancelar();
        if (Sep::Guardar(E)!=Antes || !Oferta.Abrir(E,S::Ines,A::DescargarS2,Cerca,M.Duracion)) return false;
        for (int K=0;K<=int(std::ceil(M.Duracion*60.));++K)
        {
            const double T=std::min(M.Duracion,K/60.);
            if (K>0 && Oferta.Avanzar(1./60.)!=(T==M.Duracion)) return false;
            Gesto G;
            G.Muestra(Datos,D,M,T,Cota);
            for (int I=0;I<2;++I)
            {
                const P Pie=G.Cuerpo.Mundo(G.Grupo[7+2*I].Pos);
                R.Planta=std::max(R.Planta,std::abs(Cota(Pie)-Pie.Z));
                R.Palma=std::max(R.Palma,Norma(G.Palma[I]-G.Cuerpo.Pos));
            }
            for (const auto* Plano:{&Camara,&Suave})
            {
                const auto O=Plano->Leer(M,T,Cota,Limite);
                R.Recorte=std::min(R.Recorte,O.Fraccion);
                if (!(O.Ojo.Z>O.Blanco.Z && Norma(O.Blanco-O.Ojo)>150.)) return false;
            }
            if (Sep::Guardar(E)!=Antes) return false;
            ++R.Cuadros;
        }
        if (!Local || !Oferta.Confirmar(E,Cerca,true) || Oferta.Confirmar(E,Cerca,true)) return false;
        return R.Cuadros==796 && R.Planta<22. && R.Palma<190. && R.Recorte>.99 &&
               E.Dia==2 && E.Pacto && E.Cantidad(Sep::Ubicacion::Horno)==2 && E.Resolucion==Sep::Final::Privada;
    }
    inline bool Preparar(Sep::Estado& E)
    {
        using S=Sep::Sitio;
        using A=Sep::Acto;
        const Sep::Contexto C{true,0,true};
        return Sep::Aplicar(E,S::Martin,A::Permiso,C) && Sep::Aplicar(E,S::Corral,A::Marca,C) &&
               Sep::Aplicar(E,S::Martin,A::Confesion,C) && Sep::Aplicar(E,S::Sol,A::Pacto,C) &&
               Sep::Aplicar(E,S::Mula,A::Tomar,C) && Sep::Aplicar(E,S::Corral,A::CargarS1,C) &&
               Sep::Aplicar(E,S::Ines,A::DescargarS1,C) && Sep::Aplicar(E,S::Corral,A::CargarS2,C);
    }
}
