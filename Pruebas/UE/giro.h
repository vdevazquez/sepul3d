#pragma once
#include "Nucleo/Recinto.h"

// Casos de la versión web, incluidas partidas con ramal y dos sacos. El
// adaptador lee aquí el suelo del juego y las huellas en planta. Las pruebas
// con F5, F6, F9 y las cápsulas en movimiento corresponden al editor.
static void GiroSalvador(const Planta& Ciudad,SepGeo::Guia Subida)
{
    using R=SepRescate::Resultado;
    std::ifstream F("Pruebas/UE/rescates.txt");
    assert(F);
    const auto SinObstaculo=[&](P& Lugar,double Radio,bool EvitarEscalera)
    {
        for (auto I:Ciudad.Cerca(Lugar))
        {
            const auto& T=Ciudad.Lista[I];
            if (T.Tipo=='e') {if (EvitarEscalera && T.Distancia(Lugar)<7.) return false;}
            else if (T.Distancia(Lugar)<Radio) return false;
        }
        Lugar.Z=Ciudad.Suelo.Leer(Lugar).Altura;
        return true;
    };
    const auto Medir=[&](P& Lugar,double Radio,bool EvitarEscalera)
    {
        // El límite de 5,80 m solo rige la elección del apoyo de rescate.
        // Una vez recuperada la partida se vuelve a caminar libremente.
        Subida.Situar(Lugar);
        return Subida.Desvio<580. && SinObstaculo(Lugar,Radio,EvitarEscalera);
    };
    const auto Cuerda=[&](P A,P B)
    {
        for (auto I:Ciudad.Cerca(A))
        {
            const auto& T=Ciudad.Lista[I];
            if (T.Tipo!='b' && T.Tipo!='f') continue;
            if (SepRescate::Cruza({A,B},{T.A,T.B},10.+T.R)) return false;
        }
        return true;
    };
    constexpr double RE=27.5,RM=57.;
    const auto Salida=[&](P A,double Radio,P Otro,bool EvitarEscalera)
    {
        for (int I=0;I<16;++I)
        {
            const double Giro=I*3.141592653589793/8.;
            P B{A.X+39.*std::sin(Giro),A.Y+39.*std::cos(Giro),0.};
            if (SepRescate::Dist2(Otro,SepRescate::Tramo{A,B})<(RE+RM)*(RE+RM) || SepRescate::EnCierre(B,Radio-.05)) continue;
            if (!SinObstaculo(B,Radio,EvitarEscalera)) continue;
            bool Pasa=true;
            for (auto J:Ciudad.Cerca(A))
            {
                const auto& T=Ciudad.Lista[J];
                if (T.Tipo!='e' && SepRescate::Cruza({A,B},{T.A,T.B},Radio+T.R)) {Pasa=false;break;}
            }
            if (Pasa) return true;
        }
        return false;
    };
    const auto LeerPunto=[&]()
    {
        double X=0.,Y=0.;
        assert(F>>X>>Y);
        P Q=SepGeo::Unreal(X,Y,0.);
        Q.Z=Ciudad.Suelo.Leer(Q).Altura;
        return Q;
    };
    int Solas=0,Sueltas=0,Unidas=0,SinCambio=0,Idem=0,Referencias=0,Ajustes=0,Bloqueos=0;
    int Distintas=0,SinPaso=0;
    double Desnivel=0.,Movimiento=0.,Diferencia=0.;
    std::string Clave;
    while (F>>Clave)
    {
        const P Pie=LeerPunto(),Mula=LeerPunto(),PieWeb=LeerPunto(),MulaWeb=LeerPunto();
        const bool Juntos=Clave=="ramal";
        const bool DebeMover=Clave!="pendiente";
        P A=Pie,B=Mula;
        if (Clave=="p") ++Solas;
        else if (Clave=="m") ++Sueltas;
        else if (Juntos) ++Unidas;
        else {assert(!DebeMover);++SinCambio;}
        assert(SepRescate::Necesita(A,B,RE,RM)==DebeMover);
        assert(SepRescate::Recuperar(A,B,false,Juntos,RE,RM,Medir,Cuerda)==R::SinCambio);
        assert(Dist(A,Pie)==0. && Dist(B,Mula)==0.);
        ++Referencias;
        if (DebeMover && Bloqueos<10)
        {
            // Si no hay apoyo físico la partida debe conservar los dos pies.
            assert(SepRescate::Recuperar(A,B,true,Juntos,RE,RM,[](P&,double,bool){return false;},Cuerda)
                   ==R::Imposible);
            assert(Dist(A,Pie)==0. && Dist(B,Mula)==0.);
            ++Bloqueos;
        }
        const R Resultado=SepRescate::Recuperar(A,B,true,Juntos,RE,RM,Medir,Cuerda);
        if (Resultado==R::Imposible) std::cerr<<"Sin salida en "<<Clave<<" "<<Pie.Y<<" "<<Pie.X<<'\n';
        assert(Resultado==(DebeMover?R::Reubicada:R::SinCambio));
        assert(!SepRescate::Necesita(A,B,RE,RM) && Dist(A,B)>=RE+RM);
        if (Juntos) assert(Cuerda(A,B) && Dist(A,B)<=310.);
        if (Clave=="p") assert(Dist(B,Mula)==0.);
        if (Clave=="m") assert(Dist(A,Pie)==0.);
        const auto Comprobar=[&](P Inicio,P Fin,P Otro,double Radio,bool Escalera)
        {
            if (Dist(Inicio,Fin)<1.e-6) return;
            assert(SepRescate::EnLaCalle(Inicio,Fin,4.5));
            assert(Ciudad.Leer(Fin).Margen>=Radio);
            if (!Salida(Fin,Radio,Otro,Escalera)) ++SinPaso;
            Desnivel=std::max(Desnivel,std::abs(Inicio.Z-Fin.Z));
            Movimiento=std::max(Movimiento,Dist(Inicio,Fin));
            ++Ajustes;
        };
        Comprobar(Pie,A,B,RE,Juntos);
        Comprobar(Mula,B,A,RM,true);
        const double Desvio=std::max(Dist(A,PieWeb),Dist(B,MulaWeb));
        if (Desvio>.0001) ++Distintas;
        Diferencia=std::max(Desvio,Diferencia);
        const auto A1=A,B1=B;
        assert(SepRescate::Recuperar(A,B,true,Juntos,RE,RM,Medir,Cuerda)==R::SinCambio);
        assert(Dist(A,A1)==0. && Dist(B,B1)==0.);
        ++Idem;
    }
    assert(F.eof() && Solas==1282 && Sueltas==1314 && Unidas==1527 && SinCambio==455);
    assert(SinPaso==0 && Distintas==0 && Diferencia<.0001);
    std::cout<<"73 OK  Giro · "<<Solas<<" Elvira, "<<Sueltas<<" mula, "<<Unidas
             <<" con ramal. "<<SinCambio<<" apoyos de la ruta conservados. "<<Referencias
             <<" en referencia y "<<Idem<<" segundas lecturas sin cambios. "<<Bloqueos<<" fallos seguros.\n";
    std::cout<<"74 OK  Salidas · "<<Ajustes<<" apoyos ajustados, "<<SinPaso<<" sin salida de 39 cm, máximo "
             <<Movimiento*.01<<" m en planta y "<<Desnivel*.01<<" m de cota. "
             <<Distintas<<" parejas a más de 0,001 mm del control web. Máximo "<<Diferencia*10.<<" mm.\n";
}
