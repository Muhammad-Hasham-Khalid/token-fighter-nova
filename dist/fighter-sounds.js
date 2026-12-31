// The voice and the sounds of the moves of each fighter, in the order of engine/data/fighters.json.
// A move sounds like what the sprite does: a blade cuts, a bow twangs, a staff hums.
// A clip comes from sounds.mp3. `rate` 2 is one octave higher and twice as fast.

const clip = (name, volume = 0.5, rate = 1, delay = 0) => ({ clip: name, volume, rate, delay });
const tone = (waveform, frequency, endFrequency, duration, volume, delay = 0, extra = {}) =>
  ({ waveform, frequency, endFrequency, duration, volume, delay, ...extra });
const noise = (filterType, filterFrequency, endFilterFrequency, duration, volume, delay = 0, extra = {}) =>
  ({ isNoise: true, filterType, filterFrequency, endFilterFrequency, duration, volume, delay, ...extra });
const rise = { attack: 0.5 };

/** A short crackle of electricity. */
const zap = (delay, volume) => [
  noise("highpass", 3200, 5200, 0.05, volume, delay),
  tone("square", 1900, 240, 0.07, volume * 0.5, delay + 0.02, { filterType: "bandpass", filterFrequency: 2400, filterQ: 2 }),
  noise("highpass", 2600, 4800, 0.09, volume * 0.8, delay + 0.06),
];

/**
 * `voice`: the made-up speech. `syllables` are steps in semitones from `pitch`.
 * `step`: how heavy the feet are. `charge` plays for 1.8 seconds while the answer grows, `swing` and
 * `hit` belong to the first move, `bigSwing` and `bigHit` to the finisher. `motif` is for Overclock and a win.
 */
