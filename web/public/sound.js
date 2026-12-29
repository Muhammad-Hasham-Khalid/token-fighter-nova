// Plays the numbered sounds of the game, made with WebAudio. The numbers are in web/sounds.blood.
const MASTER_LEVEL = 0.6;
const MIN_GAIN = 0.0001;
const NOISE_BUFFER_SECONDS = 1.5;
const DEFAULT_ATTACK_SECONDS = 0.003;
const STOP_PADDING_SECONDS = 0.005;

function createNoiseBuffer(context) {
  const sampleCount = Math.floor(context.sampleRate * NOISE_BUFFER_SECONDS);
  const buffer = context.createBuffer(1, sampleCount, context.sampleRate);
  const samples = buffer.getChannelData(0);
  for (let index = 0; index < sampleCount; index += 1) {
    samples[index] = Math.random() * 2 - 1;
  }
  return buffer;
}

function createMasterChain(context) {
  const masterGain = context.createGain();
  masterGain.gain.setValueAtTime(MASTER_LEVEL, context.currentTime);
  const compressor = context.createDynamicsCompressor();
  compressor.threshold.setValueAtTime(-14, context.currentTime);
  compressor.knee.setValueAtTime(12, context.currentTime);
  compressor.ratio.setValueAtTime(5, context.currentTime);
  compressor.attack.setValueAtTime(0.003, context.currentTime);
  compressor.release.setValueAtTime(0.12, context.currentTime);
  masterGain.connect(compressor);
  compressor.connect(context.destination);
  return masterGain;
}

function scheduleEnvelope(gainNode, startTime, duration, attack, volume) {
  const peakTime = startTime + Math.min(attack, duration * 0.45);
  const endTime = startTime + duration;
  gainNode.gain.setValueAtTime(MIN_GAIN, startTime);
  gainNode.gain.linearRampToValueAtTime(volume, peakTime);
  gainNode.gain.exponentialRampToValueAtTime(MIN_GAIN, endTime);
  return endTime;
}

function connectFilter(context, target, options, startTime, endTime) {
  if (!options.filterType) return target;
  const filter = context.createBiquadFilter();
  filter.type = options.filterType;
  filter.Q.setValueAtTime(options.filterQ ?? 1, startTime);
  filter.frequency.setValueAtTime(options.filterFrequency ?? 1000, startTime);
  if (options.endFilterFrequency) {
    filter.frequency.exponentialRampToValueAtTime(options.endFilterFrequency, endTime);
  }
  filter.connect(target);
  return filter;
}

function playTone(state, options) {
  const context = state.context;
  const startTime = context.currentTime + (options.delay ?? 0);
  const gainNode = context.createGain();
  const endTime = scheduleEnvelope(
    gainNode,
    startTime,
    options.duration,
    options.attack ?? DEFAULT_ATTACK_SECONDS,
    options.volume ?? 0.2
  );
  gainNode.connect(state.masterGain);

  const oscillator = context.createOscillator();
  oscillator.type = options.waveform ?? "triangle";
  oscillator.frequency.setValueAtTime(options.frequency, startTime);
  if (options.endFrequency) {
    oscillator.frequency.exponentialRampToValueAtTime(options.endFrequency, endTime);
  }
  if (options.detuneCents) {
    oscillator.detune.setValueAtTime((Math.random() * 2 - 1) * options.detuneCents, startTime);
  }
  oscillator.connect(connectFilter(context, gainNode, options, startTime, endTime));
  oscillator.start(startTime);
  oscillator.stop(endTime + STOP_PADDING_SECONDS);
}

function playNoise(state, options) {
  const context = state.context;
  const startTime = context.currentTime + (options.delay ?? 0);
  const gainNode = context.createGain();
  const endTime = scheduleEnvelope(
    gainNode,
    startTime,
    options.duration,
    options.attack ?? DEFAULT_ATTACK_SECONDS,
    options.volume ?? 0.2
  );
  gainNode.connect(state.masterGain);

  const source = context.createBufferSource();
  source.buffer = state.noiseBuffer;
  source.connect(connectFilter(context, gainNode, options, startTime, endTime));
  source.start(startTime);
  source.stop(endTime + STOP_PADDING_SECONDS);
}

function playCursor(state) {
  playTone(state, { waveform: "triangle", frequency: 920, endFrequency: 640, duration: 0.04, volume: 0.14, detuneCents: 18 });
}

function playConfirm(state) {
  playTone(state, { waveform: "triangle", frequency: 523, endFrequency: 560, duration: 0.07, volume: 0.16 });
  playTone(state, { waveform: "triangle", frequency: 784, endFrequency: 820, delay: 0.06, duration: 0.13, volume: 0.2 });
}

