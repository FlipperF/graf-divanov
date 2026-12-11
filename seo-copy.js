const seoToggle = document.querySelector(".seo-copy-toggle");
const seoContinuation = document.getElementById(seoToggle.getAttribute("aria-controls"));
const seoHeading = document.getElementById("seo-title");

function setSeoExpanded(expanded) {
  seoToggle.setAttribute("aria-expanded", String(expanded));
  seoToggle.firstElementChild.textContent = expanded ? "Свернуть" : "Показать больше";
  seoContinuation.inert = !expanded;
}

setSeoExpanded(false);
seoToggle.hidden = false;
seoToggle.addEventListener("click", (event) => {
  const expanded = seoContinuation.inert;
  setSeoExpanded(expanded);
  if (expanded) {
    if (event.detail === 0) seoContinuation.querySelector("h3").focus({ preventScroll: true });
    return;
  }
  if (event.detail === 0) seoHeading.focus({ preventScroll: true });
  seoHeading.scrollIntoView({ block: "start", behavior: event.detail === 0 ? "instant" : "auto" });
});
seoContinuation.addEventListener("click", (event) => {
  if (event.target.closest('a[href="#"]')) event.preventDefault();
});
