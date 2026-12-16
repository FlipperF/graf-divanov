"""Render the static portfolio catalog, category pages and case studies."""

from __future__ import annotations

import json
import posixpath
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from portfolio_copy import PORTFOLIO_COPY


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
    work_type: str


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
    illustrated_before: bool = False
    detail_photo_size: tuple[int, int] | None = None
    case_heading: str = ""
    before_angles: tuple[tuple[str, str], ...] = ()
    illustrated_angles: tuple[tuple[str, str], ...] = ()
    steps: tuple[tuple[str, str], ...] = ()
    material_note: str = ""

    @property
    def path(self) -> str:
        return f"{self.category}/{self.slug}/"


CATEGORIES = {
    "divany": Category(
        "Диваны", "Диваны до и после перетяжки",
        "Прямые диваны и модели с каретной стяжкой. Посмотрите, как меняется обивка и какие детали удаётся сохранить.",
        "Перетяжка дивана",
    ),
    "kresla": Category(
        "Кресла", "Кресла до и после перетяжки",
        "Посмотрите на посадку новой ткани, форму подлокотников и швы на готовом кресле.",
        "Перетяжка кресла",
    ),
    "izgolovya": Category(
        "Изголовья", "Изголовья до и после перетяжки",
        "Как меняется мягкое изголовье после замены обивки и как сохраняем форму панелей и швы.",
        "Перетяжка изголовья",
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
        case_heading="Перетяжка дивана с каретной стяжкой",
        before_angles=(
            ("velour-case-settee-before-angle.webp", "Диван в голубой обивке вполоборота"),
            ("velour-case-settee-before-side.webp", "Подлокотник и спинка до перетяжки"),
        ),
        steps=(
            ("Сохранили рисунок стяжки", "При раскрое учли глубину складок и расположение пуговиц на спинке."),
            ("Сшили новую обивку", "Из светло-серого велюра сделали детали для сиденья, спинки, подлокотников и основания."),
            ("Собрали спинку", "Обтянули пуговицы той же тканью и восстановили рельеф стяжки."),
        ),
        material_note="На складках и выпуклых участках светло-серый ворс по-разному отражает свет. Это заметно на спинке и изгибах подлокотников.",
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
        case_heading="Перетяжка кресла с фигурными подлокотниками",
        before_angles=(("velour-case-chair-before-side.webp", "Кресло в сиреневой обивке сбоку"),),
        steps=(
            ("Повторили контур подлокотников", "Выкроили детали так, чтобы шов прошёл вдоль изгиба."),
            ("Обновили обивку кресла", "Сшили детали для спинки, подлокотников и съёмной подушки сиденья."),
        ),
        material_note="Пыльно-розовый велюр выбрали для всего кресла, включая съёмную подушку. Оттенок и ворс хорошо видны на боковом фото.",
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
        case_heading="Перетяжка прямого дивана серо-бежевым велюром",
        before_angles=(("company-straight-before-side.webp", "Прямой диван в коричневой обивке сбоку"),),
        steps=(
            ("Заменили потёртую ткань", "Перетянули основание, подлокотники и съёмные подушки."),
            ("Восстановили кант", "Повторили окантовку по краям съёмных подушек."),
        ),
        material_note="Серо-бежевый велюр использовали и на основании, и на съёмных подушках. На боковом ракурсе видны фактура ткани и линия канта.",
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
        case_heading="Перетяжка дивана «Честерфилд» зелёной экокожей",
        illustrated_angles=(("company-chesterfield-before-illustration.webp", "Потёртая обивка и правый подлокотник крупным планом"),),
        steps=(
            ("Заменили потрескавшуюся обивку", "Перетянули сиденье, спинку и закруглённые подлокотники."),
            ("Повторили стяжку", "Сохранили рисунок складок и рельеф спинки."),
        ),
        material_note="Изумрудную экокожу использовали для всей обивки. На крупном плане можно рассмотреть её поверхность и складки вокруг пуговиц.",
    ),
    Work(
        "uglovoy-divan-v-dvuh-ottenkah", "divany", "Угловой диван в двух оттенках",
        "Угловой диван", "Велюр двух оттенков", "velour", "quiz-fabric-velour.webp",
        "Нужно было обновить обивку углового дивана.",
        "Перетянули сиденья и спинку светло-серым велюром, а основание и боковины — тёмным.",
        "Для углового дивана подобрали два оттенка велюра. Светлый отвели для сидений и спинки, тёмный — для основания и боковин.",
        "Угловой диван перетянули двумя оттенками велюра. Светлая обивка выделяет сиденья и спинку, тёмная подчёркивает контур дивана.",
        (("project-sofa-before.webp", "Угловой диван до перетяжки"),
         ("project-sofa-after.webp", "Угловой диван после перетяжки"),
         ("project-sofa-side.webp", "Угловой диван сбоку"),
         ("project-sofa-detail.webp", "Сиденья и правый подлокотник крупным планом")),
        CHANGE_COVER,
        illustrated_before=True,
        detail_photo_size=(1200, 900),
        case_heading="Перетяжка углового дивана велюром двух оттенков",
        illustrated_angles=(("project-sofa-before-illustration.webp", "Угловая секция и потёртое сиденье сбоку"),),
        steps=(
            ("Подобрали два оттенка", "Светло-серый велюр выбрали для сидений и спинки, тёмный — для основания и боковин."),
            ("Обновили обивку секций", "Перетянули сиденья, спинку и подлокотники. Стык двух тканей виден на фото правого подлокотника."),
        ),
        material_note="Сочетание двух оттенков подчёркивает границу между сиденьями и основанием. На крупном плане можно сравнить обе ткани рядом.",
    ),
    Work(
        "kreslo-v-terrakotovoy-tkani", "kresla", "Домашнее кресло в терракотовой ткани",
        "Кресло", "Терракотовая рогожка", "matting", "quiz-fabric-matting.webp",
        "Ткань на сиденье и спинке потёрлась.",
        "Заменили обивку на терракотовую рогожку. Сохранили деревянные подлокотники и форму подушек.",
        "Потёртости были на сиденье и спинке. Для этих деталей выбрали рогожку терракотового оттенка.",
        "Перетянули сиденье и спинку, сохранив деревянные подлокотники и форму подушек. На крупном плане видно, как шов сиденья подходит к подлокотнику.",
        (("project-chair-before-phone.webp", "Кресло до перетяжки"),
         ("service-chair-phone.webp", "Кресло в терракотовой рогожке"),
         ("project-chair-side.webp", "Кресло после перетяжки сбоку"),
         ("project-chair-detail.webp", "Шов сиденья и деревянный подлокотник")),
        COST,
        illustrated_before=True,
        detail_photo_size=(1200, 900),
        case_heading="Перетяжка домашнего кресла терракотовой рогожкой",
        illustrated_angles=(("project-chair-before-illustration.webp", "Потёртый кант сиденья и деревянный подлокотник"),),
        steps=(
            ("Обновили сиденье и спинку", "Заменили потёртую ткань рогожкой терракотового оттенка."),
            ("Сохранили форму кресла", "Повторили форму подушек и оставили деревянные подлокотники."),
        ),
        material_note="У терракотовой рогожки заметно переплетение нитей. Фактуру можно рассмотреть на шве рядом с деревянным подлокотником.",
    ),
    Work(
        "svetloe-izgolove-s-vertikalnymi-shvami", "izgolovya", "Светлое изголовье с вертикальными швами",
        "Мягкое изголовье", "Светлый шенилл", "chenille", "quiz-fabric-chenille.webp",
        "Нужно было заменить тёмную обивку и сохранить отделку изголовья.",
        "Перетянули все панели светлым шениллом, сохранили вертикальные швы и отделку по краю.",
        "Тёмную обивку решили заменить светлой. При раскрое нужно было сохранить форму панелей и повторить расположение вертикальных швов.",
        "Обновили обивку всех панелей изголовья. На фото крупным планом видны фактура шенилла, вертикальные швы и отделка по краю.",
        (("project-bed-before-phone.webp", "Изголовье до перетяжки"),
         ("service-bed-phone.webp", "Кровать со светлым мягким изголовьем"),
         ("project-bed-side.webp", "Изголовье после перетяжки сбоку"),
         ("project-bed-detail.webp", "Фактура и вертикальные швы изголовья")),
        COST,
        illustrated_before=True,
        detail_photo_size=(1200, 900),
        case_heading="Перетяжка мягкого изголовья светлым шениллом",
        illustrated_angles=(("project-bed-before-illustration.webp", "Швы тёмного изголовья и закруглённый край"),),
        steps=(
            ("Обновили все панели", "Для каждой панели сшили новую обивку из светлого шенилла."),
            ("Повторили швы и отделку", "Сохранили расположение вертикальных швов и отделку по внешнему краю."),
        ),
        material_note="Светлый шенилл использовали на всех панелях. Фактура ткани и вертикальные швы видны на фотографии крупным планом.",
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
    return (
        '<nav class="work-categories project-switch" aria-label="Категории портфолио">'
        + "".join(links)
        + '</nav>\n    <div aria-hidden="true" class="project-switch-guide" hidden>'
        '<div class="project-switch-track"><span></span></div>'
        '<svg aria-hidden="true" class="icon"><use href="#gd-icon-swipe"></use></svg></div>'
    )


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
    widget = f"https://yandex.ru/map-widget/v1/?ll={longitude}%2C{latitude}&amp;z={zoom}&amp;l=map"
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
            "workType": CATEGORIES[work.category].work_type,
        } for work in WORKS
    }
    # Keep shared project details on the page and per-point addresses in map-points.json.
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
      <p class="work-map-demo-notice" role="status" hidden></p>
      <div class="work-map-interactive" aria-label="Интерактивная карта выполненных работ" hidden></div>
      <script type="application/json" data-work-map-projects>{project_data}</script>
    </div>
  </div>
