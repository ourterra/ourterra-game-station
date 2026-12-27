//! Game rules only: no window, no rendering, so tests can run them.

use bevy::prelude::*;

/// Numbers you tune while playing.
#[derive(Resource, Clone)]
pub struct Config {
    pub arena: Vec2,
    pub player_speed: f32,
    pub player_size: f32,
    pub gem_size: f32,
    pub gem_count: usize,
    pub round_seconds: f32,
    pub seed: u64,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            arena: Vec2::new(800.0, 600.0),
            player_speed: 260.0,
            player_size: 32.0,
            gem_size: 18.0,
            gem_count: 5,
            round_seconds: 45.0,
            seed: 7,
        }
    }
}

#[derive(States, Debug, Clone, Copy, Default, PartialEq, Eq, Hash)]
pub enum Round {
    #[default]
    Playing,
    Finished,
}

#[derive(Component)]
pub struct Player;

#[derive(Component)]
pub struct Gem;

/// Desired movement this frame, length 0..=1. Input code writes it.
#[derive(Resource, Default)]
pub struct Intent(pub Vec2);

#[derive(Resource, Default)]
pub struct Score(pub u32);

#[derive(Resource)]
pub struct Clock(pub f32);

/// Ask for a new round.
#[derive(Message)]
pub struct Restart;

/// Small seeded generator (xorshift64), so a run can be replayed.
#[derive(Resource)]
pub struct Rng(u64);

impl Rng {
    pub fn new(seed: u64) -> Self {
        Self(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1)
    }

    pub fn unit(&mut self) -> f32 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 40) as f32 / (1u64 << 24) as f32
    }
}

pub struct GamePlugin;

impl Plugin for GamePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Config>()
            .init_resource::<Intent>()
            .init_resource::<Score>()
            .init_state::<Round>()
            .add_message::<Restart>()
            .add_systems(Startup, setup)
            .add_systems(OnEnter(Round::Playing), new_round)
            .add_systems(
                FixedUpdate,
                (move_player, collect, tick_clock)
                    .chain()
                    .run_if(in_state(Round::Playing)),
            )
            .add_systems(Update, restart.run_if(in_state(Round::Finished)));
    }
}

fn setup(mut commands: Commands, config: Res<Config>) {
    commands.insert_resource(Rng::new(config.seed));
    commands.insert_resource(Clock(config.round_seconds));
    commands.spawn((Player, Transform::default()));
}

fn new_round(
    mut commands: Commands,
    config: Res<Config>,
    mut score: ResMut<Score>,
    mut clock: Option<ResMut<Clock>>,
    mut rng: Option<ResMut<Rng>>,
    gems: Query<Entity, With<Gem>>,
    mut player: Query<&mut Transform, With<Player>>,
) {
    score.0 = 0;
    for gem in &gems {
        commands.entity(gem).despawn();
    }
    for mut transform in &mut player {
        transform.translation = Vec3::ZERO;
    }
    if let Some(clock) = clock.as_mut() {
        clock.0 = config.round_seconds;
    }
    // The first round starts before `setup` has created the resources.
    let mut first = Rng::new(config.seed);
    let rng: &mut Rng = match rng.as_mut() {
        Some(rng) => rng,
        None => &mut first,
    };
    for _ in 0..config.gem_count {
        commands.spawn((Gem, Transform::from_translation(free_spot(&config, rng, Vec2::ZERO))));
    }
}

fn free_spot(config: &Config, rng: &mut Rng, avoid: Vec2) -> Vec3 {
    let half = config.arena / 2.0 - Vec2::splat(config.gem_size);
    let mut spot = Vec2::ZERO;
    for _ in 0..16 {
        spot = Vec2::new(rng.unit() * 2.0 - 1.0, rng.unit() * 2.0 - 1.0) * half;
        if spot.distance(avoid) > config.player_size * 4.0 {
            break;
        }
    }
    spot.extend(0.0)
}

