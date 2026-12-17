"""Publish the service price catalog: python scripts/render_service_prices.py."""

import json
import re
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads(Path(__file__).with_name("service_prices.json").read_text(encoding="utf-8"))
START = "<!-- service-prices:start -->"
END = "<!-- service-prices:end -->"


def rate(item_id, city):
    item = CATALOG["items"][item_id]
    amount = item.get("city_amounts", {}).get(city, item["amount"])
    return "По расчёту" if amount is None else f"от {amount:,}".replace(",", " ") + " ₽"


def featured_price(city):
    value = rate(CATALOG["pages"]["corner"]["featured_item"], city)
    return value, "" if value == "По расчёту" else " за работу"


def price_rows(item_ids, city):
    rows = []
    for item_id in item_ids:
        item = CATALOG["items"][item_id]
        title = escape(item["title"])
        value = rate(item_id, city)
        description = item.get("description")
        note = f'<dd class="sofa-price-detail">{escape(description)}</dd>' if description else ""
        rows.append(
            f'<div id="{escape(item_id)}" data-price-id="{escape(item_id)}"><dt>{title}</dt>'
            f'<dd class="sofa-price-value">{value}</dd>{note}</div>'
        )
    return "<dl>\n" + "\n".join(rows) + "\n</dl>"


def detail_prices(page, city):
    panels = [
        f'<section class="sofa-price-panel"><h3>{escape(group["title"])}</h3>\n'
        f'{price_rows(group["items"], city)}\n</section>'
        for group in CATALOG["pages"][page]["sections"]
    ]
    return '<div class="sofa-price-grid">\n' + "\n".join(panels) + "\n</div>"


def overview_table(group, city, *, show_item_links):
    rows = []
    for item_id in group["items"]:
        item = CATALOG["items"][item_id]
        title = escape(item["title"])
        if show_item_links and "href" in item:
            title = f'<a class="underlined" href="{escape(item["href"])}">{title}</a>'
        unit = item.get("unit")
        unit_markup = f'<small>{escape(unit)}</small>' if unit else ""
        rows.append(
            f'<tr data-price-id="{escape(item_id)}"><th scope="row">{title}</th>'
            f'<td><span class="service-price-amount">{rate(item_id, city)}</span>{unit_markup}</td></tr>'
        )
    heading = f'<tr class="service-price-subgroup"><th colspan="2" scope="rowgroup">{escape(group["title"])}</th></tr>\n' if "title" in group else ""
    return "<tbody>\n" + heading + "\n".join(rows) + "\n</tbody>"


def overview_prices(city, directory):
    choices, panels = ['<a href="#price-all">Весь прайс</a>'], []
    for category in CATALOG["pages"]["overview"]["categories"]:
        category_id = f'price-{category["id"]}'
        title = escape(category["title"])
        nav_title = escape(category.get("nav_title", category["title"]))
        choices.append(f'<a href="#{category_id}" aria-controls="{category_id}">{nav_title}</a>')
        content = "\n".join(
            overview_table(group, city, show_item_links=category["id"] == "sofas")
            for group in category["sections"]
        )
        href = category["href"]
        service_link = (
            f'<a class="underlined" href="{escape(href)}" aria-labelledby="{category_id}-link {category_id}-title" '
            f'id="{category_id}-link">Об услуге</a>' if (directory / href).is_file() else ""
        )
        if category["id"] == "sofas":
            service_link = (
                f'<div class="service-price-links">{service_link}'
                '<a class="underlined" href="#price-repair" data-price-category>Цены на ремонт</a></div>'
            )
        panels.append(
            f'<section class="service-price-sheet" id="{category_id}" aria-labelledby="{category_id}-title">\n'
            f'<header><h3 id="{category_id}-title">{title}</h3>{service_link}</header>\n'
            f'<table aria-labelledby="{category_id}-title">\n'
            '<thead><tr><th scope="col">Работа</th><th scope="col">Цена за работу</th></tr></thead>\n'
            + content + "\n</table>\n</section>"
        )
    return (
        '<div class="service-price-catalog" data-price-catalog>\n'
        '<label class="service-price-search" hidden><span>Поиск по прайсу</span>'
        '<svg class="icon" aria-hidden="true"><use href="#gd-icon-search"></use></svg>'
        '<input type="search" placeholder="Например, изголовье или поролон" autocomplete="off"></label>\n'
        '<nav class="service-price-nav" aria-label="Категории прайса">\n'
        + "\n".join(choices)
        + '\n</nav>\n<p class="service-price-status" role="status" hidden></p>\n'
        '<div class="service-price-sheets" id="price-all">\n'
        + "\n".join(panels) + "\n</div>\n"
        '<footer class="service-price-action"><button class="button button-gold" data-lead="estimate" '
        'type="button">Рассчитать стоимость</button></footer>\n</div>'
    )


