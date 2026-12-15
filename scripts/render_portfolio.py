"""Render the static portfolio catalog, category pages and case studies."""

from __future__ import annotations

import json
import posixpath
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


SITE = Path(__file__).resolve().parents[1]
REGIONAL_NAMES = {
    "moskva": ("Москва", "Москве"),
    "shelkovo": ("Щёлково", "Щёлково"),
    "pushkino": ("Пушкино", "Пушкино"),
    "mytishchi": ("Мытищи", "Мытищах"),
    "sergiev-posad": ("Сергиев Посад", "Сергиевом Посаде"),
}
try:
    regions = json.loads((SITE.parent / "regions.json").read_text(encoding="utf-8"))
    REGIONAL_NAMES = {key: (value["name"], value["at"]) for key, value in regions.items()}
except FileNotFoundError:
    pass

MAP_LOCATIONS = {
    "moskva": ("Москва", 55.7558, 37.6176, 9),
    "shelkovo": ("Щёлково", 55.9235, 37.9784, 12),
    "pushkino": ("Пушкино", 56.0110, 37.8472, 12),
    "mytishchi": ("Мытищи", 55.9105, 37.7363, 12),
    "sergiev-posad": ("Сергиев Посад", 56.3154, 38.1359, 12),
}


@dataclass(frozen=True)
class Category:
    name: str
    heading: str
    description: str


@dataclass(frozen=True)
class Work:
    slug: str
    category: str
    title: str
    furniture: str
    fabric: str
    material: str
    swatch: str
    problem: str
    summary: str
    before: str
    result: str
    photos: tuple[tuple[str, str], ...]
    article: tuple[str, str]
    city: str | None = None

    @property
    def path(self) -> str:
        return f"{self.category}/{self.slug}/"


CATEGORIES = {
    "divany": Category(
        "Диваны", "Диваны до и после перетяжки",
        "Прямые диваны и модели с каретной стяжкой. Посмотрите, как меняется обивка и какие детали удаётся сохранить.",
    ),
    "kresla": Category(
        "Кресла", "Кресла до и после перетяжки",
        "Посмотрите на посадку новой ткани, форму подлокотников и швы на готовом кресле.",
    ),
}

CHANGE_COVER = ("kogda-dostatochno-zamenit-obivku-divana", "Когда достаточно заменить обивку дивана")
COST = ("stoimost-peretyazhki-mebeli", "Из чего складывается стоимость перетяжки мебели")
PETS = ("tkan-dlya-mebeli-s-pitomtsami", "Как выбрать ткань, если дома кошка или собака")

