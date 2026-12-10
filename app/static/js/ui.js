/* ==========================================================================
   Offline Hour — Shared UI Helpers
   Handles mobile navigation drawer, modals, toast notifications, and formatting.
   ========================================================================== */

window.OfflineHourUI = (function () {
  function initNavigation() {
    const toggleBtn = document.querySelector("[data-nav-toggle]");
    const drawer = document.querySelector("[data-nav-drawer]");

    if (toggleBtn && drawer) {
      toggleBtn.addEventListener("click", () => {
        const isOpen = drawer.classList.toggle("is-open");
        toggleBtn.setAttribute("aria-expanded", String(isOpen));
      });
    }

    // Highlight matching navigation link by filename during Step 3 static preview
    const currentFile = window.location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav-link").forEach((link) => {
      const href = (link.getAttribute("href") || "").split("/").pop();
      if (href && href === currentFile) {
        link.classList.add("is-active");
      }
    });
  }

  function showToast(message) {
    let container = document.getElementById("toast-container");
    if (!container) {
      container = document.createElement("div");
      container.id = "toast-container";
      container.className = "toast-container";
      container.setAttribute("aria-live", "polite");
      document.body.appendChild(container);
    }

    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
      toast.remove();
    }, 3200);
  }

  function openModal(modalId) {
    const el = document.getElementById(modalId);
    if (!el) return;
    el.classList.add("is-open");
    el.setAttribute("aria-hidden", "false");
  }

  function closeModal(modalId) {
    const el = document.getElementById(modalId);
    if (!el) return;
    el.classList.remove("is-open");
    el.setAttribute("aria-hidden", "true");
  }

  function initModals() {
    document.querySelectorAll("[data-modal-close]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const backdrop = btn.closest(".modal-backdrop");
        if (backdrop) {
          backdrop.classList.remove("is-open");
          backdrop.setAttribute("aria-hidden", "true");
        }
      });
    });

    document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
      backdrop.addEventListener("click", (event) => {
        if (event.target === backdrop) {
          backdrop.classList.remove("is-open");
          backdrop.setAttribute("aria-hidden", "true");
        }
      });
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        document.querySelectorAll(".modal-backdrop.is-open").forEach((backdrop) => {
          backdrop.classList.remove("is-open");
          backdrop.setAttribute("aria-hidden", "true");
        });
      }
    });
  }

  function formatDurationClock(totalSeconds) {
    const safe = Math.max(0, Math.floor(totalSeconds));
    const hrs = Math.floor(safe / 3600);
    const mins = Math.floor((safe % 3600) / 60);
    const secs = safe % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return hrs > 0 ? `${pad(hrs)}:${pad(mins)}:${pad(secs)}` : `${pad(mins)}:${pad(secs)}`;
  }

  function formatDurationHuman(totalSeconds) {
    const mins = Math.round(Math.max(0, totalSeconds) / 60);
    const hrs = Math.floor(mins / 60);
    const remMins = mins % 60;
    if (hrs === 0) return `${remMins}m`;
    if (remMins === 0) return `${hrs}h`;
    return `${hrs}h ${remMins}m`;
  }

  document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initModals();
  });

  return {
    showToast,
    openModal,
    closeModal,
    formatDurationClock,
    formatDurationHuman,
  };
})();
