{
  const sections = new Map([
    ["services", {
      title: "Услуги",
      subtitle: "Перетягиваем и ремонтируем диваны, кресла, кровати и стулья."
    }],
    ["fabrics", {
      title: "Ткани для обивки",
      subtitle: "Сравните фактуры тканей и кожи для перетяжки мебели."
    }],
    ["about", {
      title: "О компании",
      subtitle: "Как устроена фабрика «Граф Диванов» и кто работает над вашей мебелью."
    }],
    ["offers", {
      title: "Акции",
      subtitle: "Подарки при заказе перетяжки и условия беспроцентной рассрочки."
    }],
    ["portfolio", {
      title: "Выполненные работы",
      subtitle: "Посмотрите, как выглядят диваны, кресла и кровати до и после перетяжки."
    }]
  ]);
  const sectionId = new URLSearchParams(location.search).get("section");
  const section = sections.get(sectionId);
  const photoId = section ? sectionId : "contacts";
  document.querySelector(".overview-banner").style.setProperty("--overview-photo", `url("${new URL(`../assets/overview-${photoId}.webp?v=2`, document.currentScript.src).href}")`);

  if (section) {
    document.title = `${section.title} — Граф Диванов`;
    document.getElementById("overview-title").textContent = section.title;
    document.querySelector("[data-overview-crumb]").textContent = section.title;
    document.querySelector("[data-overview-subtitle]").textContent = section.subtitle;
  }
}