export const FIGHTER_SOUNDS = Object.freeze([
  { // Hai-Q, the ronin: he draws his katana, and the wind goes with it. He speaks in five beats.
    voice: { waveform: "triangle", pitch: 330, syllables: [0, 3, 5, 3, 0], length: 0.07, gap: 0.09 },
    step: { rate: 1.1, volume: 0.35 },
    charge: [clip("drawKnife1", 0.5, 0.7), noise("bandpass", 500, 2200, 1.7, 0.16, 0, rise)],
    swing: [clip("blade_01", 0.6, 1.25)],
    bigSwing: [clip("blade_03", 0.6, 1.0), clip("sfx100v2_air_02", 0.5, 1.6, 0.03)],
    hit: [clip("knifeSlice2", 0.7, 1.3)],
    bigHit: [clip("knifeSlice", 0.8, 0.9), clip("sfx100v2_air_03", 0.6, 0.7), clip("knifeSlice2", 0.5, 1.1, 0.1)],
    motif: [0, 3, 5, 7, 12],
  },
  { // Loona, the moon witch: a staff that hums and a ball of moonlight. Long vowels.
    voice: { waveform: "sine", pitch: 520, syllables: [0, 7, 4, 9], length: 0.16, gap: 0.12 },
    step: { rate: 1.2, volume: 0.3 },
    charge: [tone("sine", 131, 262, 1.75, 0.16, 0, rise), tone("sine", 196, 392, 1.75, 0.1, 0, rise), clip("item_gem_04", 0.25, 0.6, 0.5)],
    swing: [clip("sfx100v2_air_03", 0.5, 0.9), clip("spell_02", 0.45, 1.3)],
    bigSwing: [clip("spell_01", 0.6, 0.9), clip("teleport_01", 0.4, 0.8)],
    hit: [clip("item_gem_01", 0.55, 1.0), clip("spell_02", 0.5, 0.9)],
    bigHit: [clip("spell_01", 0.7, 0.6), clip("bfh1_glass_breaking_03", 0.4, 0.8, 0.05), clip("slam_02", 0.5, 0.8)],
    motif: [0, 4, 7, 11, 14],
  },
  { // Deep Sneak, the ninja: a blade that is hardly heard, then steel.
    voice: { waveform: "sine", pitch: 185, syllables: [0, -2, 0], length: 0.09, gap: 0.16 },
    step: { rate: 1.4, volume: 0.18 },
    charge: [clip("cloth1", 0.35, 0.8), clip("drawKnife3", 0.4, 0.6, 0.7)],
    swing: [clip("knifeSlice2", 0.45, 1.8)],
    bigSwing: [clip("blade_02", 0.5, 1.4), clip("knifeSlice2", 0.4, 1.7, 0.05)],
    hit: [clip("chop", 0.7, 1.4)],
    bigHit: [clip("knifeSlice", 0.7, 1.2), clip("chop", 0.7, 1.1, 0.05), clip("metal_hit_02", 0.4, 1.3, 0.1)],
    motif: [0, 1, 5, 7, 8],
  },
  { // Terra Cotta, the giant: a cleaver as long as he is, dragged over the ground. A very low voice.
    voice: { waveform: "sawtooth", pitch: 92, syllables: [0, 0, -3], length: 0.14, gap: 0.17 },
    step: { rate: 0.65, volume: 0.6 },
    charge: [clip("metal_sheet_01", 0.45, 0.45), clip("bfh1_rock_falling_01", 0.3, 0.5, 0.5), noise("lowpass", 90, 300, 1.8, 0.4, 0, rise)],
    swing: [clip("sfx100v2_air_03", 0.7, 0.55), clip("blade_02", 0.5, 0.65, 0.04)],
    bigSwing: [clip("sfx100v2_air_03", 0.8, 0.42), clip("blade_03", 0.6, 0.55, 0.05)],
    hit: [clip("chop", 0.8, 0.65), clip("slam_02", 0.6, 1.0)],
    bigHit: [clip("bfh1_rock_breaking_01", 0.7, 0.7), clip("slam_03", 0.8, 0.6), clip("metal_slam_01", 0.4, 0.6, 0.03)],
    motif: [-12, -12, -5, -7, 0],
  },
  { // Queen Q, the archer: a bow that creaks, a string and an arrow in wood. Quick chatter.
    voice: { waveform: "triangle", pitch: 440, syllables: [0, 2, 4, 5, 7, 9], length: 0.045, gap: 0.05 },
    step: { rate: 1.25, volume: 0.3 },
    charge: [clip("wood_squeak_01", 0.4, 0.55), clip("wood_squeak_01", 0.35, 0.7, 0.85), tone("sawtooth", 110, 190, 1.7, 0.07, 0, { ...rise, filterType: "lowpass", filterFrequency: 700 })],
    swing: [clip("spring_03", 0.55, 1.5), clip("sfx100v2_air_03", 0.35, 1.7, 0.03)],
    bigSwing: [clip("spring_03", 0.65, 1.15), clip("sfx100v2_air_03", 0.5, 1.4, 0.03)],
    hit: [clip("wood_hit_05", 0.7, 1.7)],
    bigHit: [clip("wood_hit_05", 0.8, 1.2), clip("chop", 0.6, 1.0), clip("spring_03", 0.25, 2.2, 0.05)],
    motif: [0, 4, 7, 12, 16],
  },
  { // Solaro, the fire breather, who loves his own voice.
    voice: { waveform: "sawtooth", pitch: 160, syllables: [0, 4, 7, 12], length: 0.13, gap: 0.12 },
    step: { rate: 1.0, volume: 0.35 },
    charge: [clip("spell_fire_03", 0.5, 0.95), noise("bandpass", 300, 1500, 1.8, 0.26, 0, rise)],
    swing: [clip("spell_fire_01", 0.6, 1.3)],
    bigSwing: [clip("spell_fire_06", 0.8, 0.7), clip("spell_fire_01", 0.5, 0.9, 0.04)],
    hit: [clip("spell_fire_06", 0.6, 1.6)],
    bigHit: [clip("spell_fire_06", 0.8, 0.6), clip("spell_fire_03", 0.5, 1.3, 0.05), noise("lowpass", 700, 120, 0.7, 0.6)],
    motif: [0, 7, 12, 16, 19],
  },
  { // Sonny Ette, the duellist: a curved blade with lightning in it, and a bow of the head.
    voice: { waveform: "triangle", pitch: 260, syllables: [0, 2, 0, 5, 4], length: 0.08, gap: 0.08 },
    step: { rate: 1.15, volume: 0.35 },
    charge: [clip("drawKnife2", 0.45, 0.9), ...zap(0.5, 0.16), ...zap(1.0, 0.2), ...zap(1.4, 0.24)],
    swing: [clip("blade_01", 0.55, 1.5), ...zap(0.04, 0.3)],
    bigSwing: [clip("blade_03", 0.6, 1.2), ...zap(0.02, 0.35), ...zap(0.1, 0.35)],
    hit: [clip("knifeSlice2", 0.55, 1.5), ...zap(0.02, 0.45)],
    bigHit: [clip("sfx100v2_thunder_01", 0.7, 1.4), clip("knifeSlice", 0.5, 1.2), ...zap(0, 0.5), ...zap(0.12, 0.4)],
    motif: [0, 5, 4, 9, 12],
  },
  { // Neon Twins: four blades, and every cut twice, because the second one is always a little late.
    voice: { waveform: "square", pitch: 294, syllables: [0, 7, 0, 7], length: 0.06, gap: 0.075, echo: 1.02 },
    step: { rate: 0.85, volume: 0.45 },
    charge: [clip("drawKnife2", 0.4, 1.0), clip("drawKnife2", 0.4, 1.1, 0.12), tone("sawtooth", 110, 440, 1.75, 0.06, 0, { ...rise, filterType: "lowpass", filterFrequency: 1500 })],
    swing: [clip("blade_02", 0.5, 1.2), clip("blade_02", 0.45, 1.35, 0.07)],
    bigSwing: [clip("blade_03", 0.55, 0.95), clip("blade_03", 0.5, 1.07, 0.08)],
    hit: [clip("knifeSlice2", 0.6, 1.0), clip("knifeSlice2", 0.55, 1.15, 0.07)],
    bigHit: [clip("knifeSlice", 0.7, 0.85), clip("knifeSlice", 0.6, 0.95, 0.08), clip("metal_hit_02", 0.45, 0.8, 0.04)],
    motif: [0, 12, 7, 12, 19],
  },
  { // Kimmy K.O., the hunter: a long spear, a thrust and a throw of the shoulder.
    voice: { waveform: "triangle", pitch: 230, syllables: [0, 0, 2, 0, 0, -3], length: 0.06, gap: 0.075 },
    step: { rate: 1.1, volume: 0.35 },
    charge: [clip("cloth1", 0.4, 0.9), clip("wood_squeak_01", 0.25, 0.9, 0.6), noise("bandpass", 300, 900, 1.7, 0.14, 0, rise)],
    swing: [clip("sfx100v2_air_03", 0.65, 1.1)],
    bigSwing: [clip("sfx100v2_air_02", 0.7, 1.7), clip("sfx100v2_air_03", 0.6, 0.8, 0.05)],
    hit: [clip("chop", 0.75, 1.0), clip("wood_hit_05", 0.35, 1.0, 0.02)],
    bigHit: [clip("knifeSlice", 0.7, 0.75), clip("chop", 0.8, 0.8, 0.03), clip("slam_02", 0.6, 0.9, 0.05)],
    motif: [0, 2, 4, 7, 9],
  },
  { // Magnum Opie, the king: a broadsword out of its sheath, and one small bell, because he insists.
    voice: { waveform: "sawtooth", pitch: 130, syllables: [0, 4, 2, 0], length: 0.15, gap: 0.19 },
    step: { rate: 0.95, volume: 0.4 },
    charge: [clip("drawKnife2", 0.55, 0.65), tone("sawtooth", 98, 147, 1.75, 0.09, 0, { ...rise, filterType: "lowpass", filterFrequency: 700 })],
    swing: [clip("blade_03", 0.6, 1.05)],
    bigSwing: [clip("blade_03", 0.65, 0.8), clip("sfx100v2_air_03", 0.5, 0.75)],
    hit: [clip("metal_hit_04", 0.6, 1.0), clip("knifeSlice2", 0.4, 0.9)],
    bigHit: [clip("metal_slam_01", 0.8, 0.8), clip("knifeSlice", 0.6, 0.8), clip("bell_01", 0.25, 1.2, 0.14)],
    motif: [0, 0, 7, 4, 12],
  },
  { // Astronaut Astro: a greatsword that ends in the ground, and a voice over the radio.
    voice: { waveform: "square", pitch: 210, syllables: [0, 2, -1, 0], length: 0.09, gap: 0.1, radio: true },
    step: { rate: 0.75, volume: 0.55 },
    charge: [clip("metal_sheet_01", 0.4, 0.6), clip("drawKnife1", 0.4, 0.5, 0.6), noise("lowpass", 120, 420, 1.8, 0.3, 0, rise)],
    swing: [clip("sfx100v2_air_03", 0.7, 0.65), clip("blade_02", 0.45, 0.8, 0.03)],
    bigSwing: [clip("sfx100v2_air_03", 0.75, 0.5), clip("blade_03", 0.5, 0.7, 0.04)],
    hit: [clip("metal_hit_04", 0.6, 0.75), clip("slam_02", 0.5, 1.1)],
    bigHit: [clip("bfh1_rock_breaking_01", 0.8, 0.85), clip("stones_03", 0.5, 0.9, 0.12), clip("slam_03", 0.8, 0.7)],
    motif: [0, 7, 14, 12, 19],
  },
  { // Fabella, the storyteller: a wand, smoke and a sentence that never ends.
    voice: { waveform: "sine", pitch: 350, syllables: [0, 2, 4, 2, 5, 4, 7, 5], length: 0.07, gap: 0.07 },
    step: { rate: 1.1, volume: 0.3 },
    charge: [clip("teleport_02", 0.4, 0.95), clip("item_gem_04", 0.2, 0.9, 0.9)],
    swing: [clip("spell_02", 0.5, 1.5)],
    bigSwing: [clip("spell_01", 0.6, 0.8), clip("teleport_01", 0.45, 1.3)],
    hit: [clip("spell_02", 0.5, 2.0), clip("sfx100v2_air_03", 0.45, 0.9, 0.02)],
    bigHit: [clip("teleport_01", 0.6, 0.6), clip("spell_01", 0.6, 0.6), clip("item_gem_04", 0.4, 1.5, 0.15), noise("lowpass", 900, 150, 0.5, 0.5)],
    motif: [0, 4, 9, 7, 12],
  },
  { // Shelly Cartwrong, the builder: a tote full of loose things, dragged over the street. Every sentence goes up, like a question.
    voice: { waveform: "square", pitch: 392, syllables: [0, 4, 2, 7, 11], length: 0.055, gap: 0.065 },
    step: { rate: 0.8, volume: 0.45 },
    charge: [clip("cloth1", 0.5, 0.6), clip("wood_squeak_01", 0.35, 1.2, 0.4), clip("item_gem_04", 0.25, 1.6, 0.8), clip("cloth1", 0.45, 0.8, 1.1), clip("spring_03", 0.25, 1.8, 1.4)],
    swing: [clip("cloth1", 0.6, 0.8), clip("sfx100v2_air_03", 0.6, 0.75)],
    bigSwing: [clip("sfx100v2_air_02", 0.7, 1.1), clip("cloth1", 0.6, 0.6, 0.05), clip("sfx100v2_air_03", 0.5, 0.6, 0.12)],
    hit: [clip("cloth1", 0.7, 0.5), clip("wood_hit_05", 0.6, 0.8), clip("item_gem_01", 0.3, 1.5, 0.05)],
    bigHit: [clip("slam_02", 0.7, 0.9), clip("bfh1_glass_breaking_03", 0.35, 1.3, 0.05), clip("wood_hit_05", 0.6, 0.6, 0.02), clip("spring_03", 0.35, 0.9, 0.15)],
    motif: [0, 4, 7, 11, 10],
  },
  { // Spex, the agent of Extend Commerce: a cable that cracks, firm boots and short, sure sentences.
    voice: { waveform: "triangle", pitch: 300, syllables: [0, 5, 3, 0], length: 0.07, gap: 0.07 },
    step: { rate: 1.05, volume: 0.45 },
    charge: [clip("item_gem_04", 0.3, 0.8), clip("cloth1", 0.35, 1.3, 0.6), clip("metal_hit_02", 0.2, 1.6, 1.2)],
    swing: [clip("sfx100v2_air_03", 0.65, 1.2), clip("cloth1", 0.35, 1.5)],
    bigSwing: [clip("sfx100v2_air_02", 0.7, 1.3), clip("sfx100v2_air_03", 0.5, 0.9, 0.08)],
    hit: [clip("chop", 0.6, 1.3), clip("wood_hit_05", 0.55, 1.1)],
    bigHit: [clip("slam_02", 0.75, 1.05), clip("chop", 0.6, 0.9, 0.02), clip("metal_hit_02", 0.3, 0.9, 0.05)],
    motif: [0, 7, 5, 9, 12],
  },
]);
