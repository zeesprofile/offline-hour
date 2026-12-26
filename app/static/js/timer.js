/* ==========================================================================
   Offline Hour — Offline Timer (Step 8: database-backed)
   The server owns the session and the clock. This script only shows it.
   Every change is sent to /api/sessions/... and the screen updates only
   after the server confirms.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const ui = window.OfflineHourUI;
  const appEl = document.getElementById("timer-app");
  if (!ui || !appEl) return;

  const csrfToken = appEl.dataset.csrfToken || "";
  const preselected = appEl.dataset.preselected || "";
  const RING_CIRCUMFERENCE = 2 * Math.PI * 106; // r = 106
  const MAX_NOTES_LENGTH = 1000;
  const SUMMARY_MODAL_ID = "timer-summary-modal";

  // The old preview stored a timer in the browser. Remove that leftover.
  try {
    localStorage.removeItem("offline_hour_active_timer_v1");
  } catch (_err) {
    // Ignore storage problems
  }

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

  const summaryModalEl = document.getElementById(SUMMARY_MODAL_ID);
  const summaryDurationEl = document.getElementById("summary-duration");
  const summaryPausedEl = document.getElementById("summary-paused");
  const summaryActivityEl = document.getElementById("summary-activity");
  const summaryNotesInput = document.getElementById("summary-notes");
  const saveSummaryBtn = document.getElementById("btn-save-summary");

  const controlButtons = [startBtn, pauseBtn, resumeBtn, endBtn, discardBtn, saveSummaryBtn];

  let currentSession = null; // the open session as the SERVER last described it
  let syncedAtMs = 0; // when this browser received that description
  let selectedTargetMinutes = 25;
  let tickHandle = null;
  let busy = false;

  if (summaryNotesInput) summaryNotesInput.maxLength = MAX_NOTES_LENGTH;

  // Setup ring stroke geometry
  if (ringProgress) {
    ringProgress.style.strokeDasharray = String(RING_CIRCUMFERENCE);
    ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE);
  }

  /* ----------------------------- API helper ----------------------------- */

  async function api(method, url, body) {
    const options = {
      method,
      credentials: "same-origin",
      cache: "no-store",
      headers: { Accept: "application/json", "X-CSRFToken": csrfToken },
    };
    if (body !== undefined) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }

    let response;
    try {
      response = await fetch(url, options);
    } catch (_err) {
      const networkError = new Error("Could not reach the server. Check your connection.");
      networkError.httpStatus = 0;
      throw networkError;
    }

    let data = null;
    try {
      data = await response.json();
    } catch (_err) {
      data = null;
    }

    if (!response.ok || !data || data.status !== "ok") {
      const error = new Error((data && data.message) || `Request failed (${response.status}).`);
      error.httpStatus = response.status;
      error.payload = data;
      throw error;
    }
    return data;
  }

  function handleError(err, fallback) {
    if (err.httpStatus === 401) {
      window.location.href = "/login";
      return;
    }
    ui.showToast(err.message || fallback || "Something went wrong.");
  }

  /* --------------------------- busy / double click ---------------------- */

  function setBusy(flag) {
    busy = flag;
    controlButtons.forEach((btn) => {
      if (btn) btn.disabled = flag;
    });
  }

  async function runAction(action) {
    if (busy) return;
    setBusy(true);
    try {
      await action();
    } finally {
      setBusy(false);
    }
  }

  /* --------------------------- time from the server --------------------- */

  function currentElapsed() {
    if (!currentSession) return 0;
    let seconds = currentSession.elapsed_seconds;
    if (currentSession.status === "active") seconds += (Date.now() - syncedAtMs) / 1000;
    return Math.max(0, Math.floor(seconds));
  }

  function currentPaused() {
    if (!currentSession) return 0;
    let seconds = currentSession.total_paused_seconds;
    if (currentSession.status === "paused") seconds += (Date.now() - syncedAtMs) / 1000;
    return Math.max(0, Math.floor(seconds));
  }

  function localDateString() {
    const d = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  }

  /* ------------------------------ setup inputs -------------------------- */

  function highlightPreset() {
    presetBtns.forEach((btn) => {
      const val = Number(btn.getAttribute("data-preset-minutes"));
      btn.classList.toggle("is-active", val === selectedTargetMinutes);
    });
  }

  function setTargetMinutes(mins) {
    selectedTargetMinutes = Math.min(480, Math.max(0, Math.floor(Number(mins) || 0)));
    highlightPreset();
    if (customMinutesInput) {
      customMinutesInput.value = selectedTargetMinutes > 0 ? String(selectedTargetMinutes) : "";
    }
    if (!currentSession) renderIdleDisplay();
  }

  function selectedOption() {
    return activitySelect.options[activitySelect.selectedIndex] || null;
  }

  function selectedActivityTitle() {
    if (activitySelect.value === "custom") {
      return (customInput.value || "").trim() || "Free Offline Focus";
    }
    const opt = selectedOption();
    return opt ? opt.dataset.title || opt.textContent : "Offline activity";
  }

  function buildStartPayload() {
    const payload = {
      target_minutes: selectedTargetMinutes,
      session_date: localDateString(),
    };
    if (activitySelect.value === "custom") {
      payload.activity_id = null;
      payload.custom_activity_name = (customInput.value || "").trim();
    } else {
      payload.activity_id = Number(activitySelect.value);
    }
    return payload;
  }

  // Make the setup panel match a session restored from the server.
  function syncInputsToSession(session) {
    const hasOption =
      session.activity_id !== null &&
      Array.from(activitySelect.options).some((o) => o.value === String(session.activity_id));
    if (hasOption) {
      activitySelect.value = String(session.activity_id);
      customWrap.hidden = true;
    } else {
      activitySelect.value = "custom";
      customWrap.hidden = false;
      customInput.value = session.title;
    }
    selectedTargetMinutes = session.target_minutes;
    highlightPreset();
    if (customMinutesInput) {
      customMinutesInput.value = selectedTargetMinutes > 0 ? String(selectedTargetMinutes) : "";
    }
  }

  /* ------------------------------- display ------------------------------ */

  function updateRing(elapsedSeconds, targetMinutes) {
    if (!ringProgress) return;
    if (targetMinutes <= 0) {
      // Stopwatch mode: fill gently every 60 seconds cycle
      const cyclePct = (elapsedSeconds % 60) / 60;
      ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - cyclePct));
      return;
    }
    const ratio = Math.min(1, elapsedSeconds / (targetMinutes * 60));
    ringProgress.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - ratio));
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

  function renderIdleDisplay() {
    statusBadge.textContent = "Ready";
    statusBadge.className = "badge badge-neutral";
    activeActivityLabel.textContent = selectedActivityTitle();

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

  function updateSummary() {
    summaryDurationEl.textContent = ui.formatDurationClock(currentElapsed());
    summaryPausedEl.textContent = `${currentPaused()}s`;
  }

  function renderTick() {
    if (!currentSession) {
      stopTicker();
      renderIdleDisplay();
      return;
    }

    const session = currentSession;
    const elapsedSec = currentElapsed();
    activeActivityLabel.textContent = session.title;

    if (session.status === "paused") {
      statusBadge.textContent = "Paused";
      statusBadge.className = "badge badge-warning";
    } else {
      statusBadge.textContent = "Focusing Offline";
      statusBadge.className = "badge badge-success";
    }

    if (session.target_minutes > 0) {
      const remaining = Math.max(0, session.target_minutes * 60 - elapsedSec);
      clockEl.textContent = ui.formatDurationClock(remaining);
      modeSubEl.textContent =
        remaining === 0
          ? `Goal reached! Elapsed: ${ui.formatDurationClock(elapsedSec)}`
          : `Elapsed: ${ui.formatDurationClock(elapsedSec)} of ${session.target_minutes}m`;
    } else {
      clockEl.textContent = ui.formatDurationClock(elapsedSec);
      modeSubEl.textContent = "Open stopwatch mode — click End & Save when finished";
    }

    updateRing(elapsedSec, session.target_minutes);
    toggleControls(session.status);

    if (summaryModalEl && summaryModalEl.classList.contains("is-open")) updateSummary();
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

  /* --------------------------- session state ---------------------------- */

  function applySession(session) {
    currentSession = session;
    syncedAtMs = Date.now();
    syncInputsToSession(session);
    startTicker();
  }

  function clearSession() {
    currentSession = null;
    stopTicker();
    ui.closeModal(SUMMARY_MODAL_ID);
    renderIdleDisplay();
  }

  async function restoreFromServer() {
    try {
      const data = await api("GET", "/api/sessions/current");
      if (data.session) {
        applySession(data.session);
      } else {
        clearSession();
      }
    } catch (err) {
      handleError(err, "Could not load your current session.");
    }
  }

  // Send a pause/resume/complete/cancel request for the current session.
  async function sessionAction(path, body, onSuccess) {
    try {
      const data = await api("POST", `/api/sessions/${currentSession.id}/${path}`, body);
      onSuccess(data);
    } catch (err) {
      handleError(err);
      // The session is gone or in a different state (for example, changed in
      // another tab). Ask the server what is true now.
      if (err.httpStatus === 404 || err.httpStatus === 409) await restoreFromServer();
    }
  }

  /* ------------------------------ listeners ----------------------------- */

  activitySelect.addEventListener("change", () => {
    const isCustom = activitySelect.value === "custom";
    customWrap.hidden = !isCustom;
    if (!isCustom) {
      const opt = selectedOption();
      if (opt && opt.dataset.minutes) setTargetMinutes(Number(opt.dataset.minutes));
    }
    if (!currentSession) renderIdleDisplay();
  });

  customInput.addEventListener("input", () => {
    if (!currentSession) renderIdleDisplay();
  });

  presetBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      setTargetMinutes(Number(btn.getAttribute("data-preset-minutes")));
    });
  });

  customMinutesInput.addEventListener("input", () => {
    const val = parseInt(customMinutesInput.value, 10);
    if (!Number.isNaN(val) && val >= 0) {
      selectedTargetMinutes = Math.min(480, val);
      presetBtns.forEach((btn) => btn.classList.remove("is-active"));
      if (!currentSession) renderIdleDisplay();
    }
  });

  startBtn.addEventListener("click", () =>
    runAction(async () => {
      if (currentSession) return;
      try {
        const data = await api("POST", "/api/sessions/start", buildStartPayload());
        applySession(data.session);
        ui.showToast("Offline session started — put your phone away!");
      } catch (err) {
        if (err.httpStatus === 409 && err.payload && err.payload.session) {
          applySession(err.payload.session);
          ui.showToast("You already had a session in progress, so it was restored.");
        } else {
          handleError(err, "Could not start the session.");
        }
      }
    })
  );

  pauseBtn.addEventListener("click", () =>
    runAction(async () => {
      if (!currentSession) return;
      await sessionAction("pause", undefined, (data) => {
        applySession(data.session);
        ui.showToast("Session paused.");
      });
    })
  );

  resumeBtn.addEventListener("click", () =>
    runAction(async () => {
      if (!currentSession) return;
      await sessionAction("resume", undefined, (data) => {
        applySession(data.session);
        ui.showToast("Session resumed.");
      });
    })
  );

  endBtn.addEventListener("click", () =>
    runAction(async () => {
      if (!currentSession) return;
      // Ask the server for the latest state so the summary is accurate.
      try {
        const data = await api("GET", "/api/sessions/current");
        if (!data.session) {
          clearSession();
          ui.showToast("That session has already ended.");
          return;
        }
        applySession(data.session);
      } catch (err) {
        handleError(err, "Could not load the session summary.");
        return;
      }
      summaryActivityEl.textContent = currentSession.title;
      summaryNotesInput.value = "";
      updateSummary();
      ui.openModal(SUMMARY_MODAL_ID);
    })
  );

  saveSummaryBtn.addEventListener("click", () =>
    runAction(async () => {
      if (!currentSession) return;
      const notes = (summaryNotesInput.value || "").trim();
      if (notes.length > MAX_NOTES_LENGTH) {
        ui.showToast(`Notes must be at most ${MAX_NOTES_LENGTH} characters.`);
        return;
      }
      // Only the notes are sent. The server works out the times itself.
      await sessionAction("complete", { notes }, (data) => {
        const saved = data.session;
        ui.closeModal(SUMMARY_MODAL_ID);
        clearSession();
        ui.showToast(`Session saved: ${ui.formatDurationClock(saved.duration_seconds)} offline.`);
      });
    })
  );

  discardBtn.addEventListener("click", () =>
    runAction(async () => {
      if (!currentSession) return;
      await sessionAction("cancel", undefined, () => {
        clearSession();
        ui.showToast("Session discarded.");
      });
    })
  );

  /* -------------------------------- boot -------------------------------- */

  if (preselected === "custom") {
    activitySelect.value = "custom";
    customWrap.hidden = false;
  } else if (preselected) {
    const opt = Array.from(activitySelect.options).find((o) => o.value === preselected);
    if (opt && opt.dataset.minutes) setTargetMinutes(Number(opt.dataset.minutes));
  }
  highlightPreset();
  renderIdleDisplay();

  // Buttons stay disabled until we know whether a session is already open.
  runAction(restoreFromServer);
});