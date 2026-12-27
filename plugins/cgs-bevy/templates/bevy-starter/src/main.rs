mod game;
mod view;

use bevy::{
    app::AppExit,
    prelude::*,
    render::view::screenshot::{Screenshot, save_to_disk},
};

/// Test options from the environment (desktop only):
/// GEMRUN_AUTOPLAY=1, GEMRUN_FRAMES=600, GEMRUN_SCREENSHOT=shot.png
#[derive(Resource)]
struct Harness {
    frames: Option<u32>,
    screenshot: Option<String>,
    frame: u32,
}

fn main() {
    let mut app = App::new();
    app.add_plugins(DefaultPlugins.set(WindowPlugin {
        primary_window: Some(Window {
            title: "Gem Run".into(),
            resolution: (800u32, 600u32).into(),
            // Used by the web build; ignored on desktop.
            canvas: Some("#game".into()),
            fit_canvas_to_parent: true,
            ..default()
        }),
        ..default()
    }))
    .add_plugins((game::GamePlugin, view::ViewPlugin));

    if std::env::var("GEMRUN_AUTOPLAY").is_ok() {
        app.add_systems(PreUpdate, game::autopilot.after(bevy::input::InputSystems));
    }
    app.insert_resource(Harness {
        frames: std::env::var("GEMRUN_FRAMES").ok().and_then(|v| v.parse().ok()),
        screenshot: std::env::var("GEMRUN_SCREENSHOT").ok(),
        frame: 0,
    })
    .add_systems(Last, harness);
    app.run();
}

fn harness(
    mut commands: Commands,
    mut harness: ResMut<Harness>,
    score: Res<game::Score>,
    mut exit: MessageWriter<AppExit>,
) {
    let Some(frames) = harness.frames else {
        return;
    };
    harness.frame += 1;
    if harness.frame == frames
        && let Some(path) = harness.screenshot.clone()
    {
        commands.spawn(Screenshot::primary_window()).observe(save_to_disk(path));
    }
    // A few extra frames let the screenshot reach the disk.
    if harness.frame >= frames + 30 {
        info!("GEMRUN done: score {}", score.0);
        exit.write(AppExit::Success);
    }
}
