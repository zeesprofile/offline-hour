/* ==========================================================================
   Offline Hour — Daily Challenges (Step 9: database-backed)
   The server decides the challenge and the date. This script only sends the
   toggle request and updates the screen after the server confirms.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const ui = window.OfflineHourUI;
  const appEl = document.getElementById("challenges-app");
  const toggleBtn = document.getElementById("challenge-toggle-btn");
  if (!ui || !appEl || !toggleBtn) return;

  const csrfToken = appEl.dataset.csrfToken || "";
  const statusBadge = document.getElementById("challenge-status-badge");
  const countBadge = document.getElementById("challenge-completed-count");
  const logStatus = document.getElementById("challenge-log-today-status");
  let busy = false;

  function showState(completed) {
    if (completed) {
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
    if (logStatus) {
      logStatus.textContent = completed ? "Completed" : "Pending";
      logStatus.className = `badge ${completed ? "badge-success" : "badge-neutral"}`;
    }
  }

  toggleBtn.addEventListener("click", async () => {
    if (busy) return;
    busy = true;
    toggleBtn.disabled = true;

    try {
      let response;
      try {
        response = await fetch("/api/challenges/today/toggle", {
          method: "POST",
          credentials: "same-origin",
          cache: "no-store",
          headers: { Accept: "application/json", "X-CSRFToken": csrfToken },
        });
      } catch (_err) {
        ui.showToast("Could not reach the server. Check your connection.");
        return;
      }

      if (response.status === 401) {
        window.location.href = "/login";
        return;
      }

      let data = null;
      try {
        data = await response.json();
      } catch (_err) {
        data = null;
      }

      if (!response.ok || !data || data.status !== "ok") {
        ui.showToast((data && data.message) || "Could not update the challenge.");
        return;
      }

      showState(data.completed);
      countBadge.textContent = `${data.completed_count} of ${data.total_days} days`;
      ui.showToast(
        data.completed
          ? "Great job! Today's Daily Challenge is complete."
          : "Challenge status reset to pending."
      );
    } finally {
      busy = false;
      toggleBtn.disabled = false;
    }
  });
});