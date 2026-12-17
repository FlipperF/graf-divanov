const priceCatalog = document.querySelector("[data-price-catalog]");

if (priceCatalog) {
  const navigation = priceCatalog.querySelector(".service-price-nav");
  const search = priceCatalog.querySelector('input[type="search"]');
  const status = priceCatalog.querySelector(".service-price-status");
  const sheets = priceCatalog.querySelector(".service-price-sheets");
  const choices = [...navigation.querySelectorAll("a")];
  const panels = [...sheets.querySelectorAll(".service-price-sheet")];
  const normalize = (text) => text.toLowerCase().replaceAll("ё", "е").replace(/[^а-яa-z0-9]+/g, " ").trim();
  const index = panels.map((panel) => {
    const category = panel.querySelector("h3").textContent;
    return {
      panel,
      groups: [...panel.querySelectorAll("tbody")].map((group) => {
        const title = group.querySelector(".service-price-subgroup")?.textContent || "";
        return {
          group,
          rows: [...group.querySelectorAll("[data-price-id]")].map((row) => ({
            row,
            text: normalize([category, title, row.querySelector('th[scope="row"]').textContent].join(" ")),
          })),
        };
      }),
    };
  });

  function selectCategory() {
    return choices.find((link) => link.hash === location.hash)?.hash || "#price-sofas";
  }

  function renderPrices() {
    const query = normalize(search.value);
    const words = query ? query.split(" ") : [];
    const category = words.length ? "#price-all" : selectCategory();
    let matches = 0;
    for (const { panel, groups } of index) {
      let visible = false;
      for (const { group, rows } of groups) {
        for (const { row, text } of rows) {
          row.hidden = !words.every((word) => text.includes(word));
        }
        group.hidden = rows.every(({ row }) => row.hidden);
        visible ||= !group.hidden;
      }
      panel.hidden = !visible || (category !== "#price-all" && category !== "#" + panel.id);
      if (!panel.hidden) {
        matches += groups.reduce((count, { rows }) => count + rows.filter(({ row }) => !row.hidden).length, 0);
      }
    }

    const active = choices.find((link) => link.hash === category);
    for (const link of choices) {
      if (link === active) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
    const rail = navigation.getBoundingClientRect();
    const selected = active.getBoundingClientRect();
    navigation.scrollLeft += Math.min(0, selected.left - rail.left) || Math.max(0, selected.right - rail.right);

    status.hidden = !words.length;
    status.textContent = matches ? `Найдено позиций: ${matches}` : "По этому запросу ничего не найдено. Попробуйте другое название.";
    sheets.hidden = !matches;
  }

  priceCatalog.addEventListener("click", (event) => {
    const link = event.target.closest(".service-price-nav a, [data-price-category]");
    if (!link || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    search.value = "";
    history.replaceState(history.state, "", link.hash);
    renderPrices();
    if (link.hasAttribute("data-price-category")) {
      choices.find((choice) => choice.hash === link.hash).focus({ preventScroll: true });
    }
  });

  search.closest("label").hidden = false;
  search.addEventListener("input", renderPrices);
  window.addEventListener("hashchange", () => {
    if (choices.some((link) => link.hash === location.hash)) {
      search.value = "";
      renderPrices();
    }
  });
  renderPrices();
}
