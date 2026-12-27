# Unity code reference

An example component with the conventions applied: serialised private fields, cached
references, input from an action, physics in the fixed step, pooled effect.

```csharp
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Pool;

[RequireComponent(typeof(Rigidbody))]
public sealed class PlayerMover : MonoBehaviour
{
    [SerializeField] private float speed = 6f;
    [SerializeField] private InputActionReference move;
    [SerializeField] private ParticleSystem stepEffect;

    private Rigidbody body;
    private Vector2 input;
    private ObjectPool<ParticleSystem> steps;

    private void Awake()
    {
        body = GetComponent<Rigidbody>();
        steps = new ObjectPool<ParticleSystem>(
            () => Instantiate(stepEffect),
            effect => effect.gameObject.SetActive(true),
            effect => effect.gameObject.SetActive(false));
    }

    private void OnEnable() => move.action.Enable();

    private void OnDisable() => move.action.Disable();

    private void Update() => input = move.action.ReadValue<Vector2>();

    private void FixedUpdate()
    {
        var wanted = new Vector3(input.x, 0f, input.y) * speed;
        body.linearVelocity = new Vector3(wanted.x, body.linearVelocity.y, wanted.z);
    }
}
```

The pooled effect must be returned with `steps.Release(effect)` when it ends.

## Tests

Put rules that do not need a scene into plain classes and test them in Edit mode:

```csharp
using NUnit.Framework;

public static class Damage
{
    public static int After(int health, int damage, int armour) =>
        System.Math.Max(0, health - System.Math.Max(1, damage - armour));
}

public sealed class DamageTests
{
    [Test]
    public void ArmourNeverBlocksEverything() => Assert.AreEqual(9, Damage.After(10, 3, 5));
}
```
