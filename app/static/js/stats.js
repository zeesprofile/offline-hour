/* ==========================================================================
   Offline Hour — Progress Statistics & Visualization (Pure HTML/CSS/JS)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  const ui = window.OfflineHourUI;
  if (!sample || !ui) return;

  const state = sample.getState();
  const sessions = state.sessions;

  const totalSec = sessions.reduce((acc, s) => acc + s.durationSeconds, 0);
  const avgSec = sessions.length ? Math.round(totalSec / sessions.length) : 0;
  const completedChallenges = state.challengeHistory.filter((c) => c.completed).length;

  document.getElementById("stats-total-hours").textContent = ui.formatDurationHuman(totalSec);
  document.getElementById("stats-total-sessions").textContent = String(sessions.length);
  document.getElementById("stats-avg-session").textContent = ui.formatDurationHuman(avgSec);
  document.getElementById("stats-current-streak").textContent = `${state.user.currentStreak} days`;
  document.getElementById("stats-longest-streak").textContent = `${state.user.longestStreak} days`;
  document.getElementById("stats-challenges-done").textContent = `${completedChallenges} completed`;

  // 7-day Streak Calendar Strip
  const streakStrip = document.getElementById("streak-week-strip");
  streakStrip.innerHTML = "";
  state.weeklyTrend.forEach((d) => {
    const box = document.createElement("div");
    box.className = "streak-day-box";

    const dayLabel = document.createElement("span");
    dayLabel.className = "text-muted font-semibold";
    dayLabel.textContent = d.day;

    const dot = document.createElement("span");
    dot.className = `streak-dot ${d.active ? "is-complete" : ""}`;
    dot.textContent = d.active ? "✓" : "–";
    dot.title = d.active ? `${d.minutes} minutes offline` : "No qualifying session";

    const mins = document.createElement("span");
    mins.className = "text-xs text-muted tabular-nums";
    mins.textContent = `${d.minutes}m`;

    box.append(dayLabel, dot, mins);
    streakStrip.appendChild(box);
  });

  // 7-day Weekly Bar Chart
  const barChart = document.getElementById("weekly-bar-chart");
  barChart.innerHTML = "";
  const maxMins = Math.max(60, ...state.weeklyTrend.map((d) => d.minutes));
  const weeklyTotalMins = state.weeklyTrend.reduce((acc, d) => acc + d.minutes, 0);
  document.getElementById("stats-weekly-total").textContent = `${weeklyTotalMins} min this week`;

  state.weeklyTrend.forEach((d) => {
    const col = document.createElement("div");
    col.className = "bar-col";

    const val = document.createElement("span");
    val.className = "bar-col__value tabular-nums";
    val.textContent = `${d.minutes}m`;

    const fill = document.createElement("div");
    fill.className = "bar-col__fill";
    const pct = Math.max(4, Math.round((d.minutes / maxMins) * 100));
    fill.style.height = d.minutes === 0 ? "4px" : `${pct}%`;
    if (d.minutes === 0) fill.style.backgroundColor = "#D8D2C5";
    fill.title = `${d.day}: ${d.minutes} minutes`;

    const label = document.createElement("span");
    label.className = "bar-col__label";
    label.textContent = d.day;

    col.append(val, fill, label);
    barChart.appendChild(col);
  });

  // Category Breakdown
  const catWrap = document.getElementById("category-breakdown");
  catWrap.innerHTML = "";

  const totalsByCat = {};
  sample.CATEGORIES.forEach((c) => {
    totalsByCat[c.slug] = { meta: c, seconds: 0, count: 0 };
  });

  sessions.forEach((s) => {
    if (!totalsByCat[s.category]) {
      totalsByCat[s.category] = { meta: sample.getCategoryMeta(s.category), seconds: 0, count: 0 };
    }
    totalsByCat[s.category].seconds += s.durationSeconds;
    totalsByCat[s.category].count += 1;
  });

  const sortedCats = Object.values(totalsByCat).sort((a, b) => b.seconds - a.seconds);
  const topSeconds = Math.max(1, sortedCats[0]?.seconds || 1);

  sortedCats.forEach((entry) => {
    const row = document.createElement("div");
    row.className = "category-bar-row";

    const top = document.createElement("div");
    top.className = "category-bar-row__top";

    const left = document.createElement("span");
    const badge = document.createElement("span");
    badge.className = `badge ${entry.meta.badgeClass}`;
    badge.textContent = entry.meta.name;
    left.appendChild(badge);

    const right = document.createElement("span");
    right.className = "text-xs text-muted font-semibold tabular-nums";
    right.textContent = `${ui.formatDurationHuman(entry.seconds)} · ${entry.count} ${
      entry.count === 1 ? "session" : "sessions"
    }`;

    top.append(left, right);

    const track = document.createElement("div");
    track.className = "progress-track";
    const fill = document.createElement("div");
    fill.className = "progress-fill";
    fill.style.width = `${Math.round((entry.seconds / topSeconds) * 100)}%`;
    track.appendChild(fill);

    row.append(top, track);
    catWrap.appendChild(row);
  });
});
