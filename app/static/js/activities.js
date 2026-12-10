/* ==========================================================================
   Offline Hour — Activity Library Filtering & Selection (Sample Data)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  if (!sample) return;

  const gridEl = document.getElementById("activities-grid");
  const countEl = document.getElementById("activities-count");
  const emptyEl = document.getElementById("activities-empty");
  const searchInput = document.getElementById("activity-search");
  const durationSelect = document.getElementById("activity-duration-filter");
  const pillContainer = document.getElementById("category-pills");

  let activeCategory = "all";

  function renderPills() {
    pillContainer.innerHTML = "";
    const allBtn = document.createElement("button");
    allBtn.type = "button";
    allBtn.className = `filter-pill ${activeCategory === "all" ? "is-active" : ""}`;
    allBtn.textContent = "All Categories";
    allBtn.addEventListener("click", () => {
      activeCategory = "all";
      renderPills();
      renderActivities();
    });
    pillContainer.appendChild(allBtn);

    sample.CATEGORIES.forEach((cat) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `filter-pill ${activeCategory === cat.slug ? "is-active" : ""}`;
      btn.textContent = cat.name;
      btn.addEventListener("click", () => {
        activeCategory = cat.slug;
        renderPills();
        renderActivities();
      });
      pillContainer.appendChild(btn);
    });
  }

  function renderActivities() {
    const query = (searchInput.value || "").trim().toLowerCase();
    const maxDur = durationSelect.value;

    const filtered = sample.ACTIVITIES.filter((act) => {
      if (activeCategory !== "all" && act.category !== activeCategory) return false;
      if (query) {
        const hay = `${act.title} ${act.description}`.toLowerCase();
        if (!hay.includes(query)) return false;
      }
      if (maxDur === "short" && act.estimatedMinutes > 15) return false;
      if (maxDur === "medium" && (act.estimatedMinutes < 20 || act.estimatedMinutes > 30)) return false;
      if (maxDur === "long" && act.estimatedMinutes < 35) return false;
      return true;
    });

    countEl.textContent = `Showing ${filtered.length} of ${sample.ACTIVITIES.length} activities`;
    gridEl.innerHTML = "";

    if (filtered.length === 0) {
      emptyEl.hidden = false;
      return;
    }

    emptyEl.hidden = true;
    filtered.forEach((act) => {
      const cat = sample.getCategoryMeta(act.category);

      const card = document.createElement("article");
      card.className = "card activity-card";

      const top = document.createElement("div");
      top.className = "stack-sm";

      const meta = document.createElement("div");
      meta.className = "activity-card__meta";

      const badge = document.createElement("span");
      badge.className = `badge ${cat.badgeClass}`;
      badge.textContent = cat.name;

      const est = document.createElement("span");
      est.className = "text-xs font-semibold text-muted";
      est.textContent = `~${act.estimatedMinutes} min`;

      meta.append(badge, est);

      const title = document.createElement("h3");
      title.textContent = act.title;

      const desc = document.createElement("p");
      desc.className = "text-sm";
      desc.textContent = act.description;

      top.append(meta, title, desc);

      const footer = document.createElement("div");
      footer.className = "activity-card__footer";

      const startLink = document.createElement("a");
      startLink.className = "btn btn-primary btn-sm btn-block";
      startLink.href = `timer.html?activityId=${act.id}`;
      startLink.textContent = "Select & Start Timer";

      footer.appendChild(startLink);
      card.append(top, footer);
      gridEl.appendChild(card);
    });
  }

  searchInput?.addEventListener("input", renderActivities);
  durationSelect?.addEventListener("change", renderActivities);
  document.getElementById("reset-activity-filters")?.addEventListener("click", () => {
    activeCategory = "all";
    searchInput.value = "";
    durationSelect.value = "all";
    renderPills();
    renderActivities();
  });

  renderPills();
  renderActivities();
});
