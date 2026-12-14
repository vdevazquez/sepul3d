#pragma once
#include <cmath>

namespace SepVista
{
    constexpr bool ProtegeFachada(unsigned int Parte)
    {
        return (Parte<2003 || Parte>2006) && Parte!=2009 && Parte!=2010;
    }
    constexpr bool MostrarGrupo(unsigned int Parte,bool Ortofoto,int Referencias)
    {
        if (Parte==2003) return !Ortofoto;
        if (Parte==2004 || Parte==2009 || Parte==2010) return Referencias>0;
        return Parte!=2005 || Referencias>1;
    }
    constexpr double Radianes=.017453292519943295769;
    inline double Horizontal(double Vertical, double Aspecto)
    {
        if (!(Aspecto>0. && Aspecto<8.)) Aspecto=16./9.;
        return 2.*std::atan(Aspecto*std::tan(Vertical*.5*Radianes))/Radianes;
    }
    // Dintel de la envolvente 0591 a +80,48 m locales. Reserva 24 cm
    // contando el radio de la sonda. La altura del ojo siempre viene del pie.
    inline double InclinacionPaso(double Inclinacion,double Pivote,double Brazo,double Influencia)
    {
        if (Brazo<=1. || Influencia<=0.) return Inclinacion;
        const double Limite=std::asin(std::fmax(-.42,std::fmin(.85,(8048.-24.-Pivote)/Brazo)));
        return Inclinacion+std::fmin(0.,Limite-Inclinacion)*Influencia;
    }
    // Dónde se encuentra el extremo del brazo al cruzar el vano. En la
    // bajada hacia la plaza, una parte del rayo ya queda fuera del dintel.
    struct PasoGuiado
    {
        double Zona=0.,Fase=0.,DesdeEntrada=0.;
        int Sentido=0;
        static double Suave(double T)
        {
            const double R=std::fmin(1.,std::fmax(0.,T));
            return R*R*(3.-2.*R);
        }
        double Ventana() const
        {
            if (!Sentido) return 0.;
            return Suave((DesdeEntrada+1080.)/385.)*Suave((1100.-Fase)/445.);
        }
        // Al volver hacia la plaza, librar el saco en el costado sin
        // lanzar el brazo contra la jamba. Distancias en centímetros desde
        // el segundo umbral. La ventana se cierra antes de alcanzarlo.
        double PasoDelSaco() const
        {
            return Sentido<0?Suave((Fase+395.)/118.)*Suave((-59.-Fase)/77.):0.;
        }
        double Acortar() const { return 62.*Ventana()+12.*PasoDelSaco(); }
        double Inclinacion(double Base,double Z,double Longitud) const
        {
            Base+=Ventana()*8.*Radianes;
            if (!Sentido || Zona<=0. || Longitud<1.) return InclinacionPaso(Base,Z,Longitud,Zona);
            if (Sentido>0)
            {
                const double Salida=Suave((Fase+300.)/300.)*Suave((750.-Fase)/280.);
                return InclinacionPaso(Base,Z,Longitud,std::fmax(Zona,Salida));
            }
            const double Meta=Base+Zona*9.5*Radianes;
            const double Tramo=std::fmin(Longitud,std::fmax(0.,(DesdeEntrada+68.)/.89));
            return Tramo<1.?Meta:InclinacionPaso(Meta,Z,Tramo,1.);
        }
        double Hombro(double Base) const
        {
            if (!Sentido) return Base;
            // Desplazamientos laterales en cm, ajustados en el paso de
            // laboratorio. Se separa la visual de las orejas y del saco
            // mientras las dos curvas dejan márgenes distintos en cada sentido.
            // La sonda y el margen óptico limitan después la posición real.
            const double Meta=Sentido>0 ?
                55.+21.*Suave((Fase+232.)/121.)-48.*Suave((Fase+40.)/208.)+43.*Suave((Fase-328.)/132.)+42.*Suave((Fase-528.)/110.) :
               -110.+94.*Suave((DesdeEntrada+122.)/207.)-56.*Suave((Fase+241.)/146.)+46.*Suave((Fase-93.)/213.)-18.*PasoDelSaco();
            return Base+(Meta-Base)*Ventana();
        }
        double Encuadrar(double Largo) const
        {
            if (!Sentido || Zona<=0.) return 0.;
            return -Zona*(.065+std::fmax(0.,(345.-Largo)*.00115));
        }
    };
    // El ensayo del Trigo arranca con el eje de marcha de la mula detrás
    // de Elvira. Se alza el ojo mientras el animal cruza por ese ángulo.
    // La llegada libre por Los Fueros conserva su encuadre independiente.
    inline double AlzarEnTrigo(double Segundos,bool EnsayoTrigo)
    {
        return EnsayoTrigo ? 18.*Radianes*(1.-PasoGuiado::Suave((Segundos-1.10)/1.95)) : 0.;
    }

