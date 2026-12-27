/** Tiny synthesized sounds. Browsers allow audio only after a user gesture. */
export function createAudio() {
  let context = null;
  const unlock = () => {
    context ??= new AudioContext();
    if (context.state === 'suspended') context.resume();
  };
  window.addEventListener('pointerdown', unlock);
  window.addEventListener('keydown', unlock);

  return {
    beep(frequency = 880, seconds = 0.12, volume = 0.15) {
      if (!context || context.state !== 'running') return;
      const oscillator = context.createOscillator();
      const gain = context.createGain();
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(volume, context.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, context.currentTime + seconds);
      oscillator.connect(gain).connect(context.destination);
      oscillator.start();
      oscillator.stop(context.currentTime + seconds);
    },
  };
}
