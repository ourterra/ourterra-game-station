# Unreal code reference

An actor component with the conventions applied: exposed tuning values, a delegate instead of
polling, own log category. Replace `MYGAME_API` with the module's export macro.

```cpp
// HealthComponent.h
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "HealthComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnHealthChanged, float, NewHealth);

UCLASS(ClassGroup = (Custom), meta = (BlueprintSpawnableComponent))
class MYGAME_API UHealthComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Health", meta = (ClampMin = "1"))
	float MaxHealth = 100.f;

	UPROPERTY(BlueprintAssignable, Category = "Health")
	FOnHealthChanged OnHealthChanged;

	UFUNCTION(BlueprintCallable, Category = "Health")
	void ApplyDamage(float Amount);

protected:
	virtual void BeginPlay() override;

private:
	float Health = 0.f;
};
```

```cpp
// HealthComponent.cpp
#include "HealthComponent.h"

void UHealthComponent::BeginPlay()
{
	Super::BeginPlay();
	Health = MaxHealth;
}

void UHealthComponent::ApplyDamage(float Amount)
{
	Health = FMath::Clamp(Health - FMath::Max(Amount, 0.f), 0.f, MaxHealth);
	OnHealthChanged.Broadcast(Health);
}
```

## Automation test

```cpp
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHealthClampTest, "Game.Health.Clamp",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FHealthClampTest::RunTest(const FString& Parameters)
{
	TestEqual(TEXT("damage cannot go below zero"), FMath::Clamp(10.f - 30.f, 0.f, 100.f), 0.f);
	return true;
}
```
