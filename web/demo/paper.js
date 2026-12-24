// The newspaper on the floor. On a big screen it lies in front of the TV until you pick it up.
(function () {
  const paper = document.getElementById("how"), button = document.getElementById("pick-up");
  if (!paper || !button) return;
  function hold(on) {
    paper.classList.toggle("held", on);
    button.setAttribute("aria-expanded", String(on));
    button.textContent = on ? "Put it down" : "Pick up the paper";
  }
  paper.addEventListener("click", (e) => {
    if (e.target.closest("a")) return;
    if (e.target === button) hold(!paper.classList.contains("held"));
    else if (!paper.classList.contains("held")) hold(true);
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") hold(false); });
  document.addEventListener("click", (e) => { if (!paper.contains(e.target)) hold(false); });
})();