</section>'''


def portfolio_seo(region: str, origin: str, category: str = "", work: Work | None = None) -> str:
    _, place = REGIONAL_NAMES[region]
    copy = PORTFOLIO_COPY[work.slug if work else category]
    photo = {
        "divany": ("velour-case-settee-detail.webp", "Стяжка и подлокотник дивана после перетяжки", 1280, 960),
        "kresla": ("velour-case-chair-cushion.webp", "Обивка кресла и декоративная подушка после перетяжки", 960, 1280),
        "izgolovya": ("project-bed-detail.webp", "Фактура и швы мягкого изголовья", 1200, 900),
        "": ("velour-case-settee-detail.webp", "Стяжка и швы дивана после перетяжки", 1280, 960),
    }[category]
    if work:
        photo = (*work.photos[-1], *(work.detail_photo_size or photo[2:]))
    image, alt, width, height = photo
    material = page_url(f"materials/{work.material}/" if work else "fabrics/", region, origin)
    fabric_label = work.fabric if work else "Виды мебельной обивки"
    category_article = {"divany": CHANGE_COVER, "kresla": PETS}
    article_slug, article_label = work.article if work else category_article.get(category, COST)
    article = page_url(f"articles/{article_slug}/", region, origin)
    prices = page_url("service/#service-prices", region, origin)
    list_items = "\n".join(f"          <li>{escape(item)}</li>" for item in copy.checklist)
    details = "\n        ".join(
        f"<h3>{escape(title)}</h3>\n        <p>{escape(paragraph.format(place=place))}</p>"
        for title, paragraph in copy.details
    )
    return f'''<section class="seo-band work-seo" data-section-tone="surface-soft" aria-labelledby="seo-title">
  <div class="shell section seo-copy">
    <div class="seo-copy-intro">
      <h2 id="seo-title" tabindex="-1">Перетяжка {escape(copy.subject)} в {escape(place)}</h2>
      <div class="seo-copy-teaser">
        <p>{escape(copy.intro.format(place=place))}</p>
      </div>
    </div>
    <div class="seo-copy-continuation" id="seo-continuation" inert>
      <div class="seo-copy-expanded">
        <img class="seo-copy-photo" src="{asset(image, origin)}" width="{width}" height="{height}" alt="{escape(alt)}" loading="lazy" decoding="async">
        <h3 tabindex="-1">{escape(copy.checklist_title)}</h3>
        <ul>
{list_items}
        </ul>
        {details}
        <p><a class="underlined" href="{material}">{escape(fabric_label)}</a> ·
          <a class="underlined" href="{prices}">Цены на работы</a> ·
          <a class="underlined" href="{article}">{escape(article_label)}</a></p>
      </div>
    </div>
    <button class="seo-copy-toggle" type="button" aria-controls="seo-continuation" aria-expanded="false">
      <span>Показать больше</span><svg class="icon icon-expand" aria-hidden="true"><use href="#gd-icon-plus"></use></svg><svg class="icon icon-collapse" aria-hidden="true"><use href="#gd-icon-minus"></use></svg>
    </button>
  </div>
