// The voice and the attack sounds of each fighter, in the order of engine/data/fighters.json.
// A clip comes from sounds.mp3. `rate` 2 is one octave higher and twice as fast.

const clip = (name, volume = 0.5, rate = 1, delay = 0) => ({ clip: name, volume, rate, delay });
const tone = (waveform, frequency, endFrequency, duration, volume, delay = 0, extra = {}) =>
  ({ waveform, frequency, endFrequency, duration, volume, delay, ...extra });
const noise = (filterType, filterFrequency, endFilterFrequency, duration, volume, delay = 0, extra = {}) =>
  ({ isNoise: true, filterType, filterFrequency, endFilterFrequency, duration, volume, delay, ...extra });
const rise = { attack: 0.5 };

/**
 * `voice`: the made-up speech. `syllables` are steps in semitones from `pitch`.
 * `charge` plays for 1.8 seconds while the answer grows. `throw` and `hit` are for short answers,
 * `bigThrow` and `bigHit` for long ones. `motif` is for Overclock and a win.
 */
export const FIGHTER_SOUNDS = Object.freeze([
  { // Hai-Q, the ronin: wind and a thin blade. He speaks in five beats.
    voice: { waveform: "triangle", pitch: 330, syllables: [0, 3, 5, 3, 0], length: 0.07, gap: 0.09 },
    charge: [clip("sfx100v2_air_02", 0.3, 0.65), noise("bandpass", 500, 2600, 1.7, 0.2, 0, rise)],
    throw: [clip("blade_01", 0.6, 1.25)],
    bigThrow: [clip("blade_03", 0.6, 1.0), clip("blade_01", 0.5, 1.15, 0.09), clip("blade_01", 0.5, 1.35, 0.18)],
    hit: [clip("knifeSlice2", 0.7, 1.3)],
    bigHit: [clip("knifeSlice", 0.7, 0.9), clip("sfx100v2_air_03", 0.6, 0.7), clip("knifeSlice2", 0.5, 1.1, 0.1)],
    motif: [0, 3, 5, 7, 12],
  },
  { // Loona, the moon: bells, glass and long vowels.
    voice: { waveform: "sine", pitch: 520, syllables: [0, 7, 4, 9], length: 0.16, gap: 0.12 },
    charge: [tone("sine", 262, 1046, 1.75, 0.12, 0, rise), tone("sine", 392, 1568, 1.75, 0.07, 0, rise), clip("item_gem_04", 0.25, 0.6, 0.5)],
    throw: [clip("item_gem_01", 0.6, 1.4)],
    bigThrow: [clip("bell_03", 0.5, 0.8), clip("sfx100v2_air_03", 0.5, 0.6)],
    hit: [clip("item_gem_04", 0.6, 1.2)],
    bigHit: [clip("gong_01", 0.6, 1.3), clip("bfh1_glass_breaking_03", 0.4, 0.8, 0.05)],
    motif: [0, 4, 7, 11, 14],
  },
  { // Deep Sneak, the ninja: nearly silent, then steel.
    voice: { waveform: "sine", pitch: 185, syllables: [0, -2, 0], length: 0.09, gap: 0.16 },
    charge: [clip("cloth1", 0.35, 0.8), clip("cloth1", 0.3, 0.7, 0.8), noise("lowpass", 200, 900, 1.7, 0.16, 0, rise)],
    throw: [clip("knifeSlice2", 0.45, 1.8)],
    bigThrow: [clip("knifeSlice2", 0.5, 1.6), clip("knifeSlice2", 0.5, 1.8, 0.07), clip("knifeSlice2", 0.5, 2.0, 0.14)],
    hit: [clip("chop", 0.7, 1.4)],
    bigHit: [clip("chop", 0.7, 1.1), clip("metal_hit_02", 0.5, 1.3, 0.06), clip("chop", 0.6, 0.9, 0.13)],
    motif: [0, 1, 5, 7, 8],
  },
  { // Terra Cotta, the planet: rubble and a very low voice.
    voice: { waveform: "sawtooth", pitch: 92, syllables: [0, 0, -3], length: 0.14, gap: 0.17 },
    charge: [clip("bfh1_rock_falling_01", 0.4, 0.5), noise("lowpass", 90, 340, 1.8, 0.5, 0, rise)],
    throw: [clip("stones_01", 0.6, 1.2)],
    bigThrow: [clip("stones_03", 0.7, 0.7), noise("lowpass", 300, 120, 0.6, 0.6)],
    hit: [clip("wood_hit_05", 0.8, 0.8), clip("stones_01", 0.4, 1.0, 0.04)],
    bigHit: [clip("bfh1_rock_breaking_01", 0.8, 0.7), clip("slam_03", 0.8, 0.6)],
    motif: [-12, -12, -5, -7, 0],
  },
  { // Queen Q, the archer: strings and quick chatter.
    voice: { waveform: "triangle", pitch: 440, syllables: [0, 2, 4, 5, 7, 9], length: 0.045, gap: 0.05 },
    charge: [tone("sawtooth", 110, 210, 1.7, 0.1, 0, { ...rise, filterType: "lowpass", filterFrequency: 700 }), clip("cloth1", 0.25, 1.3, 0.2)],
    throw: [clip("spring_03", 0.55, 1.5)],
    bigThrow: [clip("spring_03", 0.5, 1.2), clip("spring_03", 0.45, 1.4, 0.06), clip("spring_03", 0.45, 1.6, 0.12), clip("sfx100v2_air_03", 0.4, 1.2, 0.1)],
    hit: [clip("wood_hit_05", 0.6, 1.8)],
    bigHit: [0, 0.05, 0.1, 0.16, 0.23].map((delay, i) => clip("wood_hit_05", 0.6, 1.4 + i * 0.15, delay)),
    motif: [0, 4, 7, 12, 16],
  },
  { // Solaro, the sun: fire and a man who loves his own voice.
    voice: { waveform: "sawtooth", pitch: 160, syllables: [0, 4, 7, 12], length: 0.13, gap: 0.12 },
    charge: [clip("spell_fire_03", 0.5, 0.95), noise("bandpass", 300, 1500, 1.8, 0.3, 0, rise)],
    throw: [clip("spell_fire_06", 0.6, 1.4)],
    bigThrow: [clip("spell_fire_06", 0.8, 0.7), clip("cannon_01", 0.35, 0.8)],
    hit: [clip("spell_fire_06", 0.6, 1.8), clip("hit_03", 0.5, 1.2)],
    bigHit: [clip("explosion_01", 0.8, 1.1), clip("spell_fire_06", 0.6, 0.6, 0.05)],
    motif: [0, 7, 12, 16, 19],
  },
  { // Sonny Ette, the duellist: a rapier, a bow of the head and applause for himself.
    voice: { waveform: "triangle", pitch: 260, syllables: [0, 2, 0, 5, 4], length: 0.08, gap: 0.08 },
    charge: [tone("triangle", 330, 660, 1.7, 0.1, 0, { ...rise, detuneCents: 5 }), clip("blade_03", 0.3, 0.6, 1.0)],
    throw: [clip("blade_01", 0.55, 1.6)],
    bigThrow: [clip("blade_03", 0.6, 1.3), clip("cloth1", 0.4, 1.5, 0.05)],
    hit: [clip("metal_hit_02", 0.55, 1.7)],
    bigHit: [clip("knifeSlice", 0.6, 1.3), clip("metal_hit_02", 0.5, 1.4, 0.09), clip("bell_01", 0.35, 1.2, 0.16)],
    motif: [0, 5, 4, 9, 12],
  },
  { // Neon Twins: two synth voices, always a little apart.
    voice: { waveform: "square", pitch: 294, syllables: [0, 7, 0, 7], length: 0.06, gap: 0.075, echo: 1.02 },
    charge: [tone("sawtooth", 110, 880, 1.75, 0.09, 0, { ...rise, filterType: "lowpass", filterFrequency: 1800 }), tone("sawtooth", 112, 894, 1.75, 0.09, 0, { ...rise, filterType: "lowpass", filterFrequency: 1800 })],
    throw: [clip("retro_laser_01", 0.45, 1.6)],
    bigThrow: [clip("retro_laser_02", 0.5, 1.2), clip("retro_laser_01", 0.4, 0.8)],
    hit: [clip("shoot_01", 0.6, 1.2)],
    bigHit: [clip("retro_explosion", 0.7, 0.9), clip("shoot_01", 0.5, 0.7, 0.05)],
    motif: [0, 12, 7, 12, 19],
  },
  { // Kimmy K.O., the reader: turning pages and a very heavy book.
    voice: { waveform: "triangle", pitch: 230, syllables: [0, 0, 2, 0, 0, -3], length: 0.06, gap: 0.075 },
    charge: [clip("bookFlip1", 0.5, 1.2), clip("bookFlip1", 0.5, 1.3, 0.55), clip("bookFlip1", 0.5, 1.5, 1.05), clip("bookFlip1", 0.5, 1.8, 1.4)],
    throw: [clip("paper_02", 0.55, 1.5)],
    bigThrow: [clip("sfx100v2_air_03", 0.6, 0.8), clip("book_03", 0.5, 1.3)],
    hit: [clip("bookClose", 0.8, 1.2)],
    bigHit: [clip("bookPlace1", 0.9, 0.7), clip("slam_02", 0.7, 0.9, 0.02), clip("paper_02", 0.4, 0.8, 0.2)],
    motif: [0, 2, 4, 7, 9],
  },
  { // Magnum Opie, the king: brass, bells and a golden sword from above.
    voice: { waveform: "sawtooth", pitch: 130, syllables: [0, 4, 2, 0], length: 0.15, gap: 0.19 },
    charge: [tone("sawtooth", 98, 196, 1.75, 0.12, 0, { ...rise, filterType: "lowpass", filterFrequency: 900 }), tone("sawtooth", 147, 294, 1.75, 0.1, 0, { ...rise, filterType: "lowpass", filterFrequency: 900 })],
    throw: [clip("bell_01", 0.45, 1.5), clip("blade_03", 0.45, 1.1, 0.04)],
    bigThrow: [clip("gong_02", 0.5, 1.6), clip("blade_03", 0.6, 0.7, 0.05)],
    hit: [clip("metal_hit_04", 0.6, 1.0)],
    bigHit: [clip("metal_slam_01", 0.8, 0.7), clip("gong_01", 0.6, 0.8), clip("bell_03", 0.4, 1, 0.15)],
    motif: [0, 0, 7, 4, 12],
  },
  { // Astronaut Astro: a rocket, and a voice over the radio.
    voice: { waveform: "square", pitch: 210, syllables: [0, 2, -1, 0], length: 0.09, gap: 0.1, radio: true },
    charge: [clip("rocket_01", 0.7, 1.1), noise("lowpass", 160, 1300, 1.8, 0.4, 0, rise)],
    throw: [clip("fw_02", 0.5, 1.5)],
    bigThrow: [clip("cannon_01", 0.6, 0.8), clip("rocket_01", 0.7, 1.7)],
    hit: [clip("bang_09", 0.6, 1.5)],
    bigHit: [clip("explosion_01", 0.8, 0.8), clip("bang_03", 0.7, 0.8, 0.12)],
    motif: [0, 7, 14, 12, 19],
  },
  { // Fabella, the storyteller: magic, and a sentence that never ends.
    voice: { waveform: "sine", pitch: 350, syllables: [0, 2, 4, 2, 5, 4, 7, 5], length: 0.07, gap: 0.07 },
    charge: [clip("teleport_02", 0.4, 0.95), clip("bookFlip1", 0.3, 0.9, 0.1)],
    throw: [clip("spell_02", 0.5, 1.5)],
    bigThrow: [clip("spell_01", 0.6, 0.8), clip("teleport_01", 0.45, 1.3)],
    hit: [clip("spell_02", 0.5, 2.0), clip("item_gem_01", 0.4, 1.8, 0.05)],
    bigHit: [clip("sfx100v2_thunder_01", 0.7, 1.4), clip("spell_01", 0.5, 0.6), clip("item_gem_04", 0.4, 1.5, 0.15)],
    motif: [0, 4, 9, 7, 12],
  },
]);
