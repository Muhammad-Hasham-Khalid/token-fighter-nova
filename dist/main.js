// Connects the browser to the game in nova.wasm: pixels, texts and sounds out, time, keys and taps in.
// All rules, drawing and state live in the Blood code.
import { createSound } from "./sound.js";
import { createWriter } from "./writer.js";

// The same codes as the KEY_ constants in web/game.blood.
const SPECIAL_KEYS = { ArrowLeft: 1, ArrowRight: 2, ArrowUp: 3, ArrowDown: 4, Enter: 13, Escape: 27 };
/** Letters and digits have the code of their character. */
const CHARACTER_KEY = /^(?:Key|Digit)([A-Z0-9])$/;
const SIGN_KEYS = { Minus: 45, Equal: 61 };
const SAVE_KEY = "token-fighter-nova";
/** The bit for "without shake" in the settings number. See CALM_BIT in web/game.blood. */
const CALM_SETTING = 2;
/** How much the picture may be stretched in one direction to leave no border. */
const MOST_STRETCH = 1.12;
const LARGEST_STEP = 4;
const READING_FONT = "Nova Reading";
const READING_FONT_FILE = "BarlowSemiCondensed-SemiBold.ttf";
/** Room for the texts of one picture, in numbers. */
const TEXT_ROOM = 8192;
/** The numbers before the characters of a text. See `Canvas.present_texts` in web/canvas.blood. */
const TEXT_HEADER = 6;
/** Room for a prompt of the player, in bytes: 80 characters of at most four. */
const WORDS_ROOM = 320;

const canvas = document.getElementById("screen");
const problem = document.getElementById("problem");

function showProblem(message) {
  canvas.hidden = true;
  problem.hidden = false;
  problem.textContent = message;
}

/** The physical key, so the layout of the hands stays the same on every keyboard. */
function keyCode(event) {
  const character = CHARACTER_KEY.exec(event.code);
  return character ? character[1].charCodeAt(0) : (SIGN_KEYS[event.code] ?? SPECIAL_KEYS[event.key]);
}

/**
 * Fills the window. The picture is first made larger in whole steps, so its pixels stay sharp, and the
 * browser then fits it smoothly. A window that nearly has the shape of the game is filled completely.
 */
function fitCanvas(picture) {
  // Not innerWidth, which grows on a phone when something is wider than the screen.
  const { clientWidth, clientHeight } = document.documentElement;
  const scale = Math.min(clientWidth / picture.width, clientHeight / picture.height);
  const step = Math.min(Math.max(Math.ceil(scale * (window.devicePixelRatio || 1)), 1), LARGEST_STEP);
  canvas.width = picture.width * step;
  canvas.height = picture.height * step;
  canvas.style.width = `${Math.min(clientWidth, picture.width * scale * MOST_STRETCH)}px`;
  canvas.style.height = `${Math.min(clientHeight, picture.height * scale * MOST_STRETCH)}px`;
}

