const workMap = document.querySelector("[data-work-map]");

function coordinates(city) {
  return city.dataset.center.split(",").map(Number);
}

function bindCityControls(section) {
  const cities = Array.from(section.querySelectorAll(".work-map-cities button"));
  const fallback = section.querySelector("iframe");
  const activate = section.querySelector(".work-map-activate");
  const search = section.querySelector(".work-map-search input");
  const results = section.querySelector(".work-map-results");
  const empty = section.querySelector(".work-map-empty");
  let current = cities.find((city) => city.getAttribute("aria-pressed") === "true");
  let moveMap;

  function lockWidget() {
    fallback.classList.add("work-map-preview");
    fallback.tabIndex = -1;
    activate.hidden = false;
  }

  lockWidget();
  activate.addEventListener("click", () => {
    fallback.classList.remove("work-map-preview");
    fallback.removeAttribute("tabindex");
    activate.hidden = true;
    fallback.focus();
  });

  const cityNames = cities.map((city) => normalizeCityName(city.querySelector(".work-map-city-name").textContent));
  search.addEventListener("input", () => {
    const terms = normalizeCityName(search.value).split(" ");
    let visible = 0;
    cities.forEach((city, index) => {
      const match = terms.every((term) => cityNames[index].includes(term));
      city.parentElement.hidden = !match;
      visible += Number(match);
    });
    results.scrollTop = 0;
    empty.textContent = visible ? "" : "Ничего не нашли. Попробуйте другое название.";
  });
  search.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    const match = cities.find((city) => !city.parentElement.hidden);
    if (match) match.click();
  });

  cities.forEach((city) => {
    city.addEventListener("click", () => {
      if (current === city && !moveMap) return;

      current.setAttribute("aria-pressed", "false");
      current = city;
      city.setAttribute("aria-pressed", "true");
      if (moveMap) {
        moveMap(city);
      } else {
        lockWidget();
        fallback.title = `Карта: ${city.querySelector(".work-map-city-name").textContent}`;
        fallback.src = city.dataset.embed;
      }
    });
  });

  return {
    selected: () => current,
    showCounts(totals) {
      const format = new Intl.NumberFormat("ru-RU");
      cities.forEach((city) => {
        if (!Object.hasOwn(totals, city.dataset.city)) return;
        const count = totals[city.dataset.city];
        if (!Number.isSafeInteger(count) || count < 0) return;
        const label = city.querySelector("[data-city-count]");
        label.textContent = format.format(count);
        label.setAttribute("aria-label", `Количество работ: ${label.textContent}`);
      });
    },
    useMap(moveToCity) {
      moveMap = moveToCity;
      fallback.hidden = true;
      activate.hidden = true;
    },
  };
}

function normalizeCityName(value) {
  return value.normalize("NFC").toLocaleLowerCase("ru").replace(/ё/g, "е").replace(/[\s-]+/g, " ").trim();
}

async function createWorkMap(section, controls) {
  const response = await fetch(section.dataset.source);
  if (!response.ok) return;

  const { apiKey, points, cityTotals } = await response.json();
  if (cityTotals) controls.showCounts(cityTotals);
  if (!apiKey || !Array.isArray(points)) return;

  const projects = JSON.parse(section.querySelector("[data-work-map-projects]").textContent);
  const features = points.flatMap((point, index) => {
    if (!point || !Object.hasOwn(projects, point.caseId) || !validCoordinates(point.coordinates)) return [];
    const { caseId, coordinates } = point;

    const { title, url } = projects[caseId];
    const link = document.createElement("a");
    link.href = url;
    link.textContent = title;
    return [{
      type: "Feature",
      id: index,
      geometry: { type: "Point", coordinates },
      properties: { balloonContentBody: link.outerHTML },
    }];
  });

  const ymaps = await loadYandexMaps(apiKey);
  const container = section.querySelector(".work-map-interactive");
  const city = controls.selected();
  container.hidden = false;
  try {
    const map = new ymaps.Map(container, {
      center: coordinates(city),
      zoom: Number(city.dataset.zoom),
      controls: ["zoomControl", "fullscreenControl"],
    });
    map.behaviors.disable("scrollZoom");
    const manager = new ymaps.ObjectManager({ clusterize: true, gridSize: 64 });
    manager.objects.options.set("preset", "islands#darkOrangeDotIcon");
    manager.clusters.options.set("preset", "islands#darkOrangeClusterIcons");
    manager.add({ type: "FeatureCollection", features });
    map.geoObjects.add(manager);
    controls.useMap((nextCity) => {
      map.balloon.close();
      map.setCenter(coordinates(nextCity), Number(nextCity.dataset.zoom));
    });
  } catch (error) {
    container.hidden = true;
    throw error;
  }
}

function validCoordinates(point) {
  return Array.isArray(point) && point.length === 2 &&
    point.every(Number.isFinite) && Math.abs(point[0]) <= 90 && Math.abs(point[1]) <= 180;
}

function loadYandexMaps(key) {
  return new Promise((resolve, reject) => {
    const api = new URL("https://api-maps.yandex.ru/2.1/");
    api.search = new URLSearchParams({ apikey: key, lang: "ru_RU" });
    const script = document.createElement("script");
    script.src = api.href;
    script.onload = () => {
      if (!window.ymaps) {
        reject(new Error("Yandex Maps API is unavailable"));
        return;
      }
      window.ymaps.ready(() => resolve(window.ymaps), reject);
    };
    script.onerror = reject;
    document.head.append(script);
  });
}

if (workMap) {
  const controls = bindCityControls(workMap);
  const isDemo = new URLSearchParams(location.search).get("map-demo") === "1";
  if (isDemo) {
    import("./map-demo.js?v=1").then(({ createDemoMap }) => createDemoMap(workMap, controls)).catch(() => {
      const notice = workMap.querySelector(".work-map-demo-notice");
      notice.textContent = "Тестовые точки не загрузились";
      notice.hidden = false;
    });
  } else {
    createWorkMap(workMap, controls).catch(() => {
      // The embedded area map remains available without the project layer.
    });
  }
}
