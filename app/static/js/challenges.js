/* ==========================================================================
   Offline Hour — Daily Challenges Controller (Sample Data Preview)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  const ui = window.OfflineHourUI;
  if (!sample || !ui) return;

  function renderChallenges() {
    const state = sample.getState();
    const ch = state.dailyChallenge;
    const cat = sample.getCategoryMeta(ch.category);

    document.getElementById("challenge-title").textContent = ch.title;
    document.getElementById("challenge-desc").textContent = ch.description;
    document.getElementById("challenge-time").textContent = `~${ch.suggestedMinutes} min`;

    const catBadge = document.getElementById("challenge-category");
    catBadge.textContent = cat.name;
    catBadge.className = `badge ${cat.badgeClass}`;

    const statusBadge = document.getElementById("challenge-status-badge");
    const toggleBtn = document.getElementById("challenge-toggle-btn");

    if (ch.completedToday) {
      statusBadge.textContent = "Completed Today";
      statusBadge.className = "badge badge-success";
      toggleBtn.textContent = "Undo Completion";
      toggleBtn.className = "btn btn-secondary";
    } else {
      statusBadge.textContent = "Pending";
      statusBadge.className = "badge badge-warning";
      toggleBtn.textContent = "Mark Challenge Complete";
      toggleBtn.className = "btn btn-primary";
    }

    // History log
    const completedCount = state.challengeHistory.filter((c) => c.completed).length;
    document.getElementById("challenge-completed-count").textContent = `${completedCount} of ${state.challengeHistory.length} days`;

    const listEl = document.getElementById("challenge-history-list");
    listEl.innerHTML = "";

    state.challengeHistory.forEach((item) => {
      const cMeta = sample.getCategoryMeta(item.category);
      const row = document.createElement("div");
      row.className = "challenge-row";

      const left = document.createElement("div");
      const title = document.createElement("div");
      title.className = "font-semibold";
      title.textContent = item.title;

      const sub = document.createElement("div");
      sub.className = "text-xs text-muted";
      sub.textContent = item.dateLabel;

      left.append(title, sub);

      const right = document.createElement("div");
      right.style.display = "flex";
      right.style.alignItems = "center";
      right.style.gap = "0.5rem";

      const cBadge = document.createElement("span");
      cBadge.className = `badge ${cMeta.badgeClass}`;
      cBadge.textContent = cMeta.name;

      const status = document.createElement("span");
      status.className = `badge ${item.completed ? "badge-success" : "badge-neutral"}`;
      status.textContent = item.completed ? "Completed" : item.isToday ? "Pending" : "Missed";

      right.append(cBadge, status);
      row.append(left, right);
      listEl.appendChild(row);
    });
  }

  document.getElementById("challenge-toggle-btn")?.addEventListener("click", () => {
    const nextState = sample.toggleTodayChallenge();
    renderChallenges();
    ui.showToast(
      nextState.dailyChallenge.completedToday
        ? "Great job! Today's Daily Challenge is complete."
        : "Challenge status reset to pending."
    );
  });

  renderChallenges();
});