function toggleFullScreen() {
  const root = document.documentElement;
  const change = document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen?.();
  // A browser may refuse, such as on an iPhone. The game goes on in the window.
  change?.catch((error) => console.warn("No full screen.", error));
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

/** Without the font the game draws these texts itself, only less sharp. */
async function loadReadingFont() {
  const font = new FontFace(READING_FONT, `url(${READING_FONT_FILE})`);
  try {
    document.fonts.add(await font.load());
    return true;
  } catch (error) {
    console.warn("The font could not be loaded.", error);
    return false;
  }
}

/** Reads the texts that the game wants over its picture: place, size, width, color and words. */
function* readTexts(numbers, count) {
  let place = 0;
  for (let index = 0; index < count; index += 1) {
    const [left, base, size, width, color, length] = numbers.subarray(place, place + TEXT_HEADER);
    const start = place + TEXT_HEADER;
    place = start + length;
    yield { left, base, size, width, color, words: String.fromCodePoint(...numbers.subarray(start, place)) };
  }
}

/** Small texts are written at the full size of the window, so they are easier to read than pixels. */
function drawTexts(context, texts, scale) {
  for (const text of texts) {
    context.font = `${text.size * scale}px "${READING_FONT}"`;
    context.fillStyle = `#${text.color.toString(16).padStart(6, "0")}`;
    context.fillText(text.words, text.left * scale, text.base * scale, (text.width + 1) * scale);
  }
}

function start([game, atlas, hasReadingFont]) {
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
  const textAddress = game.blood_alloc(TEXT_ROOM * 4, 16) >>> 0;
  const wordsAddress = game.blood_alloc(WORDS_ROOM, 16) >>> 0;
  if (handle === 0n || address === 0 || textAddress === 0 || wordsAddress === 0) throw new Error("The game could not get enough memory.");
  new Uint8Array(game.memory.buffer, address, atlas.length).set(atlas);
  game.nova_load_atlas(handle, address, atlasCount);
  if (hasReadingFont) game.nova_use_sharp_text(handle);

  const picture = document.createElement("canvas");
  picture.width = width;
  picture.height = height;
  const pictureContext = picture.getContext("2d", { alpha: false });
  const context = canvas.getContext("2d", { alpha: false });
  const sound = createSound();
  fitCanvas(picture);
  window.addEventListener("resize", () => fitCanvas(picture));

  /** Must run inside the key press or tap that asked for it. */
  function answerFullScreen() {
    if (game.nova_wants_full_screen(handle)) toggleFullScreen();
  }

  const writer = createWriter({
    submit(words) {
      const room = new Uint8Array(game.memory.buffer, wordsAddress, WORDS_ROOM);
      const { written } = new TextEncoder().encodeInto(words, room);
      return game.nova_write(handle, wordsAddress, written);
    },
    cancel: () => game.nova_stop_writing(handle),
  });

  function answerWriting() {
    if (game.nova_is_writing(handle)) writer.open();
  }

  window.addEventListener("keydown", (event) => {
    // The keys belong to the text box while it is open.
    if (game.nova_is_writing(handle)) return;
    const code = keyCode(event);
    if (code === undefined || event.repeat || event.ctrlKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    sound.unlock();
    game.nova_key(handle, code);
    answerFullScreen();
    answerWriting();
  });

  canvas.addEventListener("pointerdown", (event) => {
    sound.unlock();
    const box = canvas.getBoundingClientRect();
    const x = Math.floor(((event.clientX - box.left) / box.width) * width);
    const y = Math.floor(((event.clientY - box.top) / box.height) * height);
    game.nova_tap(handle, x, y);
    answerFullScreen();
  });

  // Not at pointerdown, because an iPhone only shows its keyboard after a whole tap.
  canvas.addEventListener("click", answerWriting);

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
    for (let code = game.nova_next_sound(handle); code !== 0; code = game.nova_next_sound(handle)) sound.play(code - 1);
    sound.setAmbience(game.nova_ambience(handle));
    keepProgress();
    // Made again each frame, because the memory can move when it grows.
    const pixels = new Uint8ClampedArray(game.memory.buffer, address, count * 4);
    pictureContext.putImageData(new ImageData(pixels, width, height), 0, 0);
    context.imageSmoothingEnabled = false;
    context.drawImage(picture, 0, 0, canvas.width, canvas.height);
    const textCount = game.nova_texts(handle, textAddress, TEXT_ROOM);
    const numbers = new Uint32Array(game.memory.buffer, textAddress, TEXT_ROOM);
    drawTexts(context, readTexts(numbers, textCount), canvas.width / width);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

Promise.all([loadGame(), loadAtlas(), loadReadingFont()])
  .then(start)
  .catch((error) => {
    console.error(error);
    showProblem("The game did not start. Reload the page, or try a current version of your browser.");
  });