WORKS = (
    Work(
        "divan-s-karetnoy-styazhkoy", "divany", "Диван с каретной стяжкой",
        "Прямой диван", "Светло-серый велюр", "velour", "velour-colour-taupe.webp",
        "Нужно было заменить голубую обивку и сохранить стяжку на спинке.",
        "Заменили голубую обивку светло-серой и сохранили глубокую стяжку с пуговицами.",
        "У дивана была ярко-голубая обивка. При её замене важно было сохранить форму подлокотников и рисунок стяжки на спинке.",
        "Перетянули сиденье, основание, спинку и подлокотники светло-серым велюром. Пуговицы обтянули в тон, а на спинке сохранили прежний рисунок складок.",
        (("velour-case-settee-before.webp", "Голубая обивка до перетяжки"),
         ("velour-case-settee-after.webp", "Светло-серый диван после перетяжки"),
         ("velour-case-settee-angle.webp", "Диван после перетяжки сбоку"),
         ("velour-case-settee-detail.webp", "Стяжка и подлокотник крупным планом")),
        CHANGE_COVER,
    ),
    Work(
        "kreslo-s-figurnymi-podlokotnikami", "kresla", "Кресло с фигурными подлокотниками",
        "Кресло", "Пыльно-розовый велюр", "velour", "velour-colour-rose.webp",
        "Сиреневая обивка потёрлась, особенно на подлокотниках.",
        "Заменили потёртый сиреневый велюр пыльно-розовым и повторили форму подлокотников.",
        "На сиреневой обивке были заметны потёртости. По форме кресла особенно выделяются изгибы подлокотников, поэтому при раскрое важно было повторить их контур.",
        "Сшили новую обивку для спинки, подлокотников и съёмной подушки сиденья. На боковом фото видно, как шов проходит по изгибу подлокотника.",
        (("velour-case-chair-before.webp", "Сиреневое кресло до перетяжки"),
         ("velour-case-chair-after.webp", "Пыльно-розовое кресло после перетяжки"),
         ("velour-case-chair-front.webp", "Кресло после перетяжки спереди"),
         ("velour-case-chair-cushion.webp", "Подушка и детали обивки кресла")),
        PETS,
    ),
    Work(
        "pryamoy-divan-v-sero-bezhevom-velyure", "divany", "Прямой диван в серо-бежевом велюре",
        "Прямой диван", "Серо-бежевый велюр", "velour", "velour-colour-taupe.webp",
        "Коричневая ткань потёрлась на подушках и подлокотниках.",
        "Перетянули диван серо-бежевым велюром и сохранили окантовку съёмных подушек.",
        "На диване потёрлась коричневая обивка. Съёмные подушки имели окантовку по краям: её нужно было повторить при перетяжке.",
        "Заменили ткань на подушках, основании и подлокотниках. Для новой обивки выбрали серо-бежевый велюр и сохранили линию канта вокруг подушек.",
        (("company-straight-before.webp", "Диван в потёртой коричневой обивке"),
         ("company-straight-after.webp", "Диван в серо-бежевом велюре"),
         ("company-straight-side.webp", "Диван со стороны подлокотника")),
        COST,
    ),
    Work(
        "chesterfield-v-zelenoy-ekokozhe", "divany", "Диван «Честерфилд» в зелёной экокоже",
        "Диван «Честерфилд»", "Изумрудная экокожа", "eco-leather", "material-eco-leather.webp",
        "Тёмная обивка потрескалась.",
        "Потрескавшуюся обивку заменили зелёной экокожей и сохранили каретную стяжку.",
        "Тёмная обивка потрескалась. При замене нужно было сохранить характерные для «Честерфилда» закруглённые подлокотники и глубокую стяжку.",
        "Перетянули сиденье, спинку и подлокотники изумрудной экокожей. На крупных планах видны складки стяжки и форма подлокотника.",
        (("company-chesterfield-before.webp", "Потрескавшаяся обивка «Честерфилда»"),
         ("company-chesterfield-after.webp", "«Честерфилд» в зелёной экокоже"),
         ("company-chesterfield-detail.webp", "Стяжка и подлокотник «Честерфилда»")),
        CHANGE_COVER,
    ),
)


def region_root(region: str) -> str:
    return "" if region == "moskva" else f"cities/{region}/"


def relative(target: str, origin: str) -> str:
    path = posixpath.relpath(target or ".", origin)
    return path + "/" if not target or target.endswith("/") else path


def asset(name: str, origin: str) -> str:
    return relative(f"assets/{name}", origin)


def portfolio_path(region: str, suffix: str = "") -> str:
    return region_root(region) + "portfolio/" + suffix


def page_url(path: str, region: str, origin: str) -> str:
    return relative(region_root(region) + path, origin)


def lead(service: str, label: str = "Заказать перетяжку") -> str:
    return (
        f'<button class="button button-gold" data-lead="specialist-consult" '
        f'data-service="{escape(service)}" type="button">{label}</button>'
    )


def hero(title: str, intro: str, region: str, origin: str,
         parents: tuple[tuple[str, str], ...] = (), image: str = "overview-portfolio.webp") -> str:
    divider = '<svg aria-hidden="true" class="icon"><use href="#gd-icon-chevron-down"></use></svg>'
    crumbs = [f'<a data-home-link href="{page_url("", region, origin)}">Главная</a>']
    crumbs.extend(f'<a href="{relative(portfolio_path(region, suffix), origin)}">{name}</a>' for name, suffix in parents)
    crumbs.append(f'<span aria-current="page">{escape(title)}</span>')
    return f'''<section class="overview-banner work-banner" aria-labelledby="overview-title">
  <img class="overview-photo" src="{asset(image, origin)}" alt="" fetchpriority="high" decoding="async">
  <div class="shell overview-intro">
    <nav class="overview-breadcrumbs" aria-label="Хлебные крошки">{divider.join(crumbs)}</nav>
    <h1 id="overview-title">{escape(title)}</h1>
    <p>{escape(intro)}</p>
  </div>
</section>'''


