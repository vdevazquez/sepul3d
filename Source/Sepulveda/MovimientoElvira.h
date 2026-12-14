#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Nucleo/Viraje.h"
#include "MovimientoElvira.generated.h"

// Se conserva el suelo, el barrido de cápsula y la resolución de escalones
// de CharacterMovement. Solo se personaliza el paso a pie bajo control manual.
UCLASS()
class SEPULVEDA_API UMovimientoElvira : public UCharacterMovementComponent
{
    GENERATED_BODY()
public:
    void ReiniciarPaso();
    void ConfirmarPaso();

    virtual void CalcVelocity(float DeltaTime,float Friction,bool bFluid,float BrakingDeceleration) override;
    virtual void PhysicsRotation(float DeltaTime) override;

private:
    SepViraje::Marcha Paso{};
    FVector Desde=FVector::ZeroVector;
    void CompletarSubpaso();
};
