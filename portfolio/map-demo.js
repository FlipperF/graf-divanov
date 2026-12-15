const LEAFLET = "https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/";
const CLUSTERS = "https://cdn.jsdelivr.net/npm/leaflet.markercluster@1.5.3/dist/";

const CITY_SAMPLE_SIZES = {
  moskva: 126,
  shelkovo: 64,
  pushkino: 58,
  mytishchi: 72,
  "sergiev-posad": 52,
};

function loadAsset(tag, url) {
  return new Promise((resolve, reject) => {
    const element = document.createElement(tag);
    if (tag === "link") {
      element.rel = "stylesheet";
      element.href = url;
    } else {
      element.src = url;
    }
    element.addEventListener("load", resolve, { once: true });
    element.addEventListener("error", reject, { once: true });
    document.head.append(element);
  });
}

function generatePoints(city, count) {
  const [lat, lng] = city.dataset.center.split(",").map(Number);
  const cityScale = city.dataset.city === "moskva" ? 2 : 1;
  const name = city.querySelector(".work-map-city-name").textContent;
  const groups = [[0, 0], [.019, .025], [-.017, .016], [.008, -.041], [-.009, -.026]];

  return Array.from({ length: count }, (_, index) => {
    const [latOffset, lngOffset] = groups[index % groups.length];
    const angle = index * 2.399963;
    const spread = .002 + ((index * 37) % 29) * .00029;
    return {
      position: [
        lat + cityScale * (latOffset + Math.sin(angle) * spread),
        lng + cityScale * (lngOffset + Math.cos(angle) * spread * 1.65),
      ],
      label: `${name} · тестовая точка ${index + 1}`,
    };
  });
}

function clusterPopup(group, map) {
  const content = document.createElement("div");
  content.className = "demo-cluster-popup";
  const title = document.createElement("strong");
  title.textContent = `Точек в группе: ${group.getChildCount()}`;
  content.append(title);

  const list = document.createElement("ul");
  for (const marker of group.getAllChildMarkers()) {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = marker.options.title;
    button.addEventListener("click", () => {
      map.closePopup();
      map.setView(marker.getLatLng(), 17, { animate: false });
      marker.openPopup();
    });
    item.append(button);
    list.append(item);
  }
  const zoom = document.createElement("button");
  zoom.type = "button";
  zoom.className = "demo-cluster-zoom";
  zoom.textContent = "Приблизить группу";
  zoom.addEventListener("click", () => {
    map.closePopup();
    group.zoomToBounds({ padding: [24, 24] });
  });
  content.append(zoom, list);
  return content;
}

export async function createDemoMap(section, controls) {
  await Promise.all([
    loadAsset("link", LEAFLET + "leaflet.css"),
    loadAsset("link", CLUSTERS + "MarkerCluster.css"),
    loadAsset("script", LEAFLET + "leaflet.js"),
  ]);
  await loadAsset("script", CLUSTERS + "leaflet.markercluster.js");

  const L = window.L;
  const container = section.querySelector(".work-map-interactive");
  const cities = Array.from(section.querySelectorAll(".work-map-cities button"));
  const countByCity = {};
  const frame = section.querySelector(".work-map-frame");
  const notice = section.querySelector(".work-map-demo-notice");
  container.hidden = false;
  let map;
  try {
    map = L.map(container, {
      minZoom: 8,
      maxZoom: 18,
      scrollWheelZoom: false,
      worldCopyJump: true,
    });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    const markers = L.markerClusterGroup({
      maxClusterRadius: 60,
      zoomToBoundsOnClick: false,
      spiderfyOnMaxZoom: false,
      showCoverageOnHover: false,
      disableClusteringAtZoom: 17,
      iconCreateFunction: (group) => L.divIcon({
        className: "demo-map-cluster",
        html: String(group.getChildCount()),
        iconSize: [42, 42],
      }),
    });
    const pointIcon = L.divIcon({ className: "demo-map-point", iconSize: [16, 16] });
    for (const city of cities) {
      const id = city.dataset.city;
      const count = CITY_SAMPLE_SIZES[id] ?? 0;
      countByCity[id] = count;
      for (const point of generatePoints(city, count)) {
        const marker = L.marker(point.position, { icon: pointIcon, title: point.label, alt: point.label });
        const popup = document.createElement("span");
        popup.textContent = point.label;
        markers.addLayer(marker.bindPopup(popup));
      }
    }
    markers.on("clusterclick", ({ layer }) => {
      L.popup({ maxHeight: 240 }).setLatLng(layer.getLatLng()).setContent(clusterPopup(layer, map)).openOn(map);
    });
    markers.addTo(map);
    const selectCity = (city) => {
      map.closePopup();
      map.setView(city.dataset.center.split(",").map(Number), Math.max(12, Number(city.dataset.zoom)), { animate: false });
    };
    const initialCity = controls.selected();
    if (initialCity.dataset.city === "moskva") {
      map.setView([56.04, 37.82], 9);
    } else {
      selectCity(initialCity);
    }

    frame.classList.add("work-map-demo");
    notice.hidden = false;
    controls.showCounts(countByCity);
    controls.useMap(selectCity);
  } catch (error) {
    map?.remove();
    container.hidden = true;
    throw error;
  }
}
