const CITY_SAMPLE_SIZES = {
  moskva: 126,
  shelkovo: 64,
  pushkino: 58,
  mytishchi: 72,
  "sergiev-posad": 52,
};
const SAMPLE_STREETS = ["Примерная улица", "Тестовый переулок", "Макетный проезд", "Учебная улица", "Демонстрационная улица"];
const SAMPLE_WORK_TYPES = ["Перетяжка дивана", "Перетяжка кресла", "Перетяжка стула", "Перетяжка изголовья"];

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
      type: "Feature",
      id: `${city.dataset.city}-${index}`,
      geometry: {
        type: "Point",
        coordinates: [
          lat + cityScale * (latOffset + Math.sin(angle) * spread),
          lng + cityScale * (lngOffset + Math.cos(angle) * spread * 1.65),
        ],
      },
      properties: {
        address: `${name}, ${SAMPLE_STREETS[index % SAMPLE_STREETS.length]}, д. ${index + 1}`,
        workType: SAMPLE_WORK_TYPES[index % SAMPLE_WORK_TYPES.length],
      },
    };
  });
}

export function createDemoPoints(section) {
  const totals = {};
  const features = Array.from(section.querySelectorAll(".work-map-cities button")).flatMap((city) => {
    const id = city.dataset.city;
    const count = CITY_SAMPLE_SIZES[id] ?? 0;
    totals[id] = count;
    return generatePoints(city, count);
  });
  return { features, totals };
}
