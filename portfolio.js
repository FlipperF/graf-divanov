const projectSwitch = document.querySelector(".project-switch");
const projectScrollGuide = document.querySelector(".project-switch-guide");

if (projectSwitch && projectScrollGuide) {
  const pageUrl = new URL(window.location.href);
  const projectButtons = [...projectSwitch.querySelectorAll("button")];
  const currentCategory = projectSwitch.querySelector('a[aria-current="page"]');
  let railWidth = projectSwitch.clientWidth;

  function revealOption(option) {
    if (!option || projectSwitch.scrollWidth <= projectSwitch.clientWidth) return;
    const rail = projectSwitch.getBoundingClientRect();
    const item = option.getBoundingClientRect();
    const delta = Math.min(0, item.left - rail.left) || Math.max(0, item.right - rail.right);
    if (delta) projectSwitch.scrollBy({ left: delta, behavior: "instant" });
  }

  function updateProjectScrollGuide() {
    const { clientWidth, scrollWidth, scrollLeft } = projectSwitch;
    const maxScroll = scrollWidth - clientWidth;
    projectScrollGuide.hidden = maxScroll < 1;
    if (projectScrollGuide.hidden) return;

    const offset = Math.max(0, Math.min(scrollLeft, maxScroll));
    projectScrollGuide.style.setProperty("--project-scroll-width", `${100 * clientWidth / scrollWidth}%`);
    projectScrollGuide.style.setProperty("--project-scroll-offset", `${100 * offset / clientWidth}%`);
  }

  projectSwitch.addEventListener("scroll", updateProjectScrollGuide, { passive: true });
  const projectSwitchObserver = new ResizeObserver(() => {
    if (railWidth !== projectSwitch.clientWidth) {
      railWidth = projectSwitch.clientWidth;
      revealOption(currentCategory);
    }
    updateProjectScrollGuide();
  });
  projectSwitchObserver.observe(projectSwitch);
  Array.from(projectSwitch.children).forEach((option) => projectSwitchObserver.observe(option));

  function selectProject(button) {
    projectButtons.forEach((item) => {
      const isSelected = item === button;
      item.setAttribute("aria-pressed", String(isSelected));
      document.getElementById(item.getAttribute("aria-controls")).hidden = !isSelected;
    });

    revealOption(button);
  }
  projectButtons.forEach((button) => {
    button.addEventListener("click", () => selectProject(button));
  });
  const requestedProject = projectButtons.find((button) => button.getAttribute("aria-controls") === pageUrl.searchParams.get("project"));
  if (requestedProject) selectProject(requestedProject);
  revealOption(currentCategory);
  updateProjectScrollGuide();
}

const projectLightbox = document.querySelector("#project-lightbox");
if (projectLightbox) {
  const lightboxImage = projectLightbox.querySelector("img");
  const lightboxArrows = projectLightbox.querySelectorAll(".project-lightbox-arrow");
  let galleryImages = [];
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let galleryIndex = 0;
  let imageRequest = 0;
  let imageAnimation;

  function setProjectImage(picture) {
    lightboxImage.src = picture.querySelector("img").src;
    lightboxImage.alt = picture.dataset.projectImage;
  }

  async function moveProjectImage(direction) {
    if (galleryImages.length < 2) return;

    galleryIndex = (galleryIndex + direction + galleryImages.length) % galleryImages.length;
    const picture = galleryImages[galleryIndex];
    const request = ++imageRequest;
    imageAnimation?.cancel();

    if (reducedMotion.matches || !lightboxImage.animate) {
      setProjectImage(picture);
      return;
    }

    const nextImage = picture.querySelector("img");
    nextImage.loading = "eager";
    try {
      await nextImage.decode();
    } catch {
      // Let the browser display the image or its fallback text.
    }
    if (request !== imageRequest || !projectLightbox.open) return;

    imageAnimation = lightboxImage.animate(
      [{ opacity: 1, translate: "0" }, { opacity: 0.25, translate: `${-direction * 18}px` }],
      { duration: 100, easing: "ease-in", fill: "forwards" },
    );
    try {
      await imageAnimation.finished;
    } catch {
      return;
    }
    if (request !== imageRequest || !projectLightbox.open) return;

    setProjectImage(picture);
    imageAnimation.cancel();
    imageAnimation = lightboxImage.animate(
      [{ opacity: 0.25, translate: `${direction * 24}px` }, { opacity: 1, translate: "0" }],
      { duration: 220, easing: "ease-out" },
    );
  }

  document.querySelectorAll(".project-thumbnails").forEach((group) => {
    const pictures = [...group.querySelectorAll("[data-project-image]")];
    pictures.forEach((picture, index) => {
      picture.addEventListener("click", () => {
        galleryImages = pictures;
        const heading = document.getElementById(group.getAttribute("aria-labelledby")) ||
          group.closest(".project")?.querySelector("h2, h3");
        projectLightbox.setAttribute("aria-label", heading?.textContent || "Фотографии проекта");
        lightboxArrows.forEach((arrow) => { arrow.hidden = pictures.length < 2; });
        galleryIndex = index;
        setProjectImage(pictures[index]);
        projectLightbox.showModal();
      });
    });
  });

  projectLightbox.querySelector("[data-gallery-prev]").addEventListener("click", () => moveProjectImage(-1));
  projectLightbox.querySelector("[data-gallery-next]").addEventListener("click", () => moveProjectImage(1));
  projectLightbox.addEventListener("close", () => {
    imageRequest++;
    imageAnimation?.cancel();
  });
  projectLightbox.addEventListener("click", (event) => {
    if (event.target === projectLightbox) projectLightbox.close();
  });
  projectLightbox.addEventListener("keydown", (event) => {
    if (galleryImages.length > 1 && (event.key === "ArrowLeft" || event.key === "ArrowRight")) {
      event.preventDefault();
      moveProjectImage(event.key === "ArrowLeft" ? -1 : 1);
    }
  });
}