def managed(markup, start, end, rendered):
    if START in markup:
        start, end = markup.index(START), markup.index(END) + len(END)
    return markup[:start] + f"{START}\n{rendered}\n{END}" + markup[end:]


def write_page(path, markup):
    original = path.read_bytes()
    if b"\r\n" in original:
        markup = markup.replace("\n", "\r\n")
    updated = markup.encode("utf-8")
    if updated != original:
        path.write_bytes(updated)


def publish():
    from render_corner_sofa import PARENT_PAGE, SERVICE_PAGE

    for directory in [ROOT / "service", *sorted(ROOT.glob("cities/*/service"))]:
        for filename, page in (("index.html", "overview"), (PARENT_PAGE, "sofas"), (SERVICE_PAGE, "corner")):
            path = directory / filename
            markup = path.read_text(encoding="utf-8")
            city = re.search(r'data-region="([^"]+)"', markup)[1]
            if START in markup:
                start = end = 0
            elif page == "overview":
                start = markup.index('<div class="service-price-groups">')
                end = markup.index('\n  </div>\n</section>', start)
            else:
                start = markup.index('<div class="sofa-price-grid">')
                footer = "sofa-price-footer" if page == "sofas" else "reupholstery-estimate"
                end = markup.index(f'<div class="{footer}">', start)
                end = markup.rfind("\n", start, end)

            if page == "overview":
                markup = managed(markup, start, end, overview_prices(city, directory))
                css = re.search(r'<link href="([^"]*landing\.css)[^"]*" rel="stylesheet"/>', markup)
                markup = markup.replace(css[0], f'<link href="{css[1]}?v=price-repair-groups" rel="stylesheet"/>')
                if "/price-catalog.js" not in markup and 'src="price-catalog.js' not in markup:
                    script = css[1].removesuffix("landing.css") + "price-catalog.js"
                    markup = markup.replace("</head>", f'<script defer src="{script}?v=repair-groups"></script>\n</head>', 1)
                markup = re.sub(r'(price-catalog\.js\?v=)[^"]+', r'\g<1>repair-groups', markup)
                markup = markup.replace(
                    "В прайсе указана стоимость работы. Ткань, наполнитель и запчасти рассчитываются отдельно.",
                    "Ориентировочная стоимость работы. Ткань, наполнитель и запчасти рассчитываются отдельно.",
                )
            else:
                markup = managed(markup, start, end, detail_prices(page, city))
                if page == "corner":
                    featured, suffix = featured_price(city)
                    markup = re.sub(
                        r'(<p class="corner-starting-price"><strong>)[^<]+</strong>[^<]*',
                        lambda m: f"{m[1]}{featured}</strong>{suffix}",
                        markup,
                        count=1,
                    )
                    markup = re.sub(
                        r'(<meta name="description" content="Перетяжка угловых диванов [^"]*?)'
                        r'(?:от [\d ]+ ₽ за работу|по индивидуальному расчёту)(\.)',
                        lambda m: m[1] + (f"{featured}{suffix}" if suffix else "по индивидуальному расчёту") + m[2],
                        markup,
                        count=1,
                    )
            write_page(path, markup)

    legacy = ROOT.parent / "services/peretyazhka-divanov.html"
    if legacy.is_file():
        markup = legacy.read_text(encoding="utf-8")
        start = markup.index('<div class="sofa-price-grid">')
        end = markup.rfind("\n", start, markup.index('<div class="sofa-price-footer">', start))
        write_page(legacy, managed(markup, start, end, detail_prices("sofas", "moskva")))


if __name__ == "__main__":
    publish()
