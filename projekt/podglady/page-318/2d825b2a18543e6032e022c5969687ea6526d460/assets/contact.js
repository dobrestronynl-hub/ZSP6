/* Optional convenience: the ADE remains selectable without JavaScript. */
(() => {
  "use strict";
  const field = document.getElementById("delivery-address");
  const button = document.querySelector("[data-copy-address]");
  const status = document.querySelector("[data-copy-status]");
  if (!field || !button || !status) return;
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      if (!navigator.clipboard?.writeText) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(field.value);
      status.textContent = "Adres e-Doręczeń został skopiowany";
    } catch {
      field.focus();
      field.select();
      status.textContent = "Adres został zaznaczony. Skopiuj go skrótem klawiaturowym lub z menu urządzenia";
    }
  });
})();
