{
  const deck = document.querySelector(".process-deck");
  const list = deck.querySelector(".process-steps");
  const cards = [...list.children];
  const controls = deck.querySelector(".process-deck-controls");
  const status = controls.querySelector(".process-deck-status");
  const mobile = matchMedia("(max-width: 640px)");
  const motion = matchMedia("(prefers-reduced-motion: no-preference)");
  const ease = getComputedStyle(deck).getPropertyValue("--ease-out").trim();

  let index = 0;
  let drag = null;
  let dragFrame = 0;
  let preview = null;
  let settlement = null;

  const wrap = (position) => (position + cards.length) % cards.length;
  const pose = (distance) => {
    const tilt = Math.max(-8, Math.min(8, distance / 24));
    return `translateX(${distance}px) rotate(${tilt}deg)`;
  };
  const previewPose = (progress) =>
    `translateY(${8 * (1 - progress)}px) scale(${1 - .04 * (1 - progress)})`;

  function showStep() {
    deck.toggleAttribute("data-swipe", mobile.matches);
    controls.hidden = !mobile.matches;
    cards.forEach((card, position) => {
      const active = position === index;
      card.toggleAttribute("data-active", mobile.matches && active);
      card.inert = mobile.matches && !active;
    });
    status.textContent = `${index + 1} / ${cards.length}`;
  }

  function clearPreview() {
    if (!preview) return;
    preview.removeAttribute("data-preview");
    preview.style.transform = "";
    preview = null;
  }

  function showPreview(direction) {
    const next = cards[wrap(index + direction)];
    if (preview === next) return;
    clearPreview();
    preview = next;
    preview.setAttribute("data-preview", "");
  }

  function renderDrag(distance, width) {
    showPreview(distance < 0 ? 1 : -1);
    cards[index].style.transform = pose(distance);
    preview.style.transform = previewPose(Math.min(.8, Math.abs(distance) / width));
  }

  function settle(direction, distance, width) {
    const card = cards[index];
    if (direction) showPreview(direction);
    const duration = direction ? 280 : 220;
    const target = direction ? -direction * (width + 72) : 0;
    const timing = { duration, easing: ease, fill: "forwards" };
    const back = preview?.animate(
      [
        { transform: preview.style.transform || previewPose(0) },
        { transform: previewPose(direction ? 1 : 0) }
      ],
      timing
    );
    const front = card.animate([{ transform: pose(distance) }, { transform: pose(target) }], timing);
    card.style.transform = "";
    settlement = { front, back };
    front.finished.then(() => {
      if (settlement?.front !== front) return;
      if (direction) index = wrap(index + direction);
      showStep();
      clearPreview();
      front.cancel();
      back?.cancel();
      settlement = null;
    }, () => {});
  }

  function turn(direction, animate, distance = 0, width = list.clientWidth) {
    if (!mobile.matches || settlement) return;
    if (!animate || !motion.matches) {
      clearPreview();
      index = wrap(index + direction);
      showStep();
      return;
    }
    settle(direction, distance, width);
  }

  function clearDrag() {
    cancelAnimationFrame(dragFrame);
    dragFrame = 0;
    deck.removeAttribute("data-dragging");
    drag = null;
  }

  list.addEventListener("dragstart", (event) => {
    if (mobile.matches) event.preventDefault();
  });

  list.addEventListener("pointerdown", (event) => {
    if (!mobile.matches || settlement || drag || !event.isPrimary || event.button !== 0 ||
        !event.target.closest("[data-active]")) return;
    drag = {
      id: event.pointerId, x: event.clientX, y: event.clientY, width: list.clientWidth,
      time: event.timeStamp, velocity: 0, started: false, distance: 0
    };
  });

  list.addEventListener("pointermove", (event) => {
    if (drag?.id !== event.pointerId) return;
    const distance = event.clientX - drag.x;
    const vertical = Math.abs(event.clientY - drag.y);
    if (!drag.started) {
      if (Math.max(Math.abs(distance), vertical) < 5) return;
      if (vertical > Math.abs(distance)) {
        clearDrag();
        return;
      }
      list.setPointerCapture(event.pointerId);
      drag.started = true;
      deck.setAttribute("data-dragging", "");
    }
    if (distance !== drag.distance) {
      drag.velocity = (distance - drag.distance) / Math.max(1, event.timeStamp - drag.time);
      drag.time = event.timeStamp;
    }
    drag.distance = distance;
    if (!motion.matches || dragFrame) return;
    dragFrame = requestAnimationFrame(() => {
      dragFrame = 0;
      renderDrag(drag.distance, drag.width);
    });
  });

  list.addEventListener("pointerleave", (event) => {
    if (drag?.id === event.pointerId && !drag.started) clearDrag();
  });

  function endDrag(event) {
    if (drag?.id !== event.pointerId) return;
    const { distance, time, started, velocity, width } = drag;
    clearDrag();
    if (!started) return;
    const threshold = Math.min(84, width * .24);
    const flick = Math.abs(distance) > 24 && event.timeStamp - time < 85 && Math.sign(distance) * velocity > .35;
    if (motion.matches) renderDrag(distance, width);
    if (event.type === "pointerup" && (Math.abs(distance) >= threshold || flick)) {
      turn(distance < 0 ? 1 : -1, true, distance, width);
      return;
    }
    if (motion.matches) settle(0, distance, width);
  }

  list.addEventListener("pointerup", endDrag);
  list.addEventListener("pointercancel", endDrag);
  list.addEventListener("lostpointercapture", (event) => {
    if (event.target === list) endDrag(event);
  });
  controls.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!drag) turn(Number(button.dataset.direction), event.detail > 0);
    });
  });
  mobile.addEventListener("change", () => {
    clearDrag();
    settlement?.front.cancel();
    settlement?.back?.cancel();
    settlement = null;
    clearPreview();
    cards[index].style.transform = "";
    showStep();
  });

  showStep();
}
