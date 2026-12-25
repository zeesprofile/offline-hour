/* ==========================================================================
   Offline Hour — Dashboard Page Controller (Sample Data Preview)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  const ui = window.OfflineHourUI;
  if (!sample || !ui) return;

  function renderDashboard() {
    const state = sample.getState();
    const todaySessions = state.sessions.filter((s) => s.displayDate === "Today");
    const todaySeconds = todaySessions.reduce((acc, s) => acc + s.durationSeconds, 0);
    const todayMins = Math.round(todaySeconds / 60);
    const goalMins = state.user.dailyGoalMinutes || 60;
    const pct = Math.min(100, Math.round((todayMins / goalMins) * 100));

    const totalSeconds = state.sessions.reduce((acc, s) => acc + s.durationSeconds, 0);

    // The welcome name is rendered by Flask from the logged-in user (dashboard.html),
    // so it is intentionally NOT set from sample data here.
    document.getElementById("dash-today-date").textContent = new Date().toLocaleDateString(undefined, {
      weekday: "long",
      month: "long",
      day: "numeric",
    });

    document.getElementById("dash-today-mins").textContent = `${todayMins} / ${goalMins} min`;
    document.getElementById("dash-goal-pct").textContent = `${pct}% of daily goal`;
    document.getElementById("dash-goal-bar").style.width = `${pct}%`;

    document.getElementById("dash-current-streak").textContent = `${state.user.currentStreak} days`;
    document.getElementById("dash-longest-streak").textContent = `Best: ${state.user.longestStreak} days`;

    document.getElementById("dash-total-time").textContent = ui.formatDurationHuman(totalSeconds);
    document.getElementById("dash-total-sessions").textContent = `${state.sessions.length} completed sessions`;

    // Featured activity
    const featured =
      sample.ACTIVITIES.find((a) => a.id === state.user.todayFeaturedActivityId) || sample.ACTIVITIES[0];
    const featCat = sample.getCategoryMeta(featured.category);
    const featBadge = document.getElementById("dash-featured-cat");
    featBadge.textContent = featCat.name;
    featBadge.className = `badge ${featCat.badgeClass}`;
    document.getElementById("dash-featured-title").textContent = featured.title;
    document.getElementById("dash-featured-desc").textContent = featured.description;
    document.getElementById("dash-featured-time").textContent = `~${featured.estimatedMinutes} min`;
    document.getElementById("dash-featured-start").href = `/timer?activityId=${featured.id}`;

    // Daily challenge card
    const ch = state.dailyChallenge;
    const chStatus = document.getElementById("dash-challenge-status");
    const chBtn = document.getElementById("dash-challenge-btn");
    document.getElementById("dash-challenge-title").textContent = ch.title;
    document.getElementById("dash-challenge-desc").textContent = ch.description;

    if (ch.completedToday) {
      chStatus.textContent = "Completed";
      chStatus.className = "badge badge-success";
      chBtn.textContent = "Mark as Pending";
      chBtn.className = "btn btn-secondary btn-sm";
    } else {
      chStatus.textContent = "Pending";
      chStatus.className = "badge badge-warning";
      chBtn.textContent = "Mark Challenge Complete";
      chBtn.className = "btn btn-primary btn-sm";
    }

    // Recent sessions preview (top 3)
    const recentList = document.getElementById("dash-recent-list");
    recentList.innerHTML = "";
    state.sessions.slice(0, 3).forEach((sess) => {
      const cat = sample.getCategoryMeta(sess.category);
      const row = document.createElement("div");
      row.className = "challenge-row";

      const left = document.createElement("div");
      const title = document.createElement("div");
      title.className = "font-semibold";
      title.textContent = sess.activityTitle;

      const meta = document.createElement("div");
      meta.className = "text-xs text-muted";
      meta.textContent = `${sess.displayDate} · ${sess.timeRange}`;
      left.append(title, meta);

      const right = document.createElement("div");
      right.style.display = "flex";
      right.style.alignItems = "center";
      right.style.gap = "0.5rem";

      const badge = document.createElement("span");
      badge.className = `badge ${cat.badgeClass}`;
      badge.textContent = cat.name;

      const dur = document.createElement("span");
      dur.className = "badge badge-neutral tabular-nums";
      dur.textContent = ui.formatDurationHuman(sess.durationSeconds);

      right.append(badge, dur);
      row.append(left, right);
      recentList.appendChild(row);
    });
  }

  document.getElementById("dash-challenge-btn")?.addEventListener("click", () => {
    const nextState = sample.toggleTodayChallenge();
    renderDashboard();
    ui.showToast(
      nextState.dailyChallenge.completedToday
        ? "Daily Challenge marked complete!"
        : "Daily Challenge reverted to pending."
    );
  });

  renderDashboard();
});