function initDemoForms(activeCity) {
  document.querySelectorAll("[data-demo-form]").forEach((form) => {
    form.elements.city.value = activeCity;
    const phone = form.elements.phone;
    const name = form.elements.namedItem("name");
    const message = form.elements.namedItem("message");
    const consent = form.elements.namedItem("consent");
    const status = form.querySelector(".form-status");
    form.addEventListener("input", (event) => {
      if (![phone, name, message, consent].includes(event.target)) return;
      event.target.setCustomValidity("");
      status.textContent = "";
    });
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (name && !name.value.trim()) {
        name.setCustomValidity("Введите имя.");
        name.reportValidity();
        return;
      }
      const digits = phone.value.replace(/\D/g, "");
      if (!/^(?:[78])?\d{10}$/.test(digits)) {
        phone.setCustomValidity("Введите 10 цифр номера или номер с +7.");
        phone.reportValidity();
        return;
      }
      if (message && !message.value.trim()) {
        message.setCustomValidity("Напишите отзыв.");
        message.reportValidity();
        return;
      }
      status.textContent = "Проверка формы прошла. В макете заявки не отправляются.";
    });
  });
}
