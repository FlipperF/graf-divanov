"""Render the corner-sofa service with the existing regional service shell."""

import re
from html import escape
from pathlib import Path
from string import Template


ROOT = Path(__file__).resolve().parents[1]
PARENT_PAGE = "peretyazhka-divanov.html"
SERVICE_PAGE = "peretyazhka-uglovyh-divanov.html"
CASE = "../portfolio/divany/uglovoy-divan-v-dvuh-ottenkah/"
PRICE_IDS = (
    "sofa-corner", "sofa-modular", "sofa-arms", "sofa-filling",
    "sofa-springs", "sofa-frame", "sofa-mechanism",
)
GALLERY = (
    ("petrol", "Бирюзовый диван с широким углом", 960),
    ("cream", "Светлый диван с оттоманкой", 960),
    ("modular", "П-образный модульный", 960),
    ("quilted", "Ромбовидная простёжка", 721),
    ("rounded", "Скруглённая оттоманка", 960),
    ("cocoa", "Две оттоманки", 960),
    ("blue", "Округлые подлокотники", 960),
    ("sand", "Низкая спинка", 960),
)


def extract(markup, start, end):
    start_index = markup.index(start)
    return markup[start_index:markup.index(end, start_index) + len(end)]


def gallery_buttons(assets):
    buttons = []
    for slug, caption, height in GALLERY:
        caption = escape(caption)
        buttons.append(
            '<button class="project-thumbnail" type="button" aria-controls="project-lightbox"'
            f' aria-haspopup="dialog" aria-label="Открыть фото. {caption}" data-project-image="{caption}">\n'
            f'          <img src="{assets}corner-gallery-{slug}.webp" width="1280" height="{height}"'
            ' alt="" loading="lazy" decoding="async">\n'
            f'          <span class="corner-gallery-caption" aria-hidden="true">{caption}</span>\n'
            '        </button>'
        )
    return "\n        ".join(buttons)


def render(service_dir, template):
    source = (service_dir / PARENT_PAGE).read_text(encoding="utf-8")
    head, rest = source.split('<main class="service-landing" id="main">', 1)
    parent_main, footer = rest.split("</main>", 1)
    city = re.search(r'<span class="hero-title-city">([^<]+)</span>', parent_main)[1]
    assets = re.search(r'href="([^"]+assets/)favicon\.png', head)[1]
    benefits = extract(parent_main, '<ul aria-label="Условия работы"', "</ul>")
    fabric_cards = extract(parent_main, '<ul class="fabric-grid"', "</ul>")
    portfolio = extract(parent_main, '<section aria-labelledby="portfolio-title"', "</section>")
    portfolio = re.sub(r'<div aria-label="Примеры работ".*?(?=<div class="project-gallery">)', "", portfolio, flags=re.S)
    portfolio = (
        portfolio.replace("Работы по перетяжке диванов", "Угловой диван до и после перетяжки")
        .replace("Посмотрите, как изменился угловой диван после перетяжки.", "Сравните общий вид и откройте крупные планы, чтобы рассмотреть стык секций и швы.")
        .replace('class="button button-outline portfolio-all" href="#"', 'class="button button-outline portfolio-all" href="../portfolio/divany/"')
        .replace("Посмотреть все работы", "Все работы с диванами")
        .replace('class="button button-gold" href="#">Читать подробнее', f'class="button button-gold" href="{CASE}">Смотреть работу')
        .replace('<span>Велюр двух оттенков</span>', '<a class="underlined" href="../materials/velour/">Велюр двух оттенков</a>')
        .replace('фото фабрики с Авито', 'общий вид')
    )
    prices = {}
    for row_id in PRICE_IDS:
        row = extract(parent_main, f'<div id="{row_id}">', "</div>")
        prices[row_id.replace("-", "_")] = re.search(r'<dd class="sofa-price-value">([^<]+)</dd>', row)[1]

    head = re.sub(r"<title>.*?</title>", f"<title>Перетяжка угловых диванов {city} — цены и ремонт | Граф Диванов</title>", head)
    head = re.sub(
        r'<meta name="description" content="[^"]+">',
        f'<meta name="description" content="Перетяжка угловых диванов {city} от {prices["sofa_corner"].removeprefix("от ")} за работу. Обновляем обивку по секциям, ремонтируем сиденья, каркас и механизмы. Выезд с образцами бесплатный.">',
        head,
    )
    head = re.sub(r'<meta name="keywords"[^>]+>\n', "", head)
    head = re.sub(r'<script defer="" src="[^"]+process\.js[^"]+"></script>\n', "", head)
    site_root = assets[:-len("assets/")]
    landing_link = re.search(r'<link href="[^"]*landing\.css[^"]+" rel="stylesheet"/>', head)[0]
    head = head.replace(landing_link, f'<link href="{site_root}overview.css" rel="stylesheet">\n{landing_link}')
    head = head.replace("landing.css?v=repair-guide-columns", "landing.css?v=corner-sofa-warranty-ring")
    head = head.replace("</head>", f'<script defer src="{site_root}service/corner-repairs.js?v=seal"></script>\n</head>')
    head = head.replace('data-lead-topic="диванов"', 'data-lead-topic="углового дивана"')

    city_options = extract(footer, '<div class="city-options"', "</div>")
    footer = footer.replace(city_options, city_options.replace(PARENT_PAGE, SERVICE_PAGE))
    footer = footer.replace(
        'data-search="угловой диван" href="#"',
        f'data-search="угловой диван" href="{SERVICE_PAGE}" aria-current="page"',
    )
    footer = footer.replace(
        "Дизайнер приедет с\u00a0образцами тканей и\u00a0кожи, осмотрит мебель и\u00a0рассчитает стоимость перетяжки.",
        "Дизайнер привезёт образцы, осмотрит секции углового дивана и рассчитает стоимость перетяжки.",
    )
    main = template.substitute(
        assets=assets, benefits=benefits, city=city, city_sentence="В" + city[1:],
        portfolio=portfolio, gallery=gallery_buttons(assets), fabric_cards=fabric_cards, **prices,
    )
    (service_dir / SERVICE_PAGE).write_text(head + main.rstrip() + footer, encoding="utf-8")


if __name__ == "__main__":
    template = Template(Path(__file__).with_name("corner_sofa.html").read_text(encoding="utf-8"))
    for service_dir in [ROOT / "service", *sorted(ROOT.glob("cities/*/service"))]:
        render(service_dir, template)
