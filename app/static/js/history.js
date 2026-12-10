/* ==========================================================================
   Offline Hour — Session History Controller (Sample Data Preview)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  const ui = window.OfflineHourUI;
  if (!sample || !ui) return;

  const catSelect = document.getElementById("history-category-filter");
  const searchInput = document.getElementById("history-search");
  const tbody = document.getElementById("history-table-body");
  const emptyEl = document.getElementById("history-empty");
  const countEl = document.getElementById("history-summary-count");
  const totalTimeEl = document.getElementById("history-summary-time");

  // Populate category options
  sample.CATEGORIES.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c.slug;
    opt.textContent = c.name;
    catSelect.appendChild(opt);
  });

  function openSessionDetail(sess) {
    const cat = sample.getCategoryMeta(sess.category);
    document.getElementById("detail-activity-title").textContent = sess.activityTitle;
    const catEl = document.getElementById("detail-category");
    catEl.textContent = cat.name;
    catEl.className = `badge ${cat.badgeClass}`;
    document.getElementById("detail-date").textContent = `${sess.displayDate} (${sess.date})`;
    document.getElementById("detail-time-range").textContent = sess.timeRange;
    document.getElementById("detail-duration").textContent = ui.formatDurationClock(sess.durationSeconds);
    document.getElementById("detail-paused").textContent = `${sess.pausedSeconds || 0}s`;
    document.getElementById("detail-notes").textContent = sess.notes || "No reflection notes saved.";
    ui.openModal("session-detail-modal");
  }

  function renderHistory() {
    const state = sample.getState();
    const catFilter = catSelect.value;
    const query = (searchInput.value || "").trim().toLowerCase();

    const filtered = state.sessions.filter((s) => {
      if (catFilter !== "all" && s.category !== catFilter) return false;
      if (query) {
        const hay = `${s.activityTitle} ${s.notes || ""}`.toLowerCase();
        if (!hay.includes(query)) return false;
      }
      return true;
    });

    const totalSec = filtered.reduce((acc, s) => acc + s.durationSeconds, 0);
    countEl.textContent = `${filtered.length} sessions`;
    totalTimeEl.textContent = ui.formatDurationHuman(totalSec);

    const tableWrap = tbody.closest(".table-wrap");
    tbody.innerHTML = "";
    if (filtered.length === 0) {
      if (tableWrap) tableWrap.hidden = true;
      emptyEl.hidden = false;
      return;
    }

    if (tableWrap) tableWrap.hidden = false;
    emptyEl.hidden = true;
    filtered.forEach((sess) => {
      const cat = sample.getCategoryMeta(sess.category);
      const tr = document.createElement("tr");

      const tdDate = document.createElement("td");
      const dateMain = document.createElement("div");
      dateMain.className = "font-semibold";
      dateMain.textContent = sess.displayDate;
      const dateSub = document.createElement("div");
      dateSub.className = "text-xs text-muted";
      dateSub.textContent = sess.timeRange;
      tdDate.append(dateMain, dateSub);

      const tdAct = document.createElement("td");
      tdAct.textContent = sess.activityTitle;

      const tdCat = document.createElement("td");
      const catBadge = document.createElement("span");
      catBadge.className = `badge ${cat.badgeClass}`;
      catBadge.textContent = cat.name;
      tdCat.appendChild(catBadge);

      const tdDur = document.createElement("td");
      tdDur.className = "tabular-nums font-semibold";
      tdDur.textContent = ui.formatDurationHuman(sess.durationSeconds);

      const tdStatus = document.createElement("td");
      const statusBadge = document.createElement("span");
      statusBadge.className = "badge badge-success";
      statusBadge.textContent = "Completed";
      tdStatus.appendChild(statusBadge);

      const tdAction = document.createElement("td");
      const detailBtn = document.createElement("button");
      detailBtn.type = "button";
      detailBtn.className = "btn btn-outline btn-sm";
      detailBtn.textContent = "Details";
      detailBtn.addEventListener("click", () => openSessionDetail(sess));
      tdAction.appendChild(detailBtn);

      tr.append(tdDate, tdAct, tdCat, tdDur, tdStatus, tdAction);
      tbody.appendChild(tr);
    });
  }

  catSelect?.addEventListener("change", renderHistory);
  searchInput?.addEventListener("input", renderHistory);
  renderHistory();
});
