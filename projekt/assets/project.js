/* Progressive enhancement only: all 43 items remain readable without JavaScript. */
(() => {
  "use strict";
  const form = document.querySelector(".filters");
  const search = document.getElementById("content-search");
  const kind = document.getElementById("content-kind");
  const status = document.getElementById("content-status");
  const counter = document.getElementById("result-count");
  const empty = document.querySelector(".empty-state");
  const items = Array.from(document.querySelectorAll(".item"));
  if (!form || !search || !kind || !status || !counter || !empty) return;
  const normalize = value => value.toLocaleLowerCase("pl").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ł/g, "l");
  const entries = items.map(node => ({ node, text: normalize(node.textContent + " " + (node.dataset.searchTitle || "")) }));
  function filter() {
    const query = normalize(search.value.trim());
    let visible = 0;
    entries.forEach(({ node, text }) => {
      const matches = text.includes(query) && (kind.value === "all" || node.dataset.kind === kind.value) && (status.value === "all" || node.dataset.status === status.value);
      node.hidden = !matches;
      if (matches) visible += 1;
    });
    counter.textContent = `Widoczne: ${visible} z ${entries.length}`;
    empty.hidden = visible !== 0;
  }
  form.hidden = false;
  form.addEventListener("submit", event => event.preventDefault());
  search.addEventListener("input", filter);
  kind.addEventListener("change", filter);
  status.addEventListener("change", filter);
  filter();
})();

/* A legacy ID selects a validated link from the generated list, never a URL
 * supplied through the query string. Without JavaScript the list remains usable. */
(() => {
  "use strict";
  const router = document.querySelector("[data-project-router]");
  if (!router) return;
  const key = new URLSearchParams(location.search).get("id");
  if (!key) return;
  const link = Array.from(router.querySelectorAll("a[data-project-key]")).find(node => node.dataset.projectKey === key);
  if (link) {
    const target = new URL(link.href, location.href);
    if (target.origin === "https://dobrestronynl-hub.github.io" &&
/^\/ZSP6\/projekt\/podglady\/(?:page-[1-9]\d*|post-[1-9]\d*|galeria-prac|pedagog-i-psycholog-szkolny)\/[a-f0-9]{40}\/index\.html$/.test(target.pathname) &&
        !target.search && !target.hash) {
      location.replace(target.href);
      return;
    }
  }
  const status = document.getElementById("project-router-status");
  if (status) {
    status.textContent = "Ten podgląd nie jest dostępny. Wybierz przygotowany projekt z listy.";
    status.hidden = false;
  }
})();
