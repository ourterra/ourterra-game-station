# C# in Godot 4

- Needs the .NET build of Godot and the .NET SDK (10 for Godot 4.8).
- Web export is not available for C# projects. Use GDScript if the web is a target.
- Node scripts are `partial class`; the file name matches the class name.
- Overrides are PascalCase (`_Ready`, `_PhysicsProcess`), engine API is PascalCase (`Velocity`, `MoveAndSlide()`).
- Signals: `[Signal] public delegate void DiedEventHandler();` then `EmitSignal(SignalName.Died);` and `+=` to connect. Disconnect from long-lived emitters in `_ExitTree`.
- `Vector3` is a struct: copy, change, assign back (`var v = Velocity; v.X = 1; Velocity = v;`).

Every `csharp` block is a complete file that compiles with Godot.NET.Sdk 4.8.0.

```csharp
using Godot;

public partial class PlayerMotor : CharacterBody3D
{
    [Signal] public delegate void JumpedEventHandler();

    [Export] public float Speed { get; set; } = 5.0f;
    [Export] public float JumpVelocity { get; set; } = 4.5f;

    public override void _PhysicsProcess(double delta)
    {
        Vector3 velocity = Velocity;
        if (!IsOnFloor())
            velocity += GetGravity() * (float)delta;
        if (Input.IsActionJustPressed("jump") && IsOnFloor())
        {
            velocity.Y = JumpVelocity;
            EmitSignal(SignalName.Jumped);
        }

        Vector2 input = Input.GetVector("move_left", "move_right", "move_forward", "move_back");
        Vector3 direction = (Transform.Basis * new Vector3(input.X, 0, input.Y)).Normalized();
        velocity.X = direction.X * Speed;
        velocity.Z = direction.Z * Speed;
        Velocity = velocity;
        MoveAndSlide();
    }
}
```

```csharp
using Godot;

[GlobalClass]
public partial class EnemyStats : Resource
{
    [Export] public string DisplayName { get; set; } = "Slime";
    [Export(PropertyHint.Range, "1,999")] public int Health { get; set; } = 20;
    [Export] public float Speed { get; set; } = 2.0f;
}
```
