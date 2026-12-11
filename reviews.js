const reviews = document.querySelector(".review-carousel");
const reviewTrack = document.getElementById("review-track");
const reviewPagination = reviews.querySelector(".review-pagination");
const reviewCounter = reviews.querySelector(".review-counter");
const reviewCards = [...reviewTrack.querySelectorAll(".review-card")];
const reviewDialog = document.getElementById("review-dialog");
const compactReviews = matchMedia("(max-width: 690px)");
const reduceReviewMotion = matchMedia("(prefers-reduced-motion: reduce)");
const rotationButton = reviews.querySelector(".review-rotation");
let reviewPageStarts = [];
let reviewTimer;
let carouselVisible = false;
let rotationPaused = false;
reviewDialog.querySelector(".review-original").href = reviews.querySelector(".review-rating").href;

function currentReviewPage() {
  const maxScroll = reviewTrack.scrollWidth - reviewTrack.clientWidth;
  const closest = reviewPageStarts.reduce((best, card, index) => {
    const distance = Math.abs(Math.min(card.offsetLeft, maxScroll) - reviewTrack.scrollLeft);
    return distance < best.distance ? { index, distance } : best;
  }, { index: 0, distance: Infinity });
  return closest.index;
}

function showReviewPage(index) {
  const count = reviewPageStarts.length;
  const page = (index + count) % count;
  reviewTrack.scrollTo({
    left: reviewPageStarts[page].offsetLeft,
    behavior: reduceReviewMotion.matches ? "instant" : "smooth"
  });
}

function updateReviewPagination() {
  const active = currentReviewPage();
  reviewCounter.textContent = `${active + 1} / ${reviewPageStarts.length}`;
  Array.from(reviewPagination.children).forEach((dot, index) => {
    dot.setAttribute("aria-current", String(index === active));
  });
}

function buildReviewPagination() {
  const pageSize = compactReviews.matches ? 1 : 2;
  reviewPageStarts = reviewCards.filter((_, index) => index % pageSize === 0);
  const dots = compactReviews.matches ? [] : reviewPageStarts.map((_, index) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.setAttribute("aria-label", "Страница отзывов " + (index + 1));
    dot.setAttribute("aria-controls", reviewTrack.id);
    dot.addEventListener("click", () => showReviewPage(index));
    return dot;
  });
  reviewPagination.replaceChildren(...dots);
  updateReviewPagination();
}

function scheduleReviewRotation() {
  clearTimeout(reviewTimer);
  if (!carouselVisible || rotationPaused || compactReviews.matches || reduceReviewMotion.matches || document.hidden ||
      reviewDialog.open || reviews.matches(":hover, :focus-within") || reviewPageStarts.length < 2) return;
  reviewTimer = setTimeout(() => {
    showReviewPage(currentReviewPage() + 1);
    scheduleReviewRotation();
  }, 5000);
}

function updateReviewRotationControl() {
  rotationButton.hidden = compactReviews.matches || reduceReviewMotion.matches;
  rotationButton.toggleAttribute("data-paused", rotationPaused);
  rotationButton.setAttribute("aria-label", rotationPaused ? "Запустить автопрокрутку" : "Приостановить автопрокрутку");
  scheduleReviewRotation();
}

const reviewObserver = new ResizeObserver((entries) => {
  entries.forEach(({ target }) => {
    const more = target.closest(".review-card").querySelector("button");
    more.hidden = target.scrollHeight <= target.clientHeight + 1;
  });
});

reviews.classList.add("is-ready");
reviewCards.forEach((card) => {
  const quote = card.querySelector("blockquote");
  reviewObserver.observe(quote);
  card.querySelector("button").addEventListener("click", () => {
    reviewDialog.querySelector("h2").textContent = card.querySelector("h3").textContent;
    reviewDialog.querySelector(".review-source").replaceChildren(
      ...[...card.querySelector(".review-source").children].map((item) => item.cloneNode(true))
    );
    reviewDialog.querySelector("blockquote").textContent = quote.textContent;
    reviewDialog.showModal();
  });
});

reviewTrack.addEventListener("scroll", updateReviewPagination, { passive: true });
reviews.querySelector(".review-arrow--prev").addEventListener("click", () => showReviewPage(currentReviewPage() - 1));
reviews.querySelector(".review-arrow--next").addEventListener("click", () => showReviewPage(currentReviewPage() + 1));
rotationButton.addEventListener("click", () => {
  rotationPaused = !rotationPaused;
  updateReviewRotationControl();
});
["pointerenter", "pointerleave", "focusin"].forEach((event) => {
  reviews.addEventListener(event, scheduleReviewRotation);
});
reviews.addEventListener("focusout", () => queueMicrotask(scheduleReviewRotation));
reviewDialog.addEventListener("close", scheduleReviewRotation);
document.addEventListener("visibilitychange", scheduleReviewRotation);
compactReviews.addEventListener("change", () => {
  buildReviewPagination();
  updateReviewRotationControl();
});
reduceReviewMotion.addEventListener("change", updateReviewRotationControl);
buildReviewPagination();
updateReviewRotationControl();
new IntersectionObserver(([entry]) => {
  carouselVisible = entry.isIntersecting;
  scheduleReviewRotation();
}).observe(reviewTrack);
