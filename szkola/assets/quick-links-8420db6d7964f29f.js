
(() => {
  "use strict";
  document.querySelectorAll("[data-school-shortcuts]").forEach((drawer) => {
    const trigger = drawer.querySelector("summary");
    if (!trigger) return;
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !drawer.open || document.querySelector("dialog[open]")) return;
      event.preventDefault();
      drawer.open = false;
      trigger.focus({ preventScroll: true });
    });
    document.addEventListener("click", (event) => {
      if (drawer.open && event.target instanceof Node && !drawer.contains(event.target)) {
        const restoreFocus = drawer.contains(document.activeElement);
        drawer.open = false;
        if (restoreFocus) trigger.focus({ preventScroll: true });
      }
    });
    drawer.addEventListener("focusout", (event) => {
      if (drawer.open && event.relatedTarget instanceof Node && !drawer.contains(event.relatedTarget)) drawer.open = false;
    });
  });
})();
