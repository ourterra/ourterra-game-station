// Rain and wind loops, footsteps in mud and thunder. Starts after a user gesture.
export function createAudio(base) {
  let context = null;
  let master = null;
  const buffers = {};
  let muted = false;

  async function load(name, file) {
    const response = await fetch(`${base}audio/${file}`);
    if (!response.ok) return;
    buffers[name] = await context.decodeAudioData(await response.arrayBuffer());
  }

  function play(name, { volume = 1, loop = false, rate = 1 } = {}) {
    if (!context || !buffers[name]) return;
    const source = context.createBufferSource();
    source.buffer = buffers[name];
    source.loop = loop;
    source.playbackRate.value = rate;
    const gain = context.createGain();
    gain.gain.value = volume;
    source.connect(gain).connect(master);
    source.start();
  }

  return {
    play,
    async start() {
      if (context) return;
      context = new AudioContext();
      master = context.createGain();
      master.gain.value = muted ? 0 : 0.8;
      master.connect(context.destination);
      await Promise.all([
        load('rain', 'rain_loop.wav'), load('wind', 'wind_loop.wav'),
        load('thunder', 'thunder.wav'), load('step', 'step_mud.wav'),
      ]);
      play('rain', { loop: true, volume: 0.7 });
      play('wind', { loop: true, volume: 0.35 });
    },
    toggleMute() {
      muted = !muted;
      if (master) master.gain.value = muted ? 0 : 0.8;
    },
  };
}
