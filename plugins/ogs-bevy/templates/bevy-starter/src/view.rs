//! What the player sees and presses. The rules live in `game.rs`.

use bevy::{camera::ScalingMode, prelude::*, window::PrimaryWindow};

use crate::game::{Clock, Config, Gem, Intent, Player, Restart, Round, Score};

pub struct ViewPlugin;

impl Plugin for ViewPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup)
            .add_systems(PreUpdate, read_input.after(bevy::input::InputSystems))
            .add_systems(Update, (dress_new_entities, update_hud));
    }
}

#[derive(Component)]
struct Hud;

fn setup(mut commands: Commands, config: Res<Config>) {
    // The whole arena stays visible in any window or phone screen.
    commands.spawn((
        Camera2d,
        Projection::from(OrthographicProjection {
            scaling_mode: ScalingMode::AutoMin {
                min_width: config.arena.x,
                min_height: config.arena.y,
            },
            ..OrthographicProjection::default_2d()
        }),
    ));
    commands.spawn((
        Sprite::from_color(Color::srgb(0.09, 0.11, 0.16), config.arena),
        Transform::from_xyz(0.0, 0.0, -1.0),
    ));
    commands.spawn((
        Hud,
        Text2d::new(""),
        TextFont {
            font_size: FontSize::Px(22.0),
            ..default()
        },
        TextColor(Color::WHITE),
        Transform::from_xyz(0.0, config.arena.y / 2.0 - 24.0, 2.0),
    ));
}

fn dress_new_entities(
    mut commands: Commands,
    config: Res<Config>,
    players: Query<Entity, Added<Player>>,
    gems: Query<Entity, Added<Gem>>,
) {
    for entity in &players {
        commands.entity(entity).insert(Sprite::from_color(
            Color::srgb(0.35, 0.75, 1.0),
            Vec2::splat(config.player_size),
        ));
    }
    for entity in &gems {
        commands.entity(entity).insert(Sprite::from_color(
            Color::srgb(1.0, 0.8, 0.25),
            Vec2::splat(config.gem_size),
        ));
    }
}

#[allow(clippy::too_many_arguments)]
fn read_input(
    keys: Res<ButtonInput<KeyCode>>,
    buttons: Res<ButtonInput<MouseButton>>,
    touches: Res<Touches>,
    window: Single<&Window, With<PrimaryWindow>>,
    camera: Single<(&Camera, &GlobalTransform)>,
    player: Query<&Transform, With<Player>>,
    gamepads: Query<&Gamepad>,
    mut intent: ResMut<Intent>,
    mut restart: MessageWriter<Restart>,
) {
    let axis = |negative: [KeyCode; 2], positive: [KeyCode; 2]| {
        f32::from(keys.any_pressed(positive)) - f32::from(keys.any_pressed(negative))
    };
    let mut direction = Vec2::new(
        axis([KeyCode::KeyA, KeyCode::ArrowLeft], [KeyCode::KeyD, KeyCode::ArrowRight]),
        axis([KeyCode::KeyS, KeyCode::ArrowDown], [KeyCode::KeyW, KeyCode::ArrowUp]),
    );
    let mut again = keys.just_pressed(KeyCode::Enter) || keys.just_pressed(KeyCode::KeyR);
    for gamepad in &gamepads {
        let stick = gamepad.left_stick();
        if stick.length() > 0.2 {
            direction += stick;
        }
        again |= gamepad.just_pressed(GamepadButton::South);
    }
    // A held finger or left mouse button: move toward it.
    let screen = touches.iter().next().map(|touch| touch.position()).or_else(|| {
        buttons
            .pressed(MouseButton::Left)
            .then(|| window.cursor_position())
            .flatten()
    });
    let (camera, camera_transform) = *camera;
    if let Some(target) = screen.and_then(|at| camera.viewport_to_world_2d(camera_transform, at).ok())
        && let Ok(player) = player.single()
    {
        let to = target - player.translation.truncate();
        if to.length() > 8.0 {
            direction = to.normalize();
        }
    }
    again |= buttons.just_pressed(MouseButton::Left) || touches.any_just_pressed();
    intent.0 = direction.clamp_length_max(1.0);
    if again {
        restart.write(Restart);
    }
}

fn update_hud(
    score: Res<Score>,
    clock: Option<Res<Clock>>,
    round: Res<State<Round>>,
    mut hud: Query<&mut Text2d, With<Hud>>,
) {
    let Some(clock) = clock else {
        return;
    };
    for mut text in &mut hud {
        text.0 = match round.get() {
            Round::Playing => format!("Gems {}   Time {:.0}", score.0, clock.0.ceil()),
            Round::Finished => format!("Time! You got {} gems. Enter, tap or A to play again.", score.0),
        };
    }
}
