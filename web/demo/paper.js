// The newspaper lies folded on the floor. Picked up, the whole front page is sized to fit the screen.
(function () {
  const paper = document.getElementById("how"), floor = document.getElementById("pick-up");
  if (!paper || !floor) return;
  const wide = window.matchMedia("(min-width: 62rem) and (min-height: 38rem) and (min-aspect-ratio: 6/5)");

  function fit() {
    if (!paper.open) return;
    const gap = 8, w = paper.offsetWidth, h = paper.offsetHeight;
    let room = document.documentElement.clientWidth;
    // On a big screen the page stays left of the TV set, which starts just under half way across the room picture.
    const set = wide.matches && document.querySelector("#scene .room");
    if (set) { const r = set.getBoundingClientRect(); room = r.left + r.width * .49; }
    const s = Math.min(1.15, (room - 2 * gap) / w, (window.innerHeight - 2 * gap) / h);
    paper.style.transform = `scale(${s})`;
    paper.style.left = `${Math.max(gap, (room - w * s) / 2)}px`;
    paper.style.top = `${Math.max(gap, (window.innerHeight - h * s) / 2)}px`;
  }
  function pickUp() {
    if (!paper.open) paper.showModal();
    paper.focus({ preventScroll: true });
    fit();
  }

  floor.addEventListener("click", pickUp);
  document.addEventListener("click", (e) => {
    if (e.target.closest('a[href="#how"]')) { e.preventDefault(); pickUp(); }
  });
  document.getElementById("put-down").addEventListener("click", () => paper.close());
  // A click beside the page puts it down too.
  paper.addEventListener("click", (e) => {
    const r = paper.getBoundingClientRect();
    if (e.target === paper && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) paper.close();
  });
  window.addEventListener("resize", fit);
})();