function playDrop(state) {
  playNoise(state, { duration: 0.018, filterType: "bandpass", filterFrequency: 1800, filterQ: 2, volume: 0.14 });
  playTone(state, { waveform: "sine", frequency: 210, endFrequency: 72, duration: 0.14, volume: 0.5, detuneCents: 15 });
}

function playLock(state) {
  playNoise(state, { duration: 0.025, filterType: "bandpass", filterFrequency: 2600, filterQ: 3, volume: 0.4 });
  playTone(state, { waveform: "triangle", frequency: 1180, endFrequency: 1160, delay: 0.015, duration: 0.09, volume: 0.28, detuneCents: 10 });
}

function playTick(state) {
  playTone(state, { waveform: "sine", frequency: 1450, endFrequency: 1200, duration: 0.015, attack: 0.001, volume: 0.11, detuneCents: 120 });
}

function playWhoosh(state) {
  playNoise(state, { duration: 0.25, attack: 0.03, filterType: "bandpass", filterFrequency: 340, endFilterFrequency: 2200, filterQ: 1.3, volume: 0.6 });
}

function playPow(state) {
  playNoise(state, { duration: 0.07, filterType: "bandpass", filterFrequency: 1900, endFilterFrequency: 700, volume: 0.7 });
  playTone(state, { waveform: "triangle", frequency: 320, endFrequency: 80, duration: 0.16, volume: 0.6, detuneCents: 25 });
}

function playBam(state) {
  playNoise(state, { duration: 0.16, filterType: "bandpass", filterFrequency: 1500, endFilterFrequency: 300, filterQ: 0.7, volume: 0.9 });
  playTone(state, { waveform: "sawtooth", frequency: 240, endFrequency: 55, duration: 0.26, filterType: "lowpass", filterFrequency: 1100, volume: 0.7, detuneCents: 20 });
  playTone(state, { waveform: "sine", frequency: 150, endFrequency: 48, duration: 0.24, volume: 0.6 });
}

function playKaboom(state) {
  playTone(state, { waveform: "sine", frequency: 140, endFrequency: 34, duration: 0.65, volume: 0.72 });
  playTone(state, { waveform: "sawtooth", frequency: 170, endFrequency: 42, duration: 0.4, filterType: "lowpass", filterFrequency: 560, volume: 0.42 });
  playNoise(state, { duration: 0.9, attack: 0.004, filterType: "lowpass", filterFrequency: 2600, endFilterFrequency: 140, volume: 0.68 });
}

function playBlock(state) {
  playNoise(state, { duration: 0.03, filterType: "highpass", filterFrequency: 3000, volume: 0.18 });
  playTone(state, { waveform: "triangle", frequency: 980, endFrequency: 920, duration: 0.22, volume: 0.36, detuneCents: 15 });
  playTone(state, { waveform: "sine", frequency: 1490, endFrequency: 1410, duration: 0.26, volume: 0.28, detuneCents: 15 });
}

function playCrash(state) {
  playNoise(state, { duration: 0.36, filterType: "highpass", filterFrequency: 2200, endFilterFrequency: 900, volume: 0.28 });
  for (const [delay, frequency, endFrequency] of [[0, 2400, 1100], [0.04, 1950, 820], [0.09, 2750, 1300], [0.15, 1600, 640]]) {
    playTone(state, { waveform: "triangle", delay, frequency, endFrequency, duration: 0.16, volume: 0.13, detuneCents: 30 });
  }
}

function playInterrupted(state) {
  playTone(state, { waveform: "sawtooth", frequency: 620, endFrequency: 95, duration: 0.3, filterType: "bandpass", filterFrequency: 1100, filterQ: 2.2, volume: 0.6 });
  playNoise(state, { duration: 0.22, filterType: "bandpass", filterFrequency: 2200, endFilterFrequency: 300, filterQ: 3.5, volume: 0.5 });
}

function playQuack(state) {
  for (const [delay, frequency, endFrequency, duration] of [[0, 340, 260, 0.1], [0.12, 375, 225, 0.14]]) {
    playTone(state, { waveform: "sawtooth", delay, frequency, endFrequency, duration, attack: 0.008, filterType: "bandpass", filterFrequency: 1150, endFilterFrequency: 900, filterQ: 4.5, volume: 0.75, detuneCents: 20 });
  }
}

