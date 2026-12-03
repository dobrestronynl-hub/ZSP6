const key = new URLSearchParams(location.search).get("id");
const target = document.getElementById(key);
if (target instanceof HTMLAnchorElement && target.origin === location.origin) {
  location.replace(target.href);
}
