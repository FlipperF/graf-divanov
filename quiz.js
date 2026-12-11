{
  const quizAssets = new URL("assets/", document.currentScript.src).href;
  const form = document.querySelector(".quiz-form");
  const question = form.querySelector("#quiz-question");
  const body = form.querySelector(".quiz-body");
  const options = form.querySelector(".quiz-options");
  const finish = form.querySelector(".quiz-finish");
  const contactCard = finish.querySelector(".quiz-contact-card");
  const summary = form.querySelector(".quiz-summary");
  const error = form.querySelector(".quiz-error");
  const back = form.querySelector("[data-quiz-back]");
  const next = form.querySelector("[data-quiz-next]");
  const count = form.querySelector("#quiz-count");
  const progress = form.querySelector('[role="progressbar"]');

  const furniture = {
    name: "furniture",
    label: "Мебель",
    title: "Какую мебель хотите обновить?",
    choices: [
      ["sofa", "Диван", "quiz-furniture-sofa"],
      ["chair", "Кресло", "quiz-furniture-chair"],
      ["bed", "Кровать или изголовье", "quiz-furniture-bed"],
      ["seats", "Стулья или уголок", "quiz-furniture-seats"],
      ["wood", "Деревянная мебель", "quiz-furniture-wood"],
      ["other", "Другой предмет"]
    ]
  };
  const work = {
    name: "work",
    label: "Работы",
    title: "Что нужно сделать с мебелью?",
    choices: [
      ["upholster", "Перетянуть мебель"],
      ["filling", "Заменить наполнитель"],
      ["defects", "Убрать сколы и царапины"],
      ["frame", "Отремонтировать конструкцию"],
      ["help", "Не знаю — нужна консультация"]
    ]
  };
  const upholstery = {
    name: "material",
    label: "Материал",
    title: "Какой материал хотите использовать?",
    photos: true,
    choices: [
      ["velour", "Велюр", "quiz-fabric-velour"],
      ["matting", "Рогожка", "quiz-fabric-matting"],
      ["chenille", "Шенилл", "quiz-fabric-chenille"],
      ["flock", "Флок", "quiz-fabric-flock"],
      ["jacquard", "Жаккард", "quiz-fabric-jacquard"],
      ["microfiber", "Микрофибра", "quiz-fabric-microfiber"],
      ["corduroy", "Вельвет", "quiz-fabric-corduroy"],
      ["alcantara", "Алькантара", "quiz-fabric-alcantara"],
      ["antivandal", "Антивандальная ткань", "quiz-fabric-antivandal"]
    ]
  };
  const specialConditions = {
    name: "special_conditions",
    label: "Спецусловия",
    title: "Какие специальные условия могут быть актуальны?",
    choices: [
      ["pensioner", "Скидка при заказе на пенсионера", null, "user"],
      ["family", "Скидка семьям с детьми до 18 лет", null, "users"],
      ["multiple", "Заказ от 2 предметов мебели", null, "sofa"],
      ["designer", "Индивидуальная скидка от дизайнера", null, "ruler"],
      ["personal", "Хочу получить персональные предложения", null, "tag"],
      ["birthday", "Скидка в день рождения (или в течение 30 дней после)", null, "cake"],
      ["business", "Заказ на юрлицо (особые условия)", null, "briefcase"],
      ["later", "Решу позже", null, "arrow-right"]
    ]
  };
  const steps = [furniture, work, upholstery, specialConditions];
  const answers = new Map();
  const motion = matchMedia("(prefers-reduced-motion: no-preference)");
  let step = 0;
  let autoAdvance;
  let stepAnimation;

  function render() {
    const current = steps[step];
    const isLast = !current;
    count.textContent = `Шаг ${step + 1} из ${steps.length + 1}`;
    progress.setAttribute("aria-valuenow", step + 1);
    progress.firstElementChild.style.setProperty("--quiz-progress", (step + 1) / (steps.length + 1));
    question.textContent = current?.title ?? "Оставьте контакты для расчёта";
    back.hidden = step === 0;
    next.hidden = isLast;
    finish.hidden = contactCard.disabled = !isLast;
    options.hidden = isLast;
    error.textContent = "";
    options.replaceChildren();

    if (isLast) {
      summary.replaceChildren();
      steps.forEach(({ name, label, choices }) => {
        const group = document.createElement("div");
        const term = document.createElement("dt");
        const description = document.createElement("dd");
        term.textContent = label;
        description.textContent = choices.find(([value]) => value === answers.get(name))[1];
        group.append(term, description);
        summary.append(group);
      });
      return;
    }

    options.classList.toggle("quiz-photos", current === furniture || current.photos === true);
    options.classList.toggle("quiz-materials", current === upholstery);
    current.choices.forEach(([value, label, photo, icon]) => {
      const card = document.createElement("label");
      const radio = document.createElement("input");
      const caption = document.createElement("span");
      radio.type = "radio";
      radio.name = "quiz-choice";
      radio.value = value;
      radio.checked = answers.get(current.name) === value;
      caption.className = "quiz-choice-label";
      if (icon) {
        caption.innerHTML = `<svg class="icon" aria-hidden="true"><use href="#gd-icon-${icon}"/></svg>`;
        const text = document.createElement("span");
        text.textContent = label;
        caption.append(text);
      } else {
        caption.textContent = label;
      }
      card.className = "quiz-choice";
      card.append(radio);

      if (photo) {
        const image = document.createElement("img");
        image.src = `${quizAssets}${photo}.webp`;
        image.alt = "";
        image.loading = "lazy";
        image.width = current === upholstery ? 480 : 930;
        image.height = current === upholstery ? 240 : 500;
        card.append(image);
      } else if (current === furniture) {
        const illustration = document.createElement("span");
        illustration.className = "quiz-choice-illustration";
        illustration.innerHTML = `<svg class="icon" aria-hidden="true"><use href="#gd-icon-box"/></svg>`;
        card.append(illustration);
      }

      card.append(caption);
      options.append(card);
    });
  }

  function focusQuestion() {
    question.focus({ preventScroll: true });
    const rect = question.getBoundingClientRect();
    const scrollInset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
    if (rect.top < scrollInset + 12 || rect.bottom > innerHeight) {
      question.scrollIntoView({ block: "start" });
    }
  }

  function moveStep(direction, animate) {
    clearTimeout(autoAdvance);
    stepAnimation?.cancel();
    step += direction;
    render();
    focusQuestion();

    if (animate && motion.matches) {
      stepAnimation = body.animate(
        [{ opacity: .4, transform: `translateX(${direction * 10}px)` }, { opacity: 1, transform: "none" }],
        { duration: 200, easing: getComputedStyle(body).getPropertyValue("--ease-out").trim() }
      );
    }
  }

  options.addEventListener("change", (event) => {
    answers.set(steps[step].name, event.target.value);
    error.textContent = "";
  });

  options.addEventListener("click", (event) => {
    if (event.detail === 0 || !event.target.matches('input[type="radio"]')) return;
    clearTimeout(autoAdvance);
    autoAdvance = setTimeout(() => moveStep(1, true), 140);
  });

  options.addEventListener("keydown", (event) => {
    if (!event.target.matches('input[type="radio"]')) return;
    // Arrow keys only move the selection. Space and Enter confirm it.
    clearTimeout(autoAdvance);
    if (event.key !== " " && event.key !== "Enter") return;
    event.preventDefault();
    answers.set(steps[step].name, event.target.value);
    moveStep(1, false);
  });

  next.addEventListener("click", (event) => {
    if (!answers.has(steps[step].name)) {
      error.textContent = "Выберите один вариант, чтобы продолжить.";
      options.querySelector("input").focus();
      return;
    }
    moveStep(1, event.detail > 0);
  });

  back.addEventListener("click", (event) => {
    finish.querySelector(".form-status").textContent = "";
    moveStep(-1, event.detail > 0);
  });

  form.addEventListener("formdata", ({ formData }) => {
    formData.delete("quiz-choice");
    answers.forEach((value, name) => formData.set(name, value));
  });

  render();
}
