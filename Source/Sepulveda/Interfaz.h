#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Interfaz.generated.h"

class AElvira;
class ACalle;

UCLASS()
class SEPULVEDA_API AInterfaz : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;

private:
    float U = 1, W = 0, H = 0, FactorTexto = 1;
    float Escribir(const FString& Texto, float X, float Y, float Ancho,
                   FLinearColor Tinta, float Escala = 1, bool bDibujar = true);
    void Marco(float X, float Y, float Ancho, float Alto);
    void Dialogar(const AElvira& P, const ACalle& C);
    void Cuaderno(const AElvira& P);
    void Plano(const AElvira& P, const ACalle& C);
    void Ayuda();
};