def category_links(region: str, origin: str, current: str = "") -> str:
    choices = {"": "Все работы", **{key: category.name for key, category in CATEGORIES.items()}}
    links = []
    for key, label in choices.items():
        url = relative(portfolio_path(region, key + "/" if key else ""), origin)
        active = ' aria-current="page"' if key == current else ""
        links.append(f'<a href="{url}"{active}>{label}</a>')
    return '<nav class="work-categories" aria-label="Категории портфолио">' + "".join(links) + "</nav>"


def card(work: Work, region: str, origin: str, priority: bool = False) -> str:
    url = relative(portfolio_path(region, work.path), origin)
    material = page_url(f"materials/{work.material}/", region, origin)
    image, _ = work.photos[1]
    loading = 'fetchpriority="high"' if priority else 'loading="lazy"'
    city = escape(work.city or "Не указан в архиве")
    return f'''<article class="blog-card work-card">
  <a class="work-card-cover" href="{url}" aria-label="{escape(work.title)}">
    <img src="{asset(image, origin)}" alt="" {loading} decoding="async">
  </a>
  <div class="blog-card-copy">
    <span>{escape(work.furniture)}</span>
    <h3><a href="{url}">{escape(work.title)}</a></h3>
    <p class="blog-card-teaser">{escape(work.summary)}</p>
    <dl class="work-card-facts">
      <div>
        <dt>Обивка</dt>
        <dd><a class="work-card-fabric" href="{material}">
          <img src="{asset(work.swatch, origin)}" alt="" width="34" height="34" loading="lazy" decoding="async">
          <span>{escape(work.fabric)}</span>
        </a></dd>
      </div>
      <div>
        <dt>Город заказа</dt>
        <dd><span class="work-card-city">
          <svg class="icon" aria-hidden="true"><use href="#gd-icon-pin"></use></svg>{city}
        </span></dd>
      </div>
    </dl>
    <a class="underlined" href="{url}">Смотреть работу<svg aria-hidden="true" class="icon blog-card-arrow"><use href="#gd-icon-arrow-right"></use></svg></a>
  </div>
</article>'''


def map_view(region: str) -> tuple[str, str, int]:
    _, latitude, longitude, zoom = MAP_LOCATIONS[region]
    longitude_span = .25 if region == "moskva" else .09
    latitude_span = .10 if region == "moskva" else .038
    bbox = "%2C".join(f"{value:.5f}" for value in (
        longitude - longitude_span, latitude - latitude_span,
        longitude + longitude_span, latitude + latitude_span,
    ))
    widget = f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&amp;layer=mapnik"
    return widget, f"{latitude},{longitude}", zoom


