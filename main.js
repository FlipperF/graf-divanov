const activeCity = document.documentElement.dataset.region;

if (location.protocol === "file:") {
  document.querySelectorAll("a[href]").forEach((link) => {
    const url = new URL(link.href);
    if (url.protocol === "file:" && url.pathname.endsWith("/")) {
      url.pathname += "index.html";
      link.href = url.href;
    }
  });
}

document.querySelectorAll(".fabric-grid, .blog-grid, .service-grid").forEach((grid) => {
  grid.addEventListener("click", (event) => {
    if (event.target.closest(':is(.fabric-card, .blog-card, .service-card a.button)[href="#"]')) event.preventDefault();
  });
});

const cityDialog = document.querySelector("#city-dialog");
const leadTemplate = document.querySelector("#lead-dialog-template");
const phoneDialog = document.querySelector("#phone-dialog");
const servicesDialog = document.querySelector("#services-dialog");
const messengerDialog = document.querySelector("#messenger-dialog");
const companyPhone = document.documentElement.dataset.companyPhone;

const root = document.documentElement;
document.addEventListener("pointerdown", () => root.removeAttribute("data-keyboard-input"), true);
document.addEventListener("keydown", () => root.setAttribute("data-keyboard-input", ""), true);
document.addEventListener("click", (event) => {
  if (event.detail === 0) root.setAttribute("data-keyboard-input", "");
}, true);

const messengerContacts = {
  max: { name: "MAX", url: "" },
  telegram: { name: "Telegram", url: "" },
  whatsapp: { name: "WhatsApp", url: "" }
};
const { leadTopic, leadWork } = document.body.dataset;
const leadWorkForms = {
  upholstery: { cost: "перетяжки", consult: "перетяжке", discussion: "перетяжку" },
  repair: { cost: "ремонта", consult: "ремонту", discussion: "ремонт" },
  restoration: { cost: "реставрации", consult: "реставрации", discussion: "реставрацию" }
};
const work = leadWorkForms[leadWork || "upholstery"];
const estimateTitle = leadTopic && `Расчёт стоимости ${work.cost} ${leadTopic}`;
const consultTitle = leadTopic && `Консультация по ${work.consult} ${leadTopic}`;
const designerDescription = leadTopic
  ? `Обсудим ${work.discussion} ${leadTopic} и договоримся о выезде.`
  : leadTemplate.dataset.designerDescription;

if (leadTopic) {
  document.querySelector(".contact-content > .section-subtitle").textContent =
    `На выезде оценим объём работ и рассчитаем стоимость ${work.cost} ${leadTopic}.`;
}

const leadCopy = {
  estimate: {
    title: estimateTitle || "Расчёт стоимости перетяжки мебели",
    label: "Рассчитать стоимость",
    description: "Свяжемся с вами в течение двух минут"
  },
  consult: {
    title: consultTitle,
    label: "Получить консультацию",
    description: leadTopic
      ? "Перезвоним, ответим на вопросы и обсудим объём работ."
      : "Перезвоним и ответим на вопросы о перетяжке мебели."
  },
  "specialist-consult": {
    title: consultTitle,
    label: "Получить консультацию специалиста",
    description: "Подскажем, какие детали можно обновить и что стоит проверить при осмотре.",
    kind: "consult"
  },
  designer: {
    label: "Вызвать дизайнера",
    description: designerDescription
  },
  "designer-consult": {
    title: consultTitle,
    label: "Получить консультацию дизайнера",
    description: "Поможем подобрать обивку и объясним, что входит в цену.",
    kind: "consult"
  },
  "designer-samples": {
    label: "Вызвать дизайнера с образцами",
    description: leadTopic ? `Привезём образцы обивки для ${leadTopic} и поможем выбрать материал.` : designerDescription,
    kind: "designer"
  },
  offer: {
    label: "Оставить заявку",
    description: "Перезвоним и обсудим условия акции."
  },
  review: {
    title: "Оставить отзыв",
    label: "Отправить отзыв",
    description: "Расскажите о своём заказе и работе с фабрикой.",
    messageField: true
  }
};

