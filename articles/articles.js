const articleCategories = document.querySelector("[data-article-filter]");

if (articleCategories) {
  const category = new URLSearchParams(location.search).get("category");
  const links = [...articleCategories.querySelectorAll("a[data-category]")];
  const current = links.find((link) => link.dataset.category === category) ?? links[0];
  current.setAttribute("aria-current", "page");
  document.fonts.ready.then(() => {
    const clipped = current.getBoundingClientRect().right - articleCategories.getBoundingClientRect().right;
    if (clipped > 0) articleCategories.scrollLeft += clipped + 8;
  });
  const articles = [...document.querySelectorAll("[data-article-category]")];
  articles.forEach((article) => {
    article.hidden = Boolean(current.dataset.category) && article.dataset.articleCategory !== current.dataset.category;
  });
  document.querySelector(".article-empty").hidden = articles.some((article) => !article.hidden);
}

document.querySelectorAll("[data-article-recommendations]").forEach((list) => {
  const cards = [...list.children];
  for (let index = cards.length - 1; index > 0; index--) {
    const other = Math.floor(Math.random() * (index + 1));
    [cards[index], cards[other]] = [cards[other], cards[index]];
  }
  list.replaceChildren(...cards.slice(0, 4));
});