def map_section(region: str, origin: str) -> str:
    name, _ = REGIONAL_NAMES[region]
    widget, _, _ = map_view(region)
    city_buttons = []
    for key, (city, *_) in MAP_LOCATIONS.items():
        embed, center, zoom = map_view(key)
        pressed = "true" if key == region else "false"
        city_buttons.append(
            f'<li><button type="button" aria-pressed="{pressed}" aria-controls="work-map-view" '
            f'data-center="{center}" data-zoom="{zoom}" data-embed="{embed}" '
            f'data-city="{key}">'
            f'<span class="work-map-city-name">{escape(city)}</span>'
            '<span class="work-map-count" data-city-count aria-label="Количество работ неизвестно">—</span>'
            '</button></li>'
        )
    projects = {
        work.path.rstrip("/"): {
            "title": work.title,
            "url": relative(portfolio_path(region, work.path), origin),
        } for work in WORKS
    }
    # Keep case titles and links in the page so new points only need their case ID.
    project_data = json.dumps(projects, ensure_ascii=False).replace("<", "\\u003c")
    return f'''<section class="section work-map" data-section-tone="surface" aria-labelledby="work-map-title">
  <div class="shell work-map-layout" data-work-map data-source="{relative("portfolio/map-points.json", origin)}">
    <div class="work-map-sidebar">
      <div class="work-map-panel-head">
        <h2 id="work-map-title">География выполненных работ</h2>
        <label class="work-map-search">
          <svg class="icon" aria-hidden="true"><use href="#gd-icon-search"></use></svg>
          <input type="search" aria-label="Найти населённый пункт" placeholder="Найти город" autocomplete="off"
            spellcheck="false" aria-controls="work-map-cities">
        </label>
      </div>
      <div class="work-map-list-heading" aria-hidden="true"><span>Населённый пункт</span><span>Работ</span></div>
      <div class="work-map-results">
        <ul class="work-map-cities" id="work-map-cities" aria-label="Город на карте">
          {chr(10).join(city_buttons)}
        </ul>
        <p class="work-map-empty" role="status"></p>
      </div>
    </div>
    <div class="work-map-frame" id="work-map-view">
      <iframe src="{widget}" title="Карта: {name}" loading="lazy" allowfullscreen></iframe>
      <button class="work-map-activate" type="button" hidden>Управлять картой</button>
      <p class="work-map-demo-notice" role="status" hidden>Тестовая карта · условные точки</p>
      <div class="work-map-interactive" aria-label="Интерактивная карта выполненных работ" hidden></div>
      <script type="application/json" data-work-map-projects>{project_data}</script>
    </div>
  </div>
</section>'''


def portfolio_seo(region: str, origin: str, category: str = "", work: Work | None = None) -> str:
    _, place = REGIONAL_NAMES[region]
    if category == "divany":
        subject = "диванов"
        intro = (
            f"Перетягиваем диваны в {place}. Если износились только подушки или подлокотники, "
            "обсудим частичную замену ткани. Если сиденье просело или диван заедает при раскладывании, "
            "мастер при осмотре проверит наполнитель и механизм."
        )
        tips = (
            "Сфотографируйте диван целиком, затем отдельно снимите потёртости, швы и повреждённые места.",
            "Если диван раскладывается, покажите его в разложенном виде и опишите, где заедает механизм.",
            "Отметьте, какие части нужно обновить: одну секцию, съёмные подушки, подлокотники или весь диван.",
        )
        photo = ("velour-case-settee-detail.webp", "Стяжка и подлокотник дивана после перетяжки", 1280, 960)
    elif category == "kresla":
        subject = "кресел"
        intro = (
            f"Перетягиваем кресла в {place}. На осмотре проверим, можно ли сохранить подлокотники, "
            "ножки и форму сиденья. Образец ткани можно приложить к спинке и изгибам, чтобы сравнить цвет при вашем освещении."
        )
        tips = (
            "Снимите кресло спереди и сбоку, чтобы было видно форму спинки и подлокотников.",
            "Покажите потёртости крупным планом и скажите, если сиденье стало слишком мягким.",
            "Уточните, хотите ли сохранить кант, пуговицы или деревянные детали.",
        )
        photo = ("velour-case-chair-cushion.webp", "Обивка кресла и декоративная подушка после перетяжки", 960, 1280)
    else:
        subject = "мебели"
        intro = (
            f"Фабрика «Граф Диванов» перетягивает и ремонтирует мебель в {place}. По фото до и после "
            "можно рассмотреть цвет обивки, швы, кант и форму подушек. Если нашли похожую "
            "работу, покажите её дизайнеру на выезде."
        )
        tips = (
            "Сфотографируйте мебель целиком, а потёртости, разрывы и повреждённые швы снимите вблизи.",
            "Примерно измерьте мебель. Для углового дивана укажите длину каждой стороны.",
            "Отметьте, если сиденье просело, каркас скрипит или механизм заедает при раскладывании.",
        )
        photo = ("velour-case-settee-detail.webp", "Стяжка и швы дивана после перетяжки", 1280, 960)

    material = page_url(f"materials/{work.material}/" if work else "fabrics/", region, origin)
    fabric_label = work.fabric if work else "Виды мебельной обивки"
    if work:
        photo = (*work.photos[-1], *photo[2:])
        intro += f' <a class="underlined" href="{material}">{escape(fabric_label)}</a> — материал, использованный в этой работе.'
    article_slug, article_label = work.article if work else COST
    article = page_url(f"articles/{article_slug}/", region, origin)
    prices = page_url("service/#service-prices", region, origin)
    image, alt, width, height = photo
    list_items = "\n".join(f"          <li>{escape(tip)}</li>" for tip in tips)
    return f'''<section class="seo-band work-seo" data-section-tone="surface-soft" aria-labelledby="seo-title">
  <div class="shell section seo-copy">
    <div class="seo-copy-intro">
      <h2 id="seo-title" tabindex="-1">Перетяжка {subject} в {place}</h2>
      <div class="seo-copy-teaser">
        <p>{intro}</p>
      </div>
    </div>
    <div class="seo-copy-continuation" id="seo-continuation" inert>
      <div class="seo-copy-expanded">
        <img class="seo-copy-photo" src="{asset(image, origin)}" width="{width}" height="{height}" alt="{escape(alt)}" loading="lazy" decoding="async">
        <h3 tabindex="-1">Что подготовить к осмотру</h3>
        <ul>
{list_items}
        </ul>
        <h3>Как выбираем ткань и считаем стоимость</h3>
        <p>Дизайнер привезёт образцы. Приложите их к мебели при дневном свете и под лампой. Расчёт зависит от расхода ткани, числа деталей и ремонта, который потребуется после осмотра.</p>
        <p><a class="underlined" href="{material}">{escape(fabric_label)}</a> и <a class="underlined" href="{prices}">цены на работы</a> помогут подготовиться к встрече.</p>
        <h3>Как заказать перетяжку</h3>
        <p>Оставьте заявку в форме ниже. Договоримся о бесплатном выезде дизайнера в {place}, а после осмотра обсудим состав работ, цену и время вывоза мебели.</p>
        <p><a class="underlined" href="{article}">{escape(article_label)}</a></p>
      </div>
    </div>
    <button class="seo-copy-toggle" type="button" aria-controls="seo-continuation" aria-expanded="false">
      <span>Показать больше</span><svg class="icon icon-expand" aria-hidden="true"><use href="#gd-icon-plus"></use></svg><svg class="icon icon-collapse" aria-hidden="true"><use href="#gd-icon-minus"></use></svg>
    </button>
  </div>
</section>'''