const leadDialogs = new Map(Object.entries(leadCopy).map(([action, copy]) => {
  const dialog = leadTemplate.content.querySelector("dialog").cloneNode(true);
  dialog.id = `lead-${action}-dialog`;
  const title = dialog.querySelector("h2");
  title.id = `lead-${action}-title`;
  const description = dialog.querySelector(".lead-description");
  description.id = `lead-${action}-description`;
  dialog.setAttribute("aria-labelledby", title.id);
  dialog.setAttribute("aria-describedby", description.id);
  const form = dialog.querySelector("form");
  if (!copy.messageField) form.elements.message.closest("label").remove();
  form.dataset.kind = copy.kind || action;
  form.querySelector('button[type="submit"]').textContent = copy.label;
  dialog.addEventListener("click", (event) => {
    if (event.target.closest('a[href="#"]')) event.preventDefault();
  });
  leadTemplate.before(dialog);
  return [action, { dialog, title, description, form }];
}));

const citySearch = cityDialog.querySelector('input[type="search"]');
const cityLinks = Array.from(cityDialog.querySelectorAll(".city-options a"), (link) => ({
  link,
  name: searchable(link.textContent)
}));
const citySearchStatus = cityDialog.querySelector(".city-search-status");

function filterCities() {
  const query = searchable(citySearch.value).replace(/\s+/g, " ");
  cityLinks.forEach(({ link, name }) => {
    link.hidden = !name.includes(query);
  });
  citySearchStatus.textContent = cityLinks.every(({ link }) => link.hidden)
    ? "Город не найден. Попробуйте другое название."
    : "";
}

citySearch.addEventListener("input", filterCities);
document.querySelectorAll("[data-open-city]").forEach((button) => {
  button.addEventListener("click", () => {
    citySearch.value = "";
    filterCities();
    cityDialog.showModal();
  });
});
document.querySelectorAll("[data-open-phone]").forEach((button) => {
  if (companyPhone && button.querySelector("[data-phone-label]")) {
    button.querySelector("[data-phone-label]").textContent = companyPhone;
  }
  button.addEventListener("click", () => {
    if (companyPhone) {
      window.location.href = "tel:" + companyPhone.replace(/[^+\d]/g, "");
    } else {
      phoneDialog.showModal();
    }
  });
});
document.querySelectorAll("[data-messenger]").forEach((button) => {
  const contact = messengerContacts[button.dataset.messenger];
  if (!contact.url) button.setAttribute("aria-haspopup", "dialog");
  button.addEventListener("click", () => {
    if (contact.url) {
      window.location.href = contact.url;
    } else {
      messengerDialog.querySelector("h2").textContent = "Написать в " + contact.name;
      messengerDialog.showModal();
    }
  });
});
function openLead(action, service = "", details = "") {
  const copy = leadCopy[action];
  const { dialog, title, description, form } = leadDialogs.get(action);
  title.textContent = action === "offer" && service ? service : (copy.title || copy.label);
  description.textContent = details || copy.description;
  form.elements.service.value = service;
  form.querySelector(".form-status").textContent = "";
  dialog.showModal();
}

document.querySelectorAll("[data-offer-cards]").forEach((container) => {
  const template = document.getElementById("catalog-offer-template");
  container.dataset.offerCards.split(/\s+/).forEach((id) => {
    const source = (document.getElementById(id) || template.content.getElementById(id))?.closest(".offer-card");
    if (!source) return;
    const card = source.cloneNode(true);
    card.querySelectorAll("[id]").forEach((element) => {
      element.id = `${container.id}-${element.id}`;
    });
    const action = card.querySelector("[data-lead]");
    const title = card.querySelector("h3");
    action.setAttribute("aria-labelledby", `${action.id} ${title.id}`);
    container.append(card);
  });
});

document.querySelectorAll("[data-lead]").forEach((button) => {
  button.setAttribute("aria-haspopup", "dialog");
  button.setAttribute("aria-controls", leadDialogs.get(button.dataset.lead).dialog.id);
  button.addEventListener("click", () => openLead(button.dataset.lead, button.dataset.service, button.dataset.offerDetails));
  button.closest(".offer-card")?.addEventListener("click", (event) => {
    if (!button.contains(event.target)) button.click();
  });
});