    inline double Amortiguar(double Actual,double Fin,double Dt,double Tasa)
    {
        return Actual+(Fin-Actual)*(1.-std::exp(-std::fmax(0.,Dt)*Tasa));
    }
    // Rumbo desde el norte, horario hacia el este. Entradas en cm locales.
    // Solo se da espacio a la mula si queda detrás y dentro del encuadre.
    // El Azogue conserva el ajuste específico de sus dos umbrales.
    inline double PresenciaMula(double Norte,double Este,double NorteM,double EsteM,double Rumbo)
    {
        const double DN=NorteM-Norte,DE=EsteM-Este;
        const double C=std::cos(Rumbo),S=std::sin(Rumbo);
        const double Lateral=std::abs(DE*C-DN*S),Fondo=-DE*S-DN*C;
        return PasoGuiado::Suave((Fondo-83.)/98.)*PasoGuiado::Suave((548.-Fondo)/122.)*
               PasoGuiado::Suave((226.-Lateral)/99.)*PasoGuiado::Suave((std::hypot(Este,Norte-7500.)-1700.)/600.);
    }

    inline double OrientarGuia(double Rumbo,double Objetivo,double Dt,bool Ramal,double Presencia)
    {
        const double Error=std::atan2(std::sin(Objetivo-Rumbo),std::cos(Objetivo-Rumbo));
        const double Cerca=Ramal?0.:PasoGuiado::Suave((Presencia-.08)/.59);
        const double Ritmo=std::fmin(.75,std::abs(Error)*6.);
        const double Paso=std::fmax(0.,Dt)*(2.3+(Ritmo-2.3)*Cerca);
        return Rumbo+std::fmax(-Paso,std::fmin(Paso,Error));
    }

    inline void Acompanar(double& Seguimiento,double& Lateral,double Dt,bool Ramal,bool Inicial,double Presencia)
    {
        if (Inicial && !Ramal && Presencia>0.)
        {
            Seguimiento=Presencia;
            Lateral=98.*Presencia;
        }
        Seguimiento=Amortiguar(Seguimiento,Ramal?1.:Presencia,Dt,2.15);
    }
    // Mira primero por el hombro previsto. En la esquina, compara la distancia útil en
    // el centro y en ambos lados antes de aceptar un retroceso muy corto.
    template<typename Sonda>
    inline double Hombro(double Adelanto,bool Izquierdo,Sonda Barrer,bool Afinar=false)
    {
        const double Maximo=26.+118.*Adelanto;
        const double Lados[3]={Izquierdo ? -32. : Maximo,Izquierdo ? -18. : Maximo*.6,Izquierdo ? 0. : Maximo*.3};
        double Mejor=-1.,Lado=0.,Bloqueado=0.;
        for (const double Q:Lados)
        {
            const double Libre=Barrer(Q);
            if (Libre>=.99)
            {
                if (!Afinar || Q<=0. || Bloqueado<=Q || Adelanto<=.05) return Q;
                // El barrido devuelve la fracción exacta del trayecto. El
                // intervalo que subdividimos aquí es el de los dos hombros.
                double Seguro=Q;
                for (int I=0;I<5;++I)
                {
                    const double Medio=(Seguro+Bloqueado)*.5;
                    if (Barrer(Medio)>=.99) Seguro=Medio;
                    else Bloqueado=Medio;
                }
                return Seguro;
            }
            Bloqueado=Q;
            if (Libre>Mejor) {Mejor=Libre;Lado=Q;}
        }
        const double Centro=Barrer(0.);
        if (Centro>=Mejor-.03) {Mejor=Centro;Lado=0.;}
        if (Mejor<.65)
        {
            const double Huir[4]={-31.,31.,-57.,57.};
            for (const double Q:Huir)
            {
                const double Libre=Barrer(Q);
                if (Libre>Mejor+.05) {Mejor=Libre;Lado=Q;}
            }
        }
        return Lado;
    }
    // Limita el desvío óptico incluso en formato vertical o al acercar el zoom.
    // La figura centrada en el pivote conserva al menos una quinta parte de
    // la anchura del encuadre hacia el borde más próximo.
    inline double MargenOptico(double Distancia,double HorizontalGrados)
    {
        return .60*Distancia*std::tan(.5*Radianes*HorizontalGrados);
    }
    template<typename Sonda>
    inline double AnticiparHombro(double Adelanto,bool Izquierdo,double Margen,bool EnMarcha,Sonda Barrer,bool Afinar=false)
    {
        const auto Limite=[&](double Q){return std::fmax(-Margen,std::fmin(Margen,Q));};
        const auto Ahora=[&](double Q)
        {
            const double Valor=Limite(Q),DesdeAqui=Barrer(Valor,0.);
            // Si al retroceder el hombro aún roza una esquina, una búsqueda
            // solo en el instante actual devuelve el límite antes del filtrado.
            // Reservar espacio a 180 ms evita recolocar de golpe el brazo.
            return Afinar && EnMarcha && Adelanto>.05 && Q>0. ?
                std::fmin(DesdeAqui,Barrer(Valor,.18)) : DesdeAqui;
        };
        double Mejor=Limite(Hombro(Adelanto,Izquierdo,Ahora,Afinar));
        const double Instante=EnMarcha ? .30 : 0.;
        const auto Prueba=[&](double Q)
        {
            const double Libre=Barrer(Q,0.);
            return Instante==0. ? Libre : std::fmin(Libre,Barrer(Q,Instante));
        };
        // Si un quiebro dejaría menos del 36 % del brazo libre, busca una
        // salida lateral. Se exige una mejoría de ocho puntos en el mínimo.
        double Nota=Prueba(Mejor);
        if (Nota<.36)
        {
            constexpr double Alternativas[4]={90.,-90.,125.,-125.};
            for (double Q:Alternativas)
            {
                if (std::abs(Q)>90. && Margen<=90.) continue;
                const double Candidato=Limite(Q);
                if (std::abs(Mejor-Candidato)<.1) continue;
                const double Libre=Prueba(Candidato);
                if (Libre>Nota+.08){Mejor=Candidato;Nota=Libre;}
                if (Nota>.94) break;
            }
        }
        return Mejor;
    }

