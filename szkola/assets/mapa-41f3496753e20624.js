(() => {
  "use strict";
  document.querySelectorAll("[data-school-map]").forEach((map) => {
    const load = map.querySelector("[data-map-load]");
    const placeholder = map.querySelector("[data-map-placeholder]");
    const target = map.querySelector("[data-map-frame]");
    const status = map.parentElement?.querySelector("[data-map-status]");
    if (!load || !placeholder || !target || !status) return;
    let destination;
    try { destination = new URL(map.dataset.mapSrc); } catch { return; }
    if (destination.origin !== "https://www.google.com" || destination.pathname !== "/maps/embed") return;
    load.hidden = false;
    load.addEventListener("click", () => {
      if (target.querySelector("iframe")) return;
      const frame = document.createElement("iframe");
      frame.title = "Mapa Google. Szkoła przy Strefowej 3 w Tomaszowie Mazowieckim";
      frame.referrerPolicy = "no-referrer";
      frame.allowFullscreen = true;
      frame.loading = "lazy";
      frame.addEventListener("load", () => {
        status.textContent = "Mapa Google została wczytana.";
      }, { once: true });
      frame.addEventListener("error", () => {
        status.textContent = "Mapa jest niedostępna. Użyj odnośnika Otwórz w Mapach Google.";
      }, { once: true });
      frame.src = destination.href;
      target.replaceChildren(frame);
      target.hidden = false;
      placeholder.hidden = true;
      status.textContent = "Wczytywanie mapy Google.";
      frame.focus();
    });
  });
})();