fn move_player(
    config: Res<Config>,
    intent: Res<Intent>,
    time: Res<Time>,
    mut player: Query<&mut Transform, With<Player>>,
) {
    let half = config.arena / 2.0 - Vec2::splat(config.player_size / 2.0);
    for mut transform in &mut player {
        let step = intent.0.clamp_length_max(1.0) * config.player_speed * time.delta_secs();
        let next = (transform.translation.truncate() + step).clamp(-half, half);
        transform.translation = next.extend(transform.translation.z);
    }
}

fn collect(
    config: Res<Config>,
    mut score: ResMut<Score>,
    mut rng: ResMut<Rng>,
    player: Query<&Transform, (With<Player>, Without<Gem>)>,
    mut gems: Query<&mut Transform, With<Gem>>,
) {
    let Ok(player) = player.single() else {
        return;
    };
    let at = player.translation.truncate();
    let reach = (config.player_size + config.gem_size) / 2.0;
    for mut gem in &mut gems {
        let delta = (gem.translation.truncate() - at).abs();
        if delta.x < reach && delta.y < reach {
            score.0 += 1;
            gem.translation = free_spot(&config, &mut rng, at);
        }
    }
}

fn tick_clock(time: Res<Time>, mut clock: ResMut<Clock>, mut next: ResMut<NextState<Round>>) {
    clock.0 = (clock.0 - time.delta_secs()).max(0.0);
    if clock.0 <= 0.0 {
        next.set(Round::Finished);
    }
}

fn restart(mut requests: MessageReader<Restart>, mut next: ResMut<NextState<Round>>) {
    if requests.read().count() > 0 {
        next.set(Round::Playing);
    }
}

/// Steers toward the nearest gem. Used by the autoplay run and the tests.
pub fn autopilot(
    mut intent: ResMut<Intent>,
    player: Query<&Transform, With<Player>>,
    gems: Query<&Transform, With<Gem>>,
) {
    let Ok(player) = player.single() else {
        return;
    };
    let at = player.translation.truncate();
    intent.0 = gems
        .iter()
        .map(|gem| gem.translation.truncate() - at)
        .min_by(|a, b| a.length_squared().total_cmp(&b.length_squared()))
        .map_or(Vec2::ZERO, |to| to.normalize_or_zero());
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::{state::app::StatesPlugin, time::TimeUpdateStrategy};
    use std::time::Duration;

    fn test_app(round_seconds: f32) -> App {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, StatesPlugin, GamePlugin))
            .insert_resource(Config {
                round_seconds,
                ..default()
            })
            .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_secs_f64(
                1.0 / 64.0,
            )))
            .add_systems(PreUpdate, autopilot);
        app
    }

    fn run(app: &mut App, frames: usize) {
        for _ in 0..frames {
            app.update();
        }
    }

    #[test]
    fn autopilot_collects_gems_and_the_round_ends() {
        let mut app = test_app(3.0);
        run(&mut app, 128);
        assert!(app.world().resource::<Score>().0 > 0, "no gem collected in 2 s");
        run(&mut app, 128);
        assert_eq!(*app.world().resource::<State<Round>>().get(), Round::Finished);
    }

    #[test]
    fn restart_resets_score_clock_and_gems() {
        let mut app = test_app(2.0);
        run(&mut app, 200);
        app.world_mut().write_message(Restart);
        run(&mut app, 3);
        assert_eq!(*app.world().resource::<State<Round>>().get(), Round::Playing);
        assert!(app.world().resource::<Clock>().0 > 1.9);
        let gems = app.world_mut().query::<&Gem>().iter(app.world()).count();
        assert_eq!(gems, Config::default().gem_count);
    }

    #[test]
    fn the_player_stays_in_the_arena() {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, StatesPlugin, GamePlugin))
            .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(100)))
            .add_systems(PreUpdate, |mut intent: ResMut<Intent>| intent.0 = Vec2::new(5.0, 5.0));
        run(&mut app, 60);
        let config = Config::default();
        let player = app
            .world_mut()
            .query_filtered::<&Transform, With<Player>>()
            .single(app.world())
            .unwrap();
        assert_eq!(player.translation.x, config.arena.x / 2.0 - config.player_size / 2.0);
        assert_eq!(player.translation.y, config.arena.y / 2.0 - config.player_size / 2.0);
    }
}