</section>'''


def catalog(region: str, origin: str, key: str = "") -> tuple[str, str, str]:
    category = CATEGORIES.get(key)
    copy = PORTFOLIO_COPY[key]
    title = category.heading if category else "Выполненные работы"
    intro = category.description if category else (
        "Диваны, кресла и мягкие изголовья после перетяжки. Посмотрите фотографии, выбранную обивку и описание каждой работы."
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
        <h3 id="work-visit-title">{escape(copy.visit_title)}</h3>
        <p>{escape(copy.visit_text)}</p>
      </div>
      {lead("Перетяжка мебели")}
    </section>
  </div>
</section>'''
    return f"{title} — Граф Диванов", intro, content + "\n" + portfolio_seo(region, origin, key)


def photo_gallery(photos: tuple[tuple[str, str], ...], origin: str, heading_id: str) -> str:
    figures = []
    for image, label in photos:
        figures.append(f'''<figure>
        <button class="project-thumbnail" type="button" aria-controls="project-lightbox" aria-haspopup="dialog"
            aria-label="Открыть изображение. {escape(label)}" data-project-image="{escape(label)}">
          <img src="{asset(image, origin)}" alt="" loading="lazy" decoding="async">
        </button>
        <figcaption>{escape(label)}</figcaption>
      </figure>''')
    gallery_size = {1: " work-gallery-single", 2: " work-gallery-pair"}.get(len(photos), "")
    gallery_markup = "\n".join(figures)
    return f'''<div class="project-thumbnails work-gallery{gallery_size}" role="group" aria-labelledby="{heading_id}">
      {gallery_markup}
    </div>'''


