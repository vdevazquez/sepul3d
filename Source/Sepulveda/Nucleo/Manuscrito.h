#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>

namespace SepFuero
{
    // Los datos de lectura no conocen la misión, el reloj ni las partidas.
    struct Folio
    {
        const char* Nombre;
        const char* Archivo;
        int Ancho, Alto, Bytes;
        std::uint32_t Crc;
        bool Integro(const std::uint8_t* P, std::size_t N) const
        {
            if (!P || N!=std::size_t(Bytes)) return false;
            std::uint32_t Registro=0xffffffffu;
            for (std::size_t I=0;I<N;++I)
            {
                Registro^=P[I];
                for (int K=0; K<8; ++K)
                    Registro=(Registro>>1)^((Registro&1u)?0xedb88320u:0u);
            }
            return ~Registro==Crc;
        }
    };
    struct Rectangulo { int X, Y, Ancho, Alto; };
    struct Pasaje
    {
        int Numero, Hoja;
        const char* Margen;
        Rectangulo Zona, Renglon;
        const char* Tema;
        const char* Oracion;
        const char* Pista;
        const char* Lectura;
        const char* Limite;
        const char* Estudio;
    };
    #include "Pasajes.inl"
    inline constexpr int Total=int(sizeof(Pasajes)/sizeof(Pasajes[0]));

    struct Marco
    {
        // El origen del JPEG y el del HUD se encuentran en la esquina superior izquierda.
        float X, Y, Ancho, Alto;
        float U0, V0, DU, DV;
        float RX, RY, RW, RH;
    };

    class Consulta
    {
        int Indice=0;
        int Escala=1;
        bool Guia=false;
        bool Abierta=false;
    public:
        void Abrir() { *this={}; Abierta=true; }
        void Cerrar() { *this={}; }
        void Mover(int Sentido)
        {
            if (Abierta) Indice=(Indice+Total+(Sentido<0?-1:1))%Total;
        }
        void Enfocar(int Sentido)
        {
            if (Abierta) Escala=Sentido==0?(Escala+1)%3:std::clamp(Escala+(Sentido<0?-1:1),0,2);
        }
        void Alternar()
        {
            if (!Abierta) return;
            if (Escala==2) Escala=1;
            Guia=!Guia;
        }
        bool Visible() const { return Abierta; }
        int Pagina() const { return Indice+1; }
        bool Referencias() const { return Guia; }
        int Nivel() const { return Escala; }
        const Pasaje& Actual() const { return Pasajes[Indice]; }
        const Folio& Imagen() const { return Hojas[Actual().Hoja]; }

        Marco Ajustar(float W, float H) const
        {
            auto& Hoja=Imagen();
            const auto& T=Actual();
            const auto& R=T.Renglon;
            Rectangulo Z{0,0,Hoja.Ancho,Hoja.Alto};
            if (Escala!=0)
            {
                const auto& Base=Escala==1?T.Zona:R;
                const int Sangria=Escala==1?12:8;
                Z.X=std::max(0,Base.X-Sangria);
                Z.Y=std::max(0,Base.Y-Sangria);
                Z.Ancho=std::min(Hoja.Ancho,Base.X+Base.Ancho+Sangria)-Z.X;
                Z.Alto=std::min(Hoja.Alto,Base.Y+Base.Alto+Sangria)-Z.Y;
            }
            const float K=std::min(W/Z.Ancho,H/Z.Alto);
            const float X=(W-Z.Ancho*K)*.5f, Y=(H-Z.Alto*K)*.5f;
            return {X,Y,Z.Ancho*K,Z.Alto*K,
                    float(Z.X)/Hoja.Ancho,float(Z.Y)/Hoja.Alto,float(Z.Ancho)/Hoja.Ancho,float(Z.Alto)/Hoja.Alto,
                    X+(R.X-Z.X)*K,Y+(R.Y-Z.Y)*K,R.Ancho*K,R.Alto*K};
        }
    };
}