def catalog(region: str, origin: str, key: str = "") -> tuple[str, str, str]:
    _, place = REGIONAL_NAMES[region]
    category = CATEGORIES.get(key)
    title = category.heading if category else "Выполненные работы"
    intro = category.description if category else (
        "Диваны и кресла до и после перетяжки. В каждой работе — фотографии, выбранная обивка и описание того, что изменилось."
    )
    selected = [work for work in WORKS if not key or work.category == key]
    cards = "\n".join(card(work, region, origin, index == 0) for index, work in enumerate(selected))
    parents = (("Выполненные работы", ""),) if category else ()
    photo = selected[0].photos[1][0] if category else "overview-portfolio.webp"
    map_content = "" if category else map_section(region, origin) + "\n"
    content = f'''{hero(title, intro, region, origin, parents, photo)}
{map_content}<section class="section work-catalog" data-section-tone="surface" aria-labelledby="work-catalog-title">
  <div class="shell">
    {category_links(region, origin, key)}
    <h2 class="work-visually-hidden" id="work-catalog-title">{category.name if category else 'Все работы'}</h2>
    <div class="blog-grid">
      {cards}
    </div>
    <section class="fabric-visit" aria-labelledby="work-visit-title">
      <div>
        <h3 id="work-visit-title">Обсудите перетяжку своей мебели</h3>
        <p>Покажите дизайнеру свою мебель. Он привезёт образцы, осмотрит обивку и рассчитает стоимость работ.</p>
      </div>
      {lead("Перетяжка мебели")}
    </section>
  </div>
</section>'''
    return f"{title} — Граф Диванов", intro, content + "\n" + portfolio_seo(region, origin, key)


