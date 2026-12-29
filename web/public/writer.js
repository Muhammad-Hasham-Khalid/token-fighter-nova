// The text box for a prompt of the player. The game itself reads the words, nothing leaves this page.

// The same numbers as the WRITING_ constants in web/writing.blood.
const ADDED = 0;
const EMPTY = 1;
const USED = 2;
/** The game counts whole characters, and the box counts an emoji as two. */
const MOST_CHARACTERS = 80;
const NOTES = {
  [EMPTY]: "Write something first.",
  [USED]: "Too close to one you already used in this match.",
};

/**
 * `submit` gets the words and returns what became of them. `cancel` runs when the box closes without a
 * new prompt.
 */
export function createWriter({ submit, cancel }) {
  const box = document.getElementById("writer");
  const words = document.getElementById("writer-words");
  const note = document.getElementById("writer-note");

  function showRoom() {
    note.textContent = `${MOST_CHARACTERS - words.value.length} characters left`;
  }

  words.addEventListener("input", showRoom);
  document.getElementById("writer-cancel").addEventListener("click", () => box.close());
  box.addEventListener("close", cancel);
  box.querySelector("form").addEventListener("submit", (event) => {
    event.preventDefault();
    const outcome = submit(words.value);
    if (outcome in NOTES) {
      note.textContent = NOTES[outcome];
      return;
    }
    if (outcome === ADDED) words.value = "";
    box.close();
  });

  return {
    /** Must run inside the key press or tap that asked for it, or a phone shows no keyboard. */
    open() {
      if (box.open) return;
      showRoom();
      box.showModal();
      words.focus();
      words.select();
    },
  };
}
