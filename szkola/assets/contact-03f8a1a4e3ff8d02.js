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

/* Local demonstration only: no requests, tracking, submissions or external search. */
(() => {
  "use strict";
  const dialog = document.getElementById("contact-help-dialog");
  const dataset = window.ZSP6_CONTACT_HELP;
  const triggers = Array.from(document.querySelectorAll("[data-contact-open]"));
  const close = document.querySelector("[data-help-close]");
  const query = document.getElementById("help-query");
  const clear = document.querySelector("[data-help-clear]");
  const reset = document.querySelector("[data-help-reset]");
  const list = document.querySelector("[data-help-questions]");
  const count = document.querySelector("[data-help-count]");
  const empty = document.querySelector("[data-help-empty]");
  const answer = document.querySelector("[data-help-answer]");
  const answerTitle = document.getElementById("help-answer-title");
  const answerText = document.querySelector("[data-help-answer-text]");
  const answerLink = document.querySelector("[data-help-answer-link]");
  const revealNote = document.querySelector("[data-help-reveal-note]");
  const revealButtons = Array.from(document.querySelectorAll("[data-help-reveal]"));
  const contactValues = Array.from(document.querySelectorAll("[data-help-value]"));
  if (!dialog || typeof dialog.showModal !== "function" || typeof dialog.close !== "function" ||
      !dataset || dataset.schemaVersion !== 1 || dataset.mode !== "demo" || !Array.isArray(dataset.items) ||
      !close || !query || !clear || !reset || !list || !count || !empty || !answer ||
      !answerTitle || !answerText || !answerLink || !revealNote) return;
  const normalize = value => String(value).toLocaleLowerCase("pl").normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "").replace(/ł/g, "l");
  const entries = dataset.items.filter(item => item && typeof item.id === "string" &&
    typeof item.title === "string" && typeof item.answer === "string" && Array.isArray(item.keywords))
    .map(item => ({ ...item, searchable: normalize([item.title, ...item.keywords].join(" ")) }));
  if (!entries.length) return;
  let returnFocus = null;
  let selected = null;

  const projectLinks = new Set(["#adres", "#delivery-address", "/ZSP6/szkola/deklaracja-dostepnosci/", "/ZSP6/szkola/dla-rodzicow/", "/ZSP6/szkola/dla-uczniow/", "/ZSP6/szkola/rekrutacja/"]);
  const safeSchoolLink = link => {
    if (!link || typeof link.label !== "string" || !projectLinks.has(link.url)) return null;
    return new URL(link.url, document.baseURI).href;
  };
  answerLink.addEventListener("click", () => {
    const target = new URL(answerLink.href);
    if (target.pathname !== location.pathname || !target.hash) return;
    const section = document.getElementById(target.hash.slice(1));
    if (!section) return;
    dialog.addEventListener("close", () => {
      if (!section.hasAttribute("tabindex")) section.setAttribute("tabindex", "-1");
      section.focus({preventScroll: true});
      section.scrollIntoView();
    }, {once: true});
    dialog.close();
  });

  const hideAnswer = () => {
    selected = null;
    answer.hidden = true;
    answerTitle.textContent = "";
    answerText.textContent = "";
    answerLink.hidden = true;
    answerLink.removeAttribute("href");
  };

  function showAnswer(item) {
    selected = item.id;
    answerTitle.textContent = item.title;
    answerText.textContent = item.answer;
    const url = safeSchoolLink(item.link);
    answerLink.hidden = !url;
    if (url) {
      answerLink.href = url;
      answerLink.textContent = item.link.label;
    } else answerLink.removeAttribute("href");
    answer.hidden = false;
    Array.from(list.querySelectorAll("button")).forEach(button => {
      button.setAttribute("aria-expanded", String(button.dataset.question === selected));
    });
    answerTitle.focus();
  }

  function renderQuestions() {
    const words = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
    const results = entries.filter(item => words.every(word => item.searchable.includes(word)));
    list.replaceChildren();
    results.forEach(item => {
      const row = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.question = item.id;
      button.textContent = item.title;
      button.setAttribute("aria-controls", "help-answer-panel");
      button.setAttribute("aria-expanded", String(item.id === selected));
      button.addEventListener("click", () => showAnswer(item));
      row.append(button);
      list.append(row);
    });
    count.textContent = words.length ? `Wyniki w demonstracji: ${results.length}` : `Przykładowe pytania: ${results.length}`;
    clear.hidden = !query.value;
    empty.hidden = results.length !== 0;
    list.hidden = results.length === 0;
  }

  function resetSearch() {
    query.value = "";
    hideAnswer();
    renderQuestions();
    query.focus();
  }

  function openHelp(trigger) {
    returnFocus = trigger;
    query.value = "";
    hideAnswer();
    revealButtons.forEach(button => { button.hidden = false; });
    contactValues.forEach(link => { link.hidden = true; });
    revealNote.textContent = "Odkrycie danych nie rozpoczyna połączenia ani nie otwiera poczty.";
    renderQuestions();
    try { dialog.showModal(); }
    catch {
      const fallback = document.querySelector(`[data-contact-fallback="${trigger.dataset.contactOpen}"]`);
      if (fallback) { fallback.hidden = false; trigger.hidden = true; fallback.focus(); }
      return;
    }
    query.focus();
  }

  triggers.forEach(trigger => {
    const kind = trigger.dataset.contactOpen;
    if (kind !== "phone" && kind !== "email") return;
    const fallback = document.querySelector(`[data-contact-fallback="${kind}"]`);
    if (!fallback) return;
    trigger.addEventListener("click", () => openHelp(trigger));
    fallback.hidden = true;
    trigger.hidden = false;
  });
  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => {
    if (returnFocus?.isConnected && !returnFocus.hidden) returnFocus.focus({ preventScroll: true });
    returnFocus = null;
  });
  query.addEventListener("input", () => { hideAnswer(); renderQuestions(); });
  clear.addEventListener("click", resetSearch);
  reset.addEventListener("click", resetSearch);
  revealButtons.forEach(button => {
    button.addEventListener("click", () => {
      const link = contactValues.find(item => item.dataset.helpValue === button.dataset.helpReveal);
      if (!link) return;
      button.hidden = true;
      link.hidden = false;
      revealNote.textContent = button.dataset.helpReveal === "phone"
        ? "Numer jest widoczny. Dopiero jego wybranie otworzy aplikację do połączeń."
        : "Adres jest widoczny. Dopiero jego wybranie otworzy aplikację pocztową.";
      link.focus();
    });
  });
})();
