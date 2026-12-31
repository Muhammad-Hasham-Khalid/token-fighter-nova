// Plays the numbered sounds of the game. The numbers are in web/sounds.blood.
// Some sounds are made with WebAudio, the others are clips from sounds.mp3.
// The street behind the game is a mix of loops from ambience.mp3.
import { FIGHTER_SOUNDS } from "./fighter-sounds.js";
import { CLIPS, LOOPS } from "./sound-map.js";

const FIGHTER_STEP = 64;
const SEMITONE = 2 ** (1 / 12);
/** Menus, counters and the tunes of the fighters all start from this note, G4. */
const KEY_NOTE = 392;
/** The token counters climb this long. It fits RACE_SECONDS in web/timeline.blood. */
const COUNT_SECONDS = 1.65;
const COUNT_TICKS = 26;
const COUNT_NOTES = 15;
/** The steps of the scale that the counter climbs, in semitones. */
const COUNT_SCALE = [0, 2, 4, 7, 9];
/** One note for each energy of a rest: REST_ENERGY in engine/match.blood and the one of each round. */
const REST_NOTES = [0, 2, 4, 7, 9, 12];
const MASTER_LEVEL = 0.6;
/** How loud each loop is at each place. The numbers are from `Game.ambience` in web/game.blood. */
const AMBIENCES = Object.freeze([
  { street: 0, crowd: 0, rain: 0 },
  { street: 0.32, crowd: 0.07, rain: 0 },
  { street: 0.17, crowd: 0.2, rain: 0 },
  { street: 0.13, crowd: 0.16, rain: 0.26 },
]);
const RAIN = 3;
/** Seconds that a change of place takes. */
const AMBIENCE_FADE = 0.8;
/** How much louder the crowd gets for a moment after a great hit. */
const CROWD_SWELL = 2.6;
const FOOTSTEPS = 4;
const FOOTSTEP_SECONDS = 0.13;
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

/** Without the clips, before they are loaded, the made sounds still play. */
function playClip(state, options) {
  if (!state.clips) return;
  const [start, length] = CLIPS[options.clip];
  const source = state.context.createBufferSource();
  const gainNode = state.context.createGain();
  source.buffer = state.clips;
  source.playbackRate.value = options.rate ?? 1;
  gainNode.gain.value = options.volume ?? 0.5;
  source.connect(gainNode).connect(state.masterGain);
  source.start(state.context.currentTime + (options.delay ?? 0), start, length);
}

function playLayers(state, layers) {
  for (const layer of layers) {
    if (layer.clip) playClip(state, layer);
    else if (layer.isNoise) playNoise(state, layer);
    else playTone(state, layer);
  }
}

/** Made-up speech: one short note for each syllable. */
function speak(state, voice, { drop = 0, volume = 0.3 } = {}) {
  const radio = voice.radio ? { filterType: "bandpass", filterFrequency: 1400, filterQ: 3 } : { filterType: "lowpass", filterFrequency: 2200 };
  voice.syllables.forEach((step, index) => {
    const frequency = voice.pitch * SEMITONE ** (step - drop * index + Math.random() * 0.6);
    const note = { waveform: voice.waveform, delay: index * voice.gap, frequency, endFrequency: frequency * (drop ? 0.8 : 0.94), duration: voice.length * 1.4, attack: 0.012, volume, ...radio };
    playTone(state, note);
    if (voice.echo) playTone(state, { ...note, frequency: frequency * voice.echo * 1.5, endFrequency: frequency * 1.45, delay: note.delay + 0.03, volume: volume * 0.6 });
  });
}

function playMotif(state, fighter, step, volume) {
  fighter.motif.forEach((semitones, index) => {
    const isLast = index === fighter.motif.length - 1;
    const frequency = KEY_NOTE * SEMITONE ** semitones;
    playTone(state, { waveform: fighter.voice.waveform, delay: index * step, frequency, duration: isLast ? 0.9 : step * 1.3, attack: 0.008, filterType: "lowpass", filterFrequency: 2600, volume });
    playTone(state, { waveform: "triangle", delay: index * step, frequency: frequency / 2, duration: isLast ? 0.9 : step * 1.3, attack: 0.008, volume: volume * 0.8 });
  });
}

