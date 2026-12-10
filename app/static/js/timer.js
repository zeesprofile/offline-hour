/* ==========================================================================
   Offline Hour — Timestamp-Anchored Offline Timer (Step 3 Frontend Preview)
   Persists active timer state in localStorage so page refreshes preserve time.
   In Step 8, this connects to SQLite endpoints (/api/sessions/...).
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const sample = window.OfflineHourSample;
  const ui = window.OfflineHourUI;
  if (!sample || !ui) return;

  const ACTIVE_TIMER_KEY = "offline_hour_active_timer_v1";
  const RING_CIRCUMFERENCE = 2 * Math.PI * 106; // r = 106

  const activitySelect = document.getElementById("timer-activity-select");
  const customWrap = document.getElementById("custom-activity-wrap");
  const customInput = document.getElementById("timer-custom-name");
  const customMinutesInput = document.getElementById("timer-custom-minutes");
  const presetBtns = document.querySelectorAll("[data-preset-minutes]");

  const clockEl = document.getElementById("timer-clock");
  const modeSubEl = document.getElementById("timer-mode-sub");
  const statusBadge = document.getElementById("timer-status-badge");
  const activeActivityLabel = document.getElementById("timer-active-label");
  const ringProgress = document.getElementById("timer-ring-progress");

  const startBtn = document.getElementById("btn-timer-start");
  const pauseBtn = document.getElementById("btn-timer-pause");
  const resumeBtn = document.getElementById("btn-timer-resume");
  const endBtn = document.getElementById("btn-timer-end");
  const discardBtn = document.getElementById("btn-timer-discard");

  const summaryDurationEl = document.getElementById("summary-duration");
  const summaryPausedEl = document.getElementById("summary-paused");
  const summaryActivityEl = document.getElementById("summary-activity");
  const summaryNotesInput = document.getElementById("summary-notes");
  const saveSummaryBtn = document.getElementById("btn-save-summary");

  let tickHandle = null;
  let selectedTargetMinutes = 25;
  let pendingSummary = null;

  // Setup ring stroke geometry
  if (ringProgress) {
    ringProgress.style.strokeDasharray = String(RING_CIRCUMFERENCE);
    ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE);
  }

  // Populate activity dropdown
  function populateActivities() {
    sample.ACTIVITIES.forEach((act) => {
      const opt = document.createElement("option");
      opt.value = String(act.id);
      opt.textContent = `${act.title} (~${act.estimatedMinutes}m)`;
      activitySelect.appendChild(opt);
    });
    const customOpt = document.createElement("option");
    customOpt.value = "custom";
    customOpt.textContent = "+ Custom / Free Offline Activity";
    activitySelect.appendChild(customOpt);

    // Check URL query parameter ?activityId=
    const params = new URLSearchParams(window.location.search);
    const paramId = params.get("activityId");
    if (paramId === "custom") {
      activitySelect.value = "custom";
      customWrap.hidden = false;
    } else if (paramId && sample.ACTIVITIES.some((a) => String(a.id) === paramId)) {
      activitySelect.value = paramId;
      const found = sample.ACTIVITIES.find((a) => String(a.id) === paramId);
      if (found) setTargetMinutes(found.estimatedMinutes);
    }
  }

  function loadTimerState() {
    try {
      const raw = localStorage.getItem(ACTIVE_TIMER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_err) {
      return null;
    }
  }

  function saveTimerState(state) {
    try {
      if (!state) {
        localStorage.removeItem(ACTIVE_TIMER_KEY);
      } else {
        localStorage.setItem(ACTIVE_TIMER_KEY, JSON.stringify(state));
      }
    } catch (_err) {
      // Ignore storage failures
    }
  }

  function setTargetMinutes(mins) {
    selectedTargetMinutes = Math.max(0, Number(mins) || 0);
    presetBtns.forEach((btn) => {
      const val = Number(btn.getAttribute("data-preset-minutes"));
      btn.classList.toggle("is-active", val === selectedTargetMinutes);
    });
    if (customMinutesInput) {
      customMinutesInput.value = selectedTargetMinutes > 0 ? String(selectedTargetMinutes) : "";
    }
    if (!loadTimerState()) {
      renderIdleDisplay();
    }
  }

  function getSelectedActivityDetails() {
    const val = activitySelect.value;
    if (val === "custom") {
      const name = (customInput.value || "").trim() || "Free Offline Focus";
      return { id: null, title: name, category: "productivity" };
    }
    const found = sample.ACTIVITIES.find((a) => String(a.id) === val) || sample.ACTIVITIES[0];
    return { id: found.id, title: found.title, category: found.category };
  }

  function computeElapsedSeconds(state) {
    if (!state) return 0;
    const now = Date.now();
    const referenceEnd = state.status === "paused" && state.pausedAtMs ? state.pausedAtMs : now;
    const activeMs = referenceEnd - state.startedAtMs - (state.pausedMs || 0);
    return Math.max(0, Math.floor(activeMs / 1000));
  }

  function updateRing(elapsedSeconds, targetMinutes) {
    if (!ringProgress) return;
    if (targetMinutes <= 0) {
      // Stopwatch mode: fill gently every 60 seconds cycle
      const cyclePct = (elapsedSeconds % 60) / 60;
      ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - cyclePct));
      return;
    }
    const targetSec = targetMinutes * 60;
    const ratio = Math.min(1, elapsedSeconds / targetSec);
    ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - ratio));
  }

  function renderIdleDisplay() {
    statusBadge.textContent = "Ready";
    statusBadge.className = "badge badge-neutral";
    const act = getSelectedActivityDetails();
    activeActivityLabel.textContent = act.title;

    if (selectedTargetMinutes > 0) {
      clockEl.textContent = ui.formatDurationClock(selectedTargetMinutes * 60);
      modeSubEl.textContent = `Countdown target: ${selectedTargetMinutes} min`;
    } else {
      clockEl.textContent = "00:00";
      modeSubEl.textContent = "Open stopwatch mode (no time limit)";
    }
    updateRing(0, selectedTargetMinutes);
    toggleControls("idle");
  }

  function toggleControls(status) {
    const running = status === "active";
    const paused = status === "paused";
    const idle = status === "idle";

    startBtn.hidden = !idle;
    pauseBtn.hidden = !running;
    resumeBtn.hidden = !paused;
    endBtn.hidden = idle;
    discardBtn.hidden = idle;

    activitySelect.disabled = !idle;
    if (customInput) customInput.disabled = !idle;
    if (customMinutesInput) customMinutesInput.disabled = !idle;
    presetBtns.forEach((b) => (b.disabled = !idle));
  }

  function renderTick() {
    const state = loadTimerState();
    if (!state) {
      stopTicker();
      renderIdleDisplay();
      return;
    }

    const elapsedSec = computeElapsedSeconds(state);
    activeActivityLabel.textContent = state.activityTitle;

    if (state.status === "paused") {
      statusBadge.textContent = "Paused";
      statusBadge.className = "badge badge-warning";
    } else {
      statusBadge.textContent = "Focusing Offline";
      statusBadge.className = "badge badge-success";
    }

    if (state.targetMinutes > 0) {
      const targetSec = state.targetMinutes * 60;
      const remaining = Math.max(0, targetSec - elapsedSec);
      clockEl.textContent = ui.formatDurationClock(remaining);
      modeSubEl.textContent =
        remaining === 0
          ? `Goal reached! Elapsed: ${ui.formatDurationClock(elapsedSec)}`
          : `Elapsed: ${ui.formatDurationClock(elapsedSec)} of ${state.targetMinutes}m`;
    } else {
      clockEl.textContent = ui.formatDurationClock(elapsedSec);
      modeSubEl.textContent = "Open stopwatch mode — click End & Save when finished";
    }

    updateRing(elapsedSec, state.targetMinutes);
    toggleControls(state.status);
  }

  function startTicker() {
    stopTicker();
    renderTick();
    tickHandle = setInterval(renderTick, 500);
  }

  function stopTicker() {
    if (tickHandle) {
      clearInterval(tickHandle);
      tickHandle = null;
    }
  }

  // Event Listeners
  activitySelect?.addEventListener("change", () => {
    const isCustom = activitySelect.value === "custom";
    customWrap.hidden = !isCustom;
    if (!isCustom) {
      const found = sample.ACTIVITIES.find((a) => String(a.id) === activitySelect.value);
      if (found) setTargetMinutes(found.estimatedMinutes);
    }
    if (!loadTimerState()) renderIdleDisplay();
  });

  customInput?.addEventListener("input", () => {
    if (!loadTimerState()) renderIdleDisplay();
  });

  presetBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      setTargetMinutes(Number(btn.getAttribute("data-preset-minutes")));
    });
  });

  customMinutesInput?.addEventListener("input", () => {
    const val = parseInt(customMinutesInput.value, 10);
    if (!Number.isNaN(val) && val >= 0) {
      selectedTargetMinutes = Math.min(480, val);
      presetBtns.forEach((btn) => btn.classList.remove("is-active"));
      if (!loadTimerState()) renderIdleDisplay();
    }
  });

  startBtn?.addEventListener("click", () => {
    const act = getSelectedActivityDetails();
    const state = {
      status: "active",
      activityId: act.id,
      activityTitle: act.title,
      category: act.category,
      targetMinutes: selectedTargetMinutes,
      startedAtMs: Date.now(),
      pausedAtMs: null,
      pausedMs: 0,
    };
    saveTimerState(state);
    startTicker();
    ui.showToast("Offline session started — put your phone away!");
  });

  pauseBtn?.addEventListener("click", () => {
    const state = loadTimerState();
    if (!state || state.status !== "active") return;
    state.status = "paused";
    state.pausedAtMs = Date.now();
    saveTimerState(state);
    renderTick();
    ui.showToast("Session paused.");
  });

  resumeBtn?.addEventListener("click", () => {
    const state = loadTimerState();
    if (!state || state.status !== "paused") return;
    const pauseDelta = Date.now() - (state.pausedAtMs || Date.now());
    state.pausedMs = (state.pausedMs || 0) + Math.max(0, pauseDelta);
    state.pausedAtMs = null;
    state.status = "active";
    saveTimerState(state);
    renderTick();
    ui.showToast("Session resumed.");
  });

  endBtn?.addEventListener("click", () => {
    const state = loadTimerState();
    if (!state) return;

    let totalPausedMs = state.pausedMs || 0;
    if (state.status === "paused" && state.pausedAtMs) {
      totalPausedMs += Math.max(0, Date.now() - state.pausedAtMs);
    }
    const elapsedSec = computeElapsedSeconds(state);
    const pausedSec = Math.round(totalPausedMs / 1000);

    pendingSummary = {
      state,
      elapsedSec,
      pausedSec,
    };

    summaryDurationEl.textContent = ui.formatDurationClock(elapsedSec);
    summaryPausedEl.textContent = `${pausedSec}s`;
    summaryActivityEl.textContent = state.activityTitle;
    summaryNotesInput.value = "";
    ui.openModal("timer-summary-modal");
  });

  saveSummaryBtn?.addEventListener("click", () => {
    if (!pendingSummary) return;
    const { state, elapsedSec, pausedSec } = pendingSummary;
    const endDate = new Date();
    const startDate = new Date(state.startedAtMs);
    const fmt = (d) =>
      d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    sample.addCompletedSession({
      id: Date.now(),
      date: endDate.toISOString().slice(0, 10),
      displayDate: "Today",
      timeRange: `${fmt(startDate)} - ${fmt(endDate)}`,
      activityId: state.activityId,
      activityTitle: state.activityTitle,
      category: state.category,
      durationSeconds: Math.max(1, elapsedSec),
      pausedSeconds: pausedSec,
      notes: (summaryNotesInput.value || "").trim() || "Completed an offline session.",
    });

    pendingSummary = null;
    saveTimerState(null);
    stopTicker();
    ui.closeModal("timer-summary-modal");
    renderIdleDisplay();
    ui.showToast("Session saved to sample History!");
  });

  discardBtn?.addEventListener("click", () => {
    saveTimerState(null);
    stopTicker();
    renderIdleDisplay();
    ui.showToast("Session discarded.");
  });

  // Boot
  populateActivities();
  const existing = loadTimerState();
  if (existing) {
    startTicker();
  } else {
    renderIdleDisplay();
  }
});
