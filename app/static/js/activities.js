/* ==========================================================================
   Offline Hour — Database Activity Library Filtering
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const gridEl = document.getElementById("activities-grid");
  const countEl = document.getElementById("activities-count");
  const emptyEl = document.getElementById("activities-empty");
  const searchInput = document.getElementById("activity-search");
  const durationSelect = document.getElementById("activity-duration-filter");
  const filterForm = document.getElementById("activity-filter-form");

  if (
    !gridEl ||
    !countEl ||
    !emptyEl ||
    !searchInput ||
    !durationSelect ||
    !filterForm
  ) {
    return;
  }

  const cards = Array.from(
    gridEl.querySelectorAll(".activity-card")
  );

  let searchTimeout;

  function renderActivities() {
    const duration = durationSelect.value;
    let visibleCount = 0;

    cards.forEach((card) => {
      const minutes = Number(card.dataset.duration);
      let visible = true;

      if (duration === "short" && minutes > 15) {
        visible = false;
      }

      if (
        duration === "medium" &&
        (minutes < 20 || minutes > 30)
      ) {
        visible = false;
      }

      if (duration === "long" && minutes < 35) {
        visible = false;
      }

      card.hidden = !visible;

      if (visible) {
        visibleCount++;
      }
    });

    countEl.textContent =
      `Showing ${visibleCount} of ${cards.length} activities`;

    emptyEl.hidden = visibleCount !== 0;
  }

  // Search is handled by the database through the Flask route.
  // A short delay prevents a page reload after every keystroke.
  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimeout);

    searchTimeout = setTimeout(() => {
      filterForm.requestSubmit();
    }, 400);
  });

  // Duration filtering stays in the browser.
  durationSelect.addEventListener("change", renderActivities);

  // After a search reload, put the cursor back at the end of the search box
  // so the user can keep typing.
  if (new URLSearchParams(window.location.search).has("search")) {
    searchInput.focus();
    const end = searchInput.value.length;
    searchInput.setSelectionRange(end, end);
  }

  renderActivities();
});