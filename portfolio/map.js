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


function productionFeatures(section, points) {
  const projects = JSON.parse(section.querySelector("[data-work-map-projects]").textContent);
  return points.flatMap((point, index) => {
    if (!point || !Object.hasOwn(projects, point.caseId) || !validCoordinates(point.coordinates)) return [];
    return [{
      type: "Feature",
      id: String(index),
      geometry: { type: "Point", coordinates: point.coordinates },
      properties: {
        ...projects[point.caseId],
        address: typeof point.address === "string" ? point.address.trim() : "",
      },
    }];
  });
}

function validCoordinates(point) {
  return Array.isArray(point) && point.length === 2 &&
    point.every(Number.isFinite) && Math.abs(point[0]) <= 90 && Math.abs(point[1]) <= 180;
}

function isBrowserKey(value) {
  return typeof value === "string" && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(value);
}

function loadYandexMaps(key) {
  return new Promise((resolve, reject) => {
    const api = new URL("https://api-maps.yandex.ru/2.0/");
    api.search = new URLSearchParams({ apikey: key, load: "package.full", lang: "ru-RU" });
    const script = document.createElement("script");
    script.src = api.href;

    const timer = setTimeout(() => {
      script.remove();
      reject(new Error("Map API did not respond"));
    }, 12000);

    const fail = () => {
      clearTimeout(timer);
      script.remove();
      reject(new Error("Map API unavailable"));
    };
    script.onerror = fail;
    script.onload = () => {
      const maps = window.ymaps;
      if (!maps) {
        fail();
        return;
      }
      maps.ready(() => {
        clearTimeout(timer);
        resolve(maps);
      }, fail);
    };
    document.head.append(script);
  });
}

function pointContent(feature) {
  const { address, workType, title, url } = feature.properties;
  const content = document.createDocumentFragment();
  const details = document.createElement("dl");
  details.className = "work-map-point-details";
  for (const [label, value] of [["Адрес", address || "Не указан"], ["Тип работ", workType]]) {
    const group = document.createElement("div");
    const term = document.createElement("dt");
    const description = document.createElement("dd");
    term.textContent = label;
    description.textContent = value;
    group.append(term, description);
    details.append(group);
  }
  content.append(details);
  if (url) {
    const link = document.createElement("a");
    link.href = url;
    link.textContent = title;
    content.append(link);
  }
  const balloon = document.createElement("div");
  balloon.className = "demo-cluster-popup";
  balloon.append(content);
  return balloon.outerHTML;
}

async function startYandexMap(section, controls, apiKey, features, isDemo) {
  const maps = await loadYandexMaps(apiKey);
  const city = controls.selected();
  const container = section.querySelector(".work-map-interactive");
  container.hidden = false;
  let map;
  try {
    const overview = isDemo && city.dataset.city === "moskva";
    map = new maps.Map(container, {
      center: overview ? [56.04, 37.82] : coordinates(city),
      zoom: overview ? 9 : Number(city.dataset.zoom),
      type: "yandex#map",
    }, { balloonAutoPan: false });
    map.controls.add("zoomControl", { top: 10, right: 10 });
    map.behaviors.disable("scrollZoom");

    function iconLayout(markup, radius) {
      return maps.templateLayoutFactory.createClass(markup, {
        getShape() {
          const bounds = [[-radius, -radius], [radius, radius]];
          return new maps.shape.Rectangle(new maps.geometry.pixel.Rectangle(bounds));
        },
      });
    }

    const pointIcon = iconLayout('<span class="demo-map-point"></span>', 8);
    const clusterIcon = iconLayout('<span class="demo-map-cluster">$[properties.geoObjects.length]</span>', 21);
    const markers = features.map((feature) => {
      const caption = document.createElement("span");
      caption.textContent = feature.properties.address || feature.properties.title;
      const position = feature.geometry.coordinates;
      const balloonContent = pointContent(feature);
      const marker = new maps.Placemark(position, {
        hintContent: caption.innerHTML,
        clusterCaption: caption.innerHTML,
        balloonContentBody: balloonContent,
      }, {
        iconLayout: pointIcon,
        hasBalloon: false,
      });
      marker.events.add("click", () => {
        map.balloon.open(position, { contentBody: balloonContent }, { autoPan: false });
      });
      return marker;
    });
    const clusterer = new maps.Clusterer({
      gridSize: 64,
      clusterIconLayout: clusterIcon,
      clusterDisableClickZoom: false,
      clusterHideIconOnBalloonOpen: false,
      balloonAutoPan: false,
      clusterBalloonAutoPan: false,
    });
    clusterer.add(markers);
    map.geoObjects.add(clusterer);

    controls.useMap((nextCity) => {
      map.balloon.close();
      map.setCenter(coordinates(nextCity), Number(nextCity.dataset.zoom), { duration: 200 });
    });
  } catch (error) {
    map?.destroy();
    container.hidden = true;
    throw error;
  }
}

async function initPortfolioMap(section) {
  const controls = bindCityControls(section);
  const response = await fetch(section.dataset.source);
  const { apiKey, points = [], cityTotals } = response.ok ? await response.json() : {};
  const isLocal = ["127.0.0.1", "localhost", "[::1]"].includes(location.hostname);
  const hasPublicKey = isBrowserKey(apiKey);
  const isDemo = isLocal && (!hasPublicKey || new URLSearchParams(location.search).get("map-demo") === "1");
  if (!isDemo) {
    if (cityTotals) controls.showCounts(cityTotals);
    if (hasPublicKey) await startYandexMap(section, controls, apiKey, productionFeatures(section, points), false);
    return;
  }

  const notice = section.querySelector(".work-map-demo-notice");
  notice.hidden = false;
  notice.textContent = "Загружаем Яндекс Карты";
  const localKey = await fetch(new URL("map-local.json", response.url), { cache: "no-store" })
    .then(async (config) => config.ok ? (await config.json()).apiKey : undefined)
    .catch(() => undefined);
  const demoKey = isBrowserKey(localKey) ? localKey : apiKey;
  if (!isBrowserKey(demoKey)) {
    notice.textContent = "Тестовые точки недоступны. Открыта обзорная карта.";
    return;
  }
  try {
    const { createDemoPoints } = await import("./map-demo.js?v=5");
    const { features, totals } = createDemoPoints(section);
    await startYandexMap(section, controls, demoKey, features, true);
    controls.showCounts(totals);
    notice.textContent = "Тестовая карта · условные точки";
  } catch {
    notice.textContent = "Тестовые точки не загрузились. Открыта обзорная карта.";
  }
}

if (workMap) {
  initPortfolioMap(workMap).catch(() => {
    // The Yandex overview widget remains available without the project layer.
  });
}
