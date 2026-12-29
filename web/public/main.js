// Connects the browser to the game in nova.wasm: pixels and sounds out, time, keys and taps in.
// All rules, drawing and state live in the Blood code.
import { createSound } from "./sound.js";

// The same codes as the KEY_ constants in web/game.blood.
const SPECIAL_KEYS = { ArrowLeft: 1, ArrowRight: 2, ArrowUp: 3, ArrowDown: 4, Enter: 13, Escape: 27 };
const LETTER_KEY = /^Key([A-Z])$/;
const SAVE_KEY = "token-fighter-nova";
/** The bit for "without shake" in the settings number. See CALM_BIT in web/game.blood. */
const CALM_SETTING = 2;

const canvas = document.getElementById("screen");
const problem = document.getElementById("problem");

function showProblem(message) {
  canvas.hidden = true;
  problem.hidden = false;
  problem.textContent = message;
}

/** The physical key, so the layout of the hands stays the same on every keyboard. */
function keyCode(event) {
  const letter = LETTER_KEY.exec(event.code);
  return letter ? letter[1].charCodeAt(0) : SPECIAL_KEYS[event.key];
}

/** Fills the window. Scales by whole device pixels when that loses little room. */
function fitCanvas() {
  const ratio = window.devicePixelRatio || 1;
  const room = Math.min((window.innerWidth * ratio) / canvas.width, (window.innerHeight * ratio) / canvas.height);
  const whole = Math.floor(room);
  const isWhole = whole >= 1 && whole >= room * 0.85;
  const scale = isWhole ? whole : room;
  canvas.classList.toggle("is-whole-scale", isWhole);
  canvas.style.width = `${(canvas.width * scale) / ratio}px`;
  canvas.style.height = `${(canvas.height * scale) / ratio}px`;
}

/** A number from an earlier visit that the game accepts, or 0. */
function savedNumber(value) {
  return Number.isInteger(value) && value >= 0 && value <= 0xffffffff ? value : 0;
}

/** XP and settings from an earlier visit. A private window can refuse storage, then the game starts new. */
function loadProgress() {
  const isCalm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fresh = { xp: 0, settings: isCalm ? CALM_SETTING : 0 };
  try {
    const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
    return saved ? { xp: savedNumber(saved.xp), settings: savedNumber(saved.settings) } : fresh;
  } catch (error) {
    console.warn("No saved progress could be read.", error);
    return fresh;
  }
}

function saveProgress(progress) {
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify(progress));
  } catch (error) {
    console.warn("The progress could not be saved.", error);
  }
}

async function loadGame() {
  const { instance } = await WebAssembly.instantiateStreaming(fetch("nova.wasm"));
  instance.exports.__wasm_call_ctors?.();
  return instance.exports;
}

/** The pictures of the game as RGBA bytes. */
async function loadAtlas() {
  const response = await fetch("atlas.png");
  if (!response.ok) throw new Error(`atlas.png gave status ${response.status}`);
  const image = await createImageBitmap(await response.blob());
  const paper = document.createElement("canvas");
  paper.width = image.width;
  paper.height = image.height;
  const context = paper.getContext("2d", { willReadFrequently: true });
  context.drawImage(image, 0, 0);
  return context.getImageData(0, 0, image.width, image.height).data;
}

function start([game, atlas]) {
  const width = game.nova_width();
  const height = game.nova_height();
  const count = width * height;
  const atlasCount = game.nova_atlas_width() * game.nova_atlas_height();
  if (atlas.length !== atlasCount * 4) throw new Error("atlas.png does not belong to this nova.wasm.");
  let progress = loadProgress();
  const seed = crypto.getRandomValues(new Uint32Array(2));
  const handle = game.nova_new(seed[0], seed[1], progress.settings, progress.xp);
  // One piece of memory, first for the pictures and then for each frame.
  const address = game.blood_alloc(Math.max(count, atlasCount) * 4, 16) >>> 0;
  if (handle === 0n || address === 0) throw new Error("The game could not get enough memory.");
  new Uint8Array(game.memory.buffer, address, atlas.length).set(atlas);
  game.nova_load_atlas(handle, address, atlasCount);

  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext("2d", { alpha: false });
  const sound = createSound();
  fitCanvas();
  window.addEventListener("resize", fitCanvas);

  window.addEventListener("keydown", (event) => {
    const code = keyCode(event);
    if (code === undefined || event.repeat || event.ctrlKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    sound.unlock();
    game.nova_key(handle, code);
  });

  canvas.addEventListener("pointerdown", (event) => {
    sound.unlock();
    const box = canvas.getBoundingClientRect();
    const x = Math.floor(((event.clientX - box.left) / box.width) * width);
    const y = Math.floor(((event.clientY - box.top) / box.height) * height);
    game.nova_tap(handle, x, y);
  });

  function keepProgress() {
    const xp = game.nova_xp(handle);
    const settings = game.nova_settings(handle);
    if (xp === progress.xp && settings === progress.settings) return;
    progress = { xp, settings };
    saveProgress(progress);
  }

  let previous = performance.now();
  function frame(now) {
    game.nova_frame(handle, (now - previous) / 1000, address, count);
    previous = now;
    sound.play(game.nova_sounds(handle));
    keepProgress();
    // Made again each frame, because the memory can move when it grows.
    const pixels = new Uint8ClampedArray(game.memory.buffer, address, count * 4);
    context.putImageData(new ImageData(pixels, width, height), 0, 0);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

Promise.all([loadGame(), loadAtlas()])
  .then(start)
  .catch((error) => {
    console.error(error);
    showProblem("The game did not start. Reload the page, or try a current version of your browser.");
  });