/** A short note like an old game console makes it: a square wave with its sharpest edge taken off. */
function playBlip(state, semitones, options) {
  const frequency = KEY_NOTE * SEMITONE ** semitones;
  playTone(state, { waveform: "square", frequency, filterType: "lowpass", filterFrequency: 3600, ...options });
}

function playCursor(state) {
  playBlip(state, 12, { duration: 0.045, volume: 0.17 });
}

function playConfirm(state) {
  playBlip(state, 7, { duration: 0.06, volume: 0.13 });
  playBlip(state, 12, { delay: 0.06, duration: 0.16, volume: 0.15 });
}

function playLock(state) {
  playNoise(state, { duration: 0.025, filterType: "bandpass", filterFrequency: 2600, filterQ: 3, volume: 0.4 });
  playBlip(state, 19, { delay: 0.015, duration: 0.08, volume: 0.16 });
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

/** One picture is cut open and shows the next. */
function playSlash(state) {
  playClip(state, { clip: "sfx100v2_air_03", volume: 0.35, rate: 1.1 });
  playClip(state, { clip: "blade_01", volume: 0.3, rate: 0.9, delay: 0.05 });
}

function playLose(state) {
  for (const [delay, frequency, endFrequency, duration] of [[0, 392, 370, 0.22], [0.24, 370, 349, 0.22], [0.48, 349, 330, 0.22], [0.72, 330, 240, 0.48]]) {
    playTone(state, { waveform: "sawtooth", delay, frequency, endFrequency, duration, attack: 0.015, filterType: "lowpass", filterFrequency: 1100, volume: 0.2 });
  }
}

function playLevelUp(state) {
  [0, 4, 7, 12, 16, 19].forEach((semitones, index, notes) => {
    playBlip(state, semitones, { delay: index * 0.09, duration: index === notes.length - 1 ? 0.5 : 0.12, volume: 0.14 });
  });
}

function playDenied(state) {
  playTone(state, { waveform: "square", frequency: 135, duration: 0.12, filterType: "lowpass", filterFrequency: 420, volume: 0.18 });
  playTone(state, { waveform: "sawtooth", frequency: 143, duration: 0.12, filterType: "lowpass", filterFrequency: 420, volume: 0.14 });
}

function playClock(state) {
  playBlip(state, 12, { duration: 0.06, volume: 0.14 });
}

/** A prompt falls into the queue and lands. */
function playDeal(state) {
  playTone(state, { waveform: "square", frequency: 880, endFrequency: 330, duration: 0.14, filterType: "lowpass", filterFrequency: 2400, volume: 0.07 });
  playBlip(state, 0, { delay: 0.15, duration: 0.06, volume: 0.13 });
  playNoise(state, { delay: 0.15, duration: 0.03, filterType: "bandpass", filterFrequency: 1500, volume: 0.25 });
}

/** The token counters: ticks that climb the scale and get faster, like the score at the end of a level. */
function playCount(state) {
  for (let tick = 0; tick < COUNT_TICKS; tick += 1) {
    const note = Math.floor((tick * COUNT_NOTES) / COUNT_TICKS);
    const semitones = COUNT_SCALE[note % COUNT_SCALE.length] + 12 * Math.floor(note / COUNT_SCALE.length) - 24;
    playBlip(state, semitones, { delay: COUNT_SECONDS * (tick / COUNT_TICKS) ** 0.75, duration: 0.045, volume: 0.17 });
  }
}

function playClash(state) {
  playClip(state, { clip: "metal_slam_01", volume: 0.5, rate: 1.2 });
  playClip(state, { clip: "bang_09", volume: 0.5, rate: 1.1 });
}

/** A wrong answer: a voice line that skips and falls apart. */
function playGlitch(state) {
  for (let index = 0; index < 7; index += 1) {
    const frequency = 220 * SEMITONE ** Math.floor(Math.random() * 24);
    playTone(state, { waveform: "square", delay: index * 0.055, frequency, duration: 0.05, filterType: "bandpass", filterFrequency: 1500, volume: 0.3 });
  }
}

/** The energy bar fills, one note for each new part. */
function playRest(state) {
  REST_NOTES.forEach((semitones, index) => playBlip(state, semitones - 12, { delay: index * 0.09, duration: 0.09, volume: 0.13 }));
}

/** The crowd likes what it saw. */
function playCheer(state) {
  playClip(state, { clip: "applause", volume: 0.3 });
  const gain = state.loops?.crowd.gain;
  if (!gain) return;
  const now = state.context.currentTime;
  const level = AMBIENCES[state.ambience].crowd;
  gain.cancelScheduledValues(now);
  gain.setTargetAtTime(level * CROWD_SWELL, now, 0.12);
  gain.setTargetAtTime(level, now + 1.2, 0.7);
}

/** Thinking mode: small bright notes over a low hum, like a machine that is busy. */
function playThink(state) {
  playTone(state, { waveform: "triangle", frequency: 98, endFrequency: 147, duration: 1.7, attack: 0.4, volume: 0.16 });
  for (let index = 0; index < 11; index += 1) {
    const semitones = 24 + COUNT_SCALE[(index * 3) % COUNT_SCALE.length] + (index % 2) * 12;
    playBlip(state, semitones, { waveform: "sine", delay: 0.1 + index * 0.145, duration: 0.09, volume: 0.09 });
  }
}

function playRun(state, { step }) {
  const surface = state.ambience === RAIN ? "sfx100v2_footstep_wet_0" : "sfx100v2_footstep_0";
  for (let index = 0; index < FOOTSTEPS; index += 1) {
    playClip(state, { clip: `${surface}${(index % 2) + 1}`, rate: step.rate, volume: step.volume, delay: index * FOOTSTEP_SECONDS });
  }
}

function playOverclock(state, fighter) {
  playTone(state, { waveform: "sawtooth", frequency: 110, endFrequency: 880, duration: 0.6, attack: 0.03, filterType: "lowpass", filterFrequency: 2200, volume: 0.18 });
  playClip(state, { clip: "gong_02", volume: 0.35, rate: 0.8 });
  playMotif(state, fighter, 0.1, 0.18);
}

function playKnockout(state, fighter) {
  playClip(state, { clip: "slam_03", volume: 0.7, rate: 0.7, delay: 0.35 });
  speak(state, fighter.voice, { drop: 3, volume: 0.4 });
}

/** A rubber stamp the size of a house, or a price tag. */
function playStamp(state) {
  playClip(state, { clip: "slam_02", volume: 0.8, rate: 0.75 });
  playNoise(state, { duration: 0.05, filterType: "bandpass", filterFrequency: 900, filterQ: 1.5, volume: 0.7 });
  playTone(state, { waveform: "sine", frequency: 96, endFrequency: 50, duration: 0.2, volume: 0.6 });
}

/** The teeth of a zip, faster and faster. */
function playZip(state) {
  for (let tooth = 0; tooth < 16; tooth += 1) {
    playNoise(state, { delay: 0.3 * (tooth / 16) ** 0.7, duration: 0.022, filterType: "bandpass", filterFrequency: 2200 + tooth * 170, filterQ: 5, volume: 0.55 });
  }
}

/** A spring, for things that should not have legs. */
function playBoing(state) {
  playClip(state, { clip: "spring_03", volume: 0.5, rate: 0.8 });
  playTone(state, { waveform: "triangle", frequency: 180, endFrequency: 520, duration: 0.18, volume: 0.25 });
  playTone(state, { waveform: "triangle", delay: 0.14, frequency: 460, endFrequency: 240, duration: 0.2, volume: 0.18 });
}

/** Something large comes down from the sky. */
function playWhistle(state) {
  playTone(state, { waveform: "sine", frequency: 1900, endFrequency: 320, duration: 0.55, attack: 0.05, volume: 0.22 });
}

/** The lamps go off, one switch and a hum that dies. */
function playLightsOut(state) {
  playClip(state, { clip: "metal_slam_01", volume: 0.35, rate: 0.7 });
  playTone(state, { waveform: "sawtooth", frequency: 120, endFrequency: 36, duration: 0.9, filterType: "lowpass", filterFrequency: 500, volume: 0.35 });
}

const SOUNDS = Object.freeze([
  playCursor, playConfirm, playDeal, playLock, playDenied, playClock, playPow, playBam, playKaboom,
  playClash, playBlock, playGlitch, playSlash, playLose, playLevelUp, playRest, playCount, playCheer, playThink,
  (state, fighter) => speak(state, fighter.voice),
  (state, fighter) => playLayers(state, fighter.charge),
  (state, fighter) => playLayers(state, fighter.swing),
  (state, fighter) => playLayers(state, fighter.bigSwing),
  (state, fighter) => playLayers(state, fighter.hit),
  (state, fighter) => playLayers(state, fighter.bigHit),
  playOverclock, playKnockout,
  (state, fighter) => playMotif(state, fighter, 0.16, 0.2),
  playRun, playStamp, playZip, playBoing, playWhistle, playLightsOut,
]);

async function loadSound(context, name) {
  const response = await fetch(name);
  if (!response.ok) throw new Error(`${name} gave status ${response.status}`);
  return context.decodeAudioData(await response.arrayBuffer());
}

/** Starts all loops without a sound, so a change of place only has to turn them up or down. */
function startLoops(state, buffer) {
  const loops = {};
  for (const [name, [start, length]] of Object.entries(LOOPS)) {
    const source = state.context.createBufferSource();
    const gainNode = state.context.createGain();
    gainNode.gain.value = 0;
    Object.assign(source, { buffer, loop: true, loopStart: start, loopEnd: start + length });
    source.connect(gainNode).connect(state.masterGain);
    source.start(0, start);
    loops[name] = gainNode;
  }
  return loops;
}

function fadeLoops(state) {
  if (!state.loops) return;
  const now = state.context.currentTime;
  for (const [name, level] of Object.entries(AMBIENCES[state.ambience])) {
    state.loops[name].gain.cancelScheduledValues(now);
    state.loops[name].gain.setTargetAtTime(level, now, AMBIENCE_FADE / 3);
  }
}

async function loadSounds(state) {
  state.clips = await loadSound(state.context, "sounds.mp3");
  state.loops = startLoops(state, await loadSound(state.context, "ambience.mp3"));
  fadeLoops(state);
}

/** `unlock` must run inside a key press or a tap, because browsers keep a page silent before that. */
export function createSound() {
  let state = null;
  let ambience = 0;

  function unlock() {
    const AudioContextClass = globalThis.AudioContext || globalThis.webkitAudioContext;
    if (!AudioContextClass) return;
    if (!state) {
      const context = new AudioContextClass();
      state = { context, masterGain: createMasterChain(context), noiseBuffer: createNoiseBuffer(context), clips: null, loops: null, ambience };
      loadSounds(state).catch((error) => console.warn("Not all sounds could be loaded.", error));
    }
    // Without sound the game still works, so a refused start is not an error.
    if (state.context.state === "suspended") state.context.resume().catch(() => {});
  }

  /** `code` holds the sound and its fighter. Sounds are dropped, not kept, while the page cannot play. */
  function play(code) {
    if (!state || state.context.state !== "running" || document.hidden) return;
    SOUNDS[code % FIGHTER_STEP](state, FIGHTER_SOUNDS[Math.floor(code / FIGHTER_STEP)]);
  }

  /** The number of the place to hear in the background. 0 is silence. */
  function setAmbience(place) {
    if (place === ambience) return;
    ambience = place;
    if (!state) return;
    state.ambience = place;
    fadeLoops(state);
  }

  /** The street must not go on while the page is not on the screen. */
  function pauseWhenHidden() {
    if (!state) return;
    const change = document.hidden ? state.context.suspend() : state.context.resume();
    change.catch((error) => console.warn("The sound could not change.", error));
  }
  document.addEventListener("visibilitychange", pauseWhenHidden);

  return { play, setAmbience, unlock };
}