def photo_gallery(work: Work, origin: str) -> str:
    before, after = work.photos[:2]
    thumbs = "\n".join(
        f'''<button class="project-thumbnail" type="button" aria-controls="project-lightbox" aria-haspopup="dialog"
            aria-label="Открыть фото. {escape(label)}" data-project-image="{escape(label)}">
          <img src="{asset(image, origin)}" alt="" loading="lazy" decoding="async">
        </button>''' for image, label in work.photos
    )
    return f'''<div class="work-case-photos project-media">
    <div class="comparison" style="--split: 50%">
      <img src="{asset(after[0], origin)}" alt="{escape(after[1])}" fetchpriority="high" decoding="async">
      <img class="comparison-before" src="{asset(before[0], origin)}" alt="{escape(before[1])}" decoding="async">
      <span class="side-label side-before">До</span><span class="side-label side-after">После</span>
      <span class="comparison-divider" aria-hidden="true"><span><svg class="icon"><use href="#gd-icon-compare"></use></svg></span></span>
      <input type="range" min="0" max="100" value="50" aria-label="Сравнить мебель до и после перетяжки">
    </div>
    <div class="project-thumbnails work-case-thumbnails" role="group" aria-label="Фото этой работы">
      {thumbs}
    </div>
  </div>'''


LIGHTBOX = '''<dialog aria-label="Фотографии проекта" class="dialog project-lightbox" id="project-lightbox">
  <button aria-label="Закрыть галерею" autofocus class="close-button" data-close type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-close"></use></svg></button>
  <button aria-label="Предыдущая фотография" class="project-lightbox-arrow" data-gallery-prev type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-chevron-down"></use></svg></button>
  <img alt="">
  <button aria-label="Следующая фотография" class="project-lightbox-arrow" data-gallery-next type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-chevron-down"></use></svg></button>
</dialog>'''


def case(work: Work, region: str, origin: str) -> tuple[str, str, str]:
    _, place = REGIONAL_NAMES[region]
    category = CATEGORIES[work.category]
    parents = (("Выполненные работы", ""), (category.name, f"{work.category}/"))
    material_url = page_url(f"materials/{work.material}/", region, origin)
    article_url = page_url(f"articles/{work.article[0]}/", region, origin)
    related = sorted(
        (item for item in WORKS if item != work),
        key=lambda item: (item.category != work.category, item.material != work.material),
    )[:3]
    cards = "\n".join(card(item, region, origin) for item in related)
    content = f'''{hero(work.title, work.summary, region, origin, parents, work.photos[1][0])}
<section class="section work-detail" data-section-tone="surface" aria-labelledby="work-detail-title">
  <div class="shell">
    <article class="project work-case">
      {photo_gallery(work, origin)}
      <div class="project-copy work-case-facts">
        <h2 id="work-detail-title">О работе</h2>
        <dl class="project-details">
          <div><dt>Тип мебели</dt><dd>{escape(work.furniture)}</dd></div>
          <div><dt>Город заказа</dt><dd>{escape(work.city or 'Не указан в архиве')}</dd></div>
          <div class="work-case-wide"><dt>Проблема</dt><dd>{escape(work.problem)}</dd></div>
          <div class="work-case-wide">
            <dt>Новая обивка</dt>
            <dd><a class="project-fabric underlined" href="{material_url}">
              <img src="{asset(work.swatch, origin)}" alt="" width="46" height="46" loading="lazy">
              <span>{escape(work.fabric)}</span>
            </a></dd>
          </div>
        </dl>
        {lead(work.furniture)}
      </div>
    </article>
    <div class="work-story">
      <article class="work-story-copy">
        <h2>Как перетянули мебель</h2>
        <h3>До перетяжки</h3>
        <p>{escape(work.before)}</p>
        <h3>Что сделали</h3>
        <p>{escape(work.result)}</p>
      </article>
      <aside class="work-article">
        <h3>Полезная статья</h3>
        <a class="underlined" href="{article_url}">{escape(work.article[1])}</a>
      </aside>
    </div>
    <section class="fabric-visit" aria-labelledby="work-visit-title">
      <div>
        <h3 id="work-visit-title">Нужна перетяжка в {place}?</h3>
        <p>Покажите дизайнеру свою мебель. Он привезёт образцы тканей и рассчитает стоимость работ после осмотра.</p>
      </div>
      {lead(work.furniture)}
    </section>
  </div>
  {LIGHTBOX}
</section>
<section class="section work-related" data-section-tone="surface" aria-labelledby="work-related-title">
  <div class="shell">
    <div class="work-section-heading">
      <h2 id="work-related-title">Похожие работы</h2>
      <a class="underlined" href="{relative(portfolio_path(region), origin)}">Все работы</a>
    </div>
    <div class="blog-grid">
      {cards}
    </div>
  </div>
</section>'''
    seo = portfolio_seo(region, origin, work.category, work)
    return f"{work.title} — портфолио «Граф Диванов»", work.summary, content + "\n" + seo