LIGHTBOX = '''<dialog aria-label="Фотографии проекта" class="dialog project-lightbox" id="project-lightbox">
  <button aria-label="Закрыть галерею" autofocus class="close-button" data-close type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-close"></use></svg></button>
  <button aria-label="Предыдущая фотография" class="project-lightbox-arrow" data-gallery-prev type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-chevron-down"></use></svg></button>
  <img alt="">
  <button aria-label="Следующая фотография" class="project-lightbox-arrow" data-gallery-next type="button"><svg aria-hidden="true" class="icon"><use href="#gd-icon-chevron-down"></use></svg></button>
</dialog>'''


def case(work: Work, region: str, origin: str) -> tuple[str, str, str]:
    copy = PORTFOLIO_COPY[work.slug]
    category = CATEGORIES[work.category]
    parents = (("Выполненные работы", ""), (category.name, f"{work.category}/"))
    material_url = page_url(f"materials/{work.material}/", region, origin)
    related = sorted(
        (item for item in WORKS if item != work),
        key=lambda item: (item.category != work.category, item.material != work.material),
    )[:3]
    cards = "\n".join(card(item, region, origin) for item in related)
    heading = work.case_heading or work.title
    before_photos = (work.photos[0], *work.before_angles, *work.illustrated_angles)
    before_description = work.before
    if work.illustrated_before:
        before_description += " Вид до перетяжки воссоздан по имеющимся материалам."
    elif work.illustrated_angles:
        before_description += " Дополнительный ракурс воссоздан по архивному снимку."
    steps = "\n".join(
        f'<li><span class="work-case-step-number" aria-hidden="true">{number:02}</span>'
        f'<h3>{escape(title)}</h3><p>{escape(description)}</p></li>'
        for number, (title, description) in enumerate(work.steps, start=1)
    )
    content = f'''{hero(heading, work.summary, region, origin, parents, work.photos[1][0])}
<section class="section work-case-specifications" data-section-tone="surface" aria-labelledby="work-detail-title">
  <div class="shell">
    <h2 id="work-detail-title">Характеристики работы</h2>
    <dl class="work-specifications">
      <div><dt>Тип мебели</dt><dd>{escape(work.furniture)}</dd></div>
      <div><dt>Город заказа</dt><dd>{escape(work.city or 'Не указан в архиве')}</dd></div>
      <div><dt>Проблема</dt><dd>{escape(work.problem)}</dd></div>
      <div>
        <dt>Материал обивки</dt>
        <dd><a class="work-card-fabric underlined" href="{material_url}">
          <img src="{asset(work.swatch, origin)}" alt="" width="34" height="34" loading="lazy">
          {escape(work.fabric)}
        </a></dd>
      </div>
    </dl>
  </div>
</section>
<section class="section work-case-before" data-section-tone="surface" aria-labelledby="work-before-title">
  <div class="shell">
    <div class="section-heading">
      <h2 id="work-before-title">До перетяжки</h2>
      <p class="section-subtitle">{escape(before_description)}</p>
    </div>
    {photo_gallery(before_photos, origin, "work-before-title")}
  </div>
</section>
<section class="section work-case-after" data-section-tone="surface-soft" aria-labelledby="work-after-title">
  <div class="shell">
    <div class="section-heading">
      <h2 id="work-after-title">Что сделали</h2>
      <p class="section-subtitle">{escape(work.result)}</p>
    </div>
    <ol class="work-case-steps" role="list">
      {steps}
    </ol>
    {photo_gallery(work.photos[1:], origin, "work-after-title")}
  </div>
</section>
<section class="section work-case-material" data-section-tone="surface" aria-labelledby="work-material-title">
  <div class="shell">
    <div class="section-heading">
      <h2 id="work-material-title">Материал обивки</h2>
    </div>
    <div class="work-material-feature">
      <img src="{asset(work.swatch, origin)}" alt="{escape(work.fabric)}" loading="lazy" decoding="async">
      <div>
        <h3>{escape(work.fabric)}</h3>
        <p>{escape(work.material_note)}</p>
        <a class="button button-outline" href="{material_url}">Подробнее о материале</a>
      </div>
    </div>
    <section class="fabric-visit" aria-labelledby="work-visit-title">
      <div>
        <h3 id="work-visit-title">{escape(copy.visit_title)}</h3>
        <p>{escape(copy.visit_text)}</p>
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
    return f"{heading} — портфолио «Граф Диванов»", work.summary, content + "\n" + seo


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
    sections_version = "portfolio-blog-cards" if has_gallery else "portfolio-category-rail"
    page = re.sub(r'(sections\.css)(?:\?[^"\s]*)?(?=")', rf'\1?v={sections_version}', page)
    page = re.sub(r"<title>.*?</title>", f"<title>{escape(title)}</title>", page, count=1)
    page = re.sub(
        r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escape(description)}">',
        page, count=1,
    )
    page = re.sub(r'<meta name="keywords" content="[^"]*">\n', "", page, count=1)
    layout_version = "portfolio-case-captions-4" if has_gallery else "portfolio-category-rail"
    styles = f'<link rel="stylesheet" href="{relative("portfolio/layout.css", origin)}?v={layout_version}">\n'
    styles += f'<script defer src="{relative("seo-copy.js", origin)}?v=initially-collapsed"></script>\n'
    if not suffix:
        styles += f'<script defer src="{relative("portfolio/map.js", origin)}?v=work-map-yandex-v2-0-3"></script>\n'
    script_version = "case-captions" if has_gallery else "portfolio-category-rail"
    styles += f'<script defer src="{relative("portfolio.js", origin)}?v={script_version}"></script>\n'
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
        shell = re.sub(r'<script defer src="(?:[^"]*/)?portfolio\.js[^"]*"></script>\n', "", shell)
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