function playOverclock(state) {
  playTone(state, { waveform: "sawtooth", frequency: 220, endFrequency: 1320, duration: 0.78, attack: 0.03, filterType: "lowpass", filterFrequency: 2600, volume: 0.2 });
  playTone(state, { waveform: "triangle", frequency: 330, endFrequency: 1980, delay: 0.08, duration: 0.7, attack: 0.03, volume: 0.16 });
  playNoise(state, { delay: 0.1, duration: 0.65, attack: 0.05, filterType: "bandpass", filterFrequency: 900, endFilterFrequency: 4200, filterQ: 2.5, volume: 0.16 });
}

function playKnockout(state) {
  playNoise(state, { duration: 0.3, filterType: "lowpass", filterFrequency: 1600, endFilterFrequency: 180, volume: 0.32 });
  playTone(state, { waveform: "sawtooth", frequency: 680, endFrequency: 68, duration: 1.15, filterType: "lowpass", filterFrequency: 1500, volume: 0.26 });
  playTone(state, { waveform: "sine", frequency: 140, endFrequency: 40, duration: 0.6, volume: 0.32 });
}

function playWin(state) {
  for (const [delay, frequency, duration] of [[0, 523, 0.12], [0.12, 659, 0.12], [0.24, 784, 0.14], [0.4, 1047, 1.05]]) {
    playTone(state, { waveform: "square", delay, frequency, duration, filterType: "lowpass", filterFrequency: 2400, volume: 0.14 });
  }
  playTone(state, { waveform: "triangle", delay: 0.4, frequency: 784, duration: 1.05, volume: 0.12 });
}

function playLose(state) {
  for (const [delay, frequency, endFrequency, duration] of [[0, 392, 370, 0.22], [0.24, 370, 349, 0.22], [0.48, 349, 330, 0.22], [0.72, 330, 240, 0.48]]) {
    playTone(state, { waveform: "sawtooth", delay, frequency, endFrequency, duration, attack: 0.015, filterType: "lowpass", filterFrequency: 1100, volume: 0.2 });
  }
}

function playLevelUp(state) {
  const frequencies = [523, 659, 784, 988, 1047, 1319];
  for (let index = 0; index < frequencies.length; index += 1) {
    const duration = index === frequencies.length - 1 ? 0.5 : 0.16;
    playTone(state, { waveform: "triangle", delay: index * 0.09, frequency: frequencies[index], duration, volume: 0.18 });
  }
}

function playDenied(state) {
  playTone(state, { waveform: "square", frequency: 135, duration: 0.12, filterType: "lowpass", filterFrequency: 420, volume: 0.18 });
  playTone(state, { waveform: "sawtooth", frequency: 143, duration: 0.12, filterType: "lowpass", filterFrequency: 420, volume: 0.14 });
}

function playClock(state) {
  playTone(state, { waveform: "triangle", frequency: 880, endFrequency: 820, duration: 0.08, volume: 0.18 });
  playTone(state, { waveform: "sine", frequency: 1760, duration: 0.06, volume: 0.1 });
}

function playTalk(state) {
  const count = 3 + Math.floor(Math.random() * 3);
  for (let index = 0; index < count; index += 1) {
    const frequency = 360 + Math.random() * 320;
    playTone(state, { waveform: "triangle", delay: index * 0.045, frequency, endFrequency: frequency * (0.85 + Math.random() * 0.35), duration: 0.038, volume: 0.15 });
  }
}

const SOUNDS = Object.freeze([
  playCursor, playConfirm, playDrop, playLock, playTick, playWhoosh, playPow,
  playBam, playKaboom, playBlock, playCrash, playInterrupted, playQuack, playOverclock,
  playKnockout, playWin, playLose, playLevelUp, playDenied, playClock, playTalk
]);

/** `unlock` must run inside a key press or a tap, because browsers keep a page silent before that. */
export function createSound() {
  let state = null;

  function unlock() {
    const AudioContextClass = globalThis.AudioContext || globalThis.webkitAudioContext;
    if (!AudioContextClass) return;
    if (!state) {
      const context = new AudioContextClass();
      state = { context, masterGain: createMasterChain(context), noiseBuffer: createNoiseBuffer(context) };
    }
    // Without sound the game still works, so a refused start is not an error.
    if (state.context.state === "suspended") state.context.resume().catch(() => {});
  }

  /** `events` has one bit for each sound. Sounds are dropped, not kept, while the page cannot play. */
  function play(events) {
    if (events === 0 || !state || state.context.state !== "running" || document.hidden) return;
    SOUNDS.forEach((playSound, number) => {
      if (events & (1 << number)) playSound(state);
    });
  }

  return { play, unlock };
}
