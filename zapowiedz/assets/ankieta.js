/* ZSP6: optional survey invitation. The ordinary link works without JavaScript. */
(() => {
  "use strict";

  const root = document.getElementById("zsp6-home");
  if (!root) return;

  const dialog = root.querySelector("#zsp6-survey-dialog");
  const openLinks = Array.from(root.querySelectorAll("[data-survey-open]"));
  const closeButton = dialog?.querySelector("[data-survey-close]");
  const frame = dialog?.querySelector("[data-survey-frame]");
  if (!dialog || typeof dialog.showModal !== "function" || !closeButton || !frame) return;

  const sessionKey = "zsp6-survey-invitation-shown";
  let returnFocus = null;
  let timer = null;

  const alreadyShown = () => {
    try {
      return window.sessionStorage.getItem(sessionKey) === "1";
    } catch {
      // Storage can be unavailable in private or restricted browser contexts.
      return false;
    }
  };

  const markShown = () => {
    try {
      window.sessionStorage.setItem(sessionKey, "1");
    } catch {
      // The dialog still works if browser storage is disabled.
    }
  };

  const openSurvey = (trigger) => {
    if (dialog.open) return true;
    if (!dialog.isConnected) return false;
    returnFocus = trigger || (
      document.activeElement !== document.body && document.activeElement !== document.documentElement
        ? document.activeElement
        : openLinks[0]
    );

    try {
      dialog.showModal();
    } catch {
      return false;
    }

    window.clearTimeout(timer);
    markShown();
    if (!frame.hasAttribute("src")) frame.src = frame.dataset.src;
    closeButton.focus({ preventScroll: true });
    return true;
  };

  openLinks.forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      if (openSurvey(link)) event.preventDefault();
    });
  });

  closeButton.addEventListener("click", () => dialog.close());

  // Native dialog handles Escape and keeps keyboard focus inside the modal.
  dialog.addEventListener("close", () => {
    if (returnFocus?.isConnected && typeof returnFocus.focus === "function") {
      returnFocus.focus({ preventScroll: true });
    }
    returnFocus = null;
  });

  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });

  if (!alreadyShown()) timer = window.setTimeout(() => openSurvey(), 3000);
})();