    inline bool FueraDelVano(const PasoGuiado& Paso)
    {
        return Paso.Zona<=0. && Paso.Ventana()<=0.;
    }
    // Velocidad y aceleración de salida de esquina en cm/s y cm/s².
    // Se conserva la recogida inmediata y el perfil guiado del Azogue.
    inline double Retomar(double Actual,double Ideal,double Dt,double& Velocidad,bool Calle)
    {
        if (Dt<=0.) return Actual;
        const double Deseada=Amortiguar(Actual,Ideal,Dt,10.);
        if (!Calle || Actual<0. || Deseada<=Actual)
        {
            Velocidad=0.;
            return Deseada;
        }
        Velocidad=std::fmin((Deseada-Actual)/Dt,std::fmin(220.,Velocidad+1000.*Dt));
        return Actual+Velocidad*Dt;
    }

    // Adelanta la contracción del brazo si la trayectoria actual se aproxima a una esquina.
    // Una colisión inmediata prevalece siempre sobre la velocidad suave de extensión.
    template<typename Sonda>
    inline double Longitud(double Previa,double Objetivo,double Dt,bool Reducir,Sonda Barrer)
    {
        const double Actual=Objetivo*Barrer(0.);
        if (Previa<0. || Dt<=0.) return Actual;
        const double Vel=Reducir ? 350. : 440.;
        const double Futuro[7]={.07,.15,.24,.34,.45,.57,.70};
        double Tope=Actual;
        for (const double T:Futuro)
        {
            if (Vel*T>=Tope+68.) break;
            const double Libre=Objetivo*Barrer(T);
            if (Libre<Objetivo-.01)
                Tope=std::fmin(Tope,std::fmax(67.,Libre+Vel*T-68.));
        }
        const double Avance=Previa+(Reducir ? 217. : 343.)*Dt;
        return std::fmax(0.,std::fmin(Actual,std::fmin(Avance,std::fmax(Previa-(Reducir ? 152. : 189.)*Dt,Tope))));
    }
    inline bool OcultaMula(double Horizontal,double CotaRelativa,double Cabeza)
    {
        // La lente puede pasar sobre el lomo con el cuerpo completo en plano.
        // Se protege la cabeza en movimiento al subir o girar sobre una cuesta.
        return Horizontal<128. && (CotaRelativa<212. || Cabeza<74.);
    }
    inline bool Oculta(bool Previa, double DesdeSujeto)
    {
        // Histéresis para evitar parpadeos al acercarse a una esquina.
        return DesdeSujeto<(Previa ? 105. : 79.);
    }
}