const search = servicesDialog.querySelector('input[type="search"]');
const serviceList = servicesDialog.querySelector(".services-list");
serviceList.addEventListener("click", (event) => {
  if (event.target.closest('a[data-catalog-item][href="#"]')) event.preventDefault();
});
const catalog = [...servicesDialog.querySelectorAll("[data-category]")].map((button) => {
  const section = document.getElementById(button.dataset.category);
  const list = section.querySelector("ul");
  list.id = `${section.id}-items`;
  button.setAttribute("aria-controls", list.id);
  const title = document.createElement("span");
  title.textContent = button.textContent.trim();
  button.title = title.textContent;
  button.replaceChildren(title);
  const thumbnail = section.querySelector(".services-category-thumbnail");
  if (thumbnail) button.prepend(thumbnail);
  return { button, section, items: [...list.children] };
});
let catalogScrollTarget = null;

function selectCategory(selected) {
  catalog.forEach(({ button }) => {
    button.setAttribute("aria-pressed", String(button === selected));
  });
}

function scrollCatalog(top) {
  serviceList.scrollTop = top;
  catalogScrollTarget = serviceList.scrollTop;
}

catalog.forEach(({ button, section }) => {
  button.addEventListener("click", () => {
    selectCategory(button);
    scrollCatalog(section.offsetTop);
  });
});

serviceList.addEventListener("scroll", () => {
  const top = serviceList.scrollTop;
  if (top === catalogScrollTarget) return;
  const visible = catalog.filter(({ section }) => !section.hidden);
  if (!visible.length) return;
  const atEnd = top > 0 && top + serviceList.clientHeight >= serviceList.scrollHeight - 2;
  const current = atEnd
    ? visible.at(-1)
    : visible.findLast(({ section }) => section.offsetTop <= top + 24) || visible[0];
  selectCategory(current.button);
}, { passive: true });

function searchable(text) {
  return text.toLowerCase().replaceAll("ё", "е").trim();
}

search.addEventListener("input", () => {
  const words = searchable(search.value).split(/\s+/).filter(Boolean);
  catalog.forEach(({ button, section, items }) => {
    items.forEach((item) => {
      const aliases = item.querySelector("[data-catalog-item]").dataset.search || "";
      const description = searchable([button.textContent, item.textContent, aliases].join(" "));
      item.hidden = !words.every((word) => description.includes(word));
    });
    section.hidden = button.hidden = items.every((item) => item.hidden);
  });
  const firstResult = catalog.find(({ section }) => !section.hidden);
  servicesDialog.querySelector(".services-empty").hidden = Boolean(firstResult);
  selectCategory(firstResult?.button);
  scrollCatalog(0);
});

document.querySelectorAll("[data-open-services]").forEach((button) => {
  button.setAttribute("aria-controls", servicesDialog.id);
  button.addEventListener("click", () => {
    search.value = "";
    search.dispatchEvent(new Event("input"));
    servicesDialog.showModal();
    scrollCatalog(0);
  });
});

document.querySelectorAll("dialog").forEach((dialog) => {
  dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    const isBackdrop = event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom;
    if (isBackdrop) dialog.close();
  });
});

initDemoForms(activeCity);

const menu = document.querySelector(".menu-button");
const nav = document.querySelector("#primary-nav");
const desktopHeader = window.matchMedia("(width > 960px)");
menu?.addEventListener("click", () => {
  nav.showModal();
  menu.setAttribute("aria-expanded", "true");
});
nav?.addEventListener("close", () => menu.setAttribute("aria-expanded", "false"));
desktopHeader.addEventListener("change", ({ matches }) => {
  if (matches && nav?.open) nav.close();
});
nav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => nav.close());
});

document.querySelectorAll(".comparison").forEach((comparison) => {
  const slider = comparison.querySelector('input[type="range"]');
  const before = comparison.querySelector(".comparison-before");
  const divider = comparison.querySelector(".comparison-divider");
  const updateSplit = () => {
    before.style.clipPath = `inset(0 ${100 - slider.value}% 0 0)`;
    divider.style.transform = `translateX(${slider.value}%)`;
  };
  slider.addEventListener("input", updateSplit);
  updateSplit();
});