def rebase_links(shell: str, origin: str, base: str) -> str:
    def replace(match: re.Match[str]) -> str:
        attr, href = match.groups()
        url = urlsplit(href)
        if not url.path or url.scheme or url.netloc or url.path.startswith("/"):
            return match[0]
        path = posixpath.normpath(posixpath.join(base, url.path))
        if url.path.endswith("/"):
            path += "/"
        href = urlunsplit(url._replace(path=relative(path, origin)))
        return f'{attr}="{href}"'

    return re.sub(r'(href|src)="([^"]+)"', replace, shell)


def city_switch(shell: str, region: str, origin: str, suffix: str) -> str:
    links = []
    for key, (name, _) in REGIONAL_NAMES.items():
        url = relative(portfolio_path(key, suffix), origin)
        current = ' aria-current="true"' if key == region else ""
        links.append(f'<a href="{url}"{current}>{name}</a>')
    return re.sub(
        r'(<div class="city-options" id="city-options">).*?(</div>)',
        lambda match: match[1] + "".join(links) + match[2], shell, count=1,
    )


def render(region: str, base: str, shell: str, suffix: str,
           content: tuple[str, str, str], has_gallery: bool = False) -> None:
    origin = portfolio_path(region, suffix)
    title, description, body = content
    page = rebase_links(shell, origin, base)
    page = city_switch(page, region, origin, suffix)
    page = re.sub(r'(sections\.css)(?:\?[^"\s]*)?(?=")', r'\1?v=portfolio-blog-cards', page)
    page = re.sub(r"<title>.*?</title>", f"<title>{escape(title)}</title>", page, count=1)
    page = re.sub(
        r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escape(description)}">',
        page, count=1,
    )
    page = re.sub(r'<meta name="keywords" content="[^"]*">\n', "", page, count=1)
    styles = f'<link rel="stylesheet" href="{relative("portfolio/layout.css", origin)}?v=portfolio-map-demo">\n'
    styles += f'<script defer src="{relative("seo-copy.js", origin)}?v=initially-collapsed"></script>\n'
    if not suffix:
        styles += f'<script defer src="{relative("portfolio/map.js", origin)}?v=work-map-demo"></script>\n'
    if has_gallery:
        styles += f'<script defer src="{relative("portfolio.js", origin)}?v=case-gallery"></script>\n'
    page = page.replace("</head>", styles + "</head>", 1)
    page = page.replace('<main id="main"></main>', f'<main id="main">\n{body}\n</main>', 1)
    destination = SITE / origin / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(page.encode("utf-8"))


def main() -> None:
    for region in REGIONAL_NAMES:
        base = portfolio_path(region)
        shell = (SITE / base / "index.html").read_text(encoding="utf-8")
        shell, count = re.subn(r'<main id="main">.*?</main>', '<main id="main"></main>', shell, count=1, flags=re.S)
        if count != 1:
            raise ValueError(f"{base} must contain the site main element")
        shell = re.sub(r'<script defer src="(?:[^"]*/)?seo-copy\.js[^"]*"></script>\n', "", shell)
        shell = re.sub(r'<script defer src="(?:[^"]*/)?map\.js[^"]*"></script>\n', "", shell)
        shell = re.sub(r'<link rel="stylesheet" href="(?:[^"]*/)?layout\.css[^"]*">\n', "", shell)
        render(region, base, shell, "", catalog(region, base))
        for key in CATEGORIES:
            suffix = key + "/"
            origin = portfolio_path(region, suffix)
            render(region, base, shell, suffix, catalog(region, origin, key))
        for work in WORKS:
            origin = portfolio_path(region, work.path)
            render(region, base, shell, work.path, case(work, region, origin), has_gallery=True)


if __name__ == "__main__":
    main()
