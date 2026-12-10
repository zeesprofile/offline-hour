/* ==========================================================================
   Offline Hour — Auth Forms Client Validation (Step 3 Frontend Preview)
   Real password hashing and server sessions are added in Step 6.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  // Password show/hide toggle buttons
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      if (!input) return;
      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";
      btn.textContent = isHidden ? "Hide" : "Show";
    });
  });

  // Login form preview validation
  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    loginForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const identity = document.getElementById("login-identity");
      const password = document.getElementById("login-password");
      const errIdentity = document.getElementById("err-login-identity");
      const errPassword = document.getElementById("err-login-password");
      const statusBox = document.getElementById("login-status");

      let valid = true;
      errIdentity.textContent = "";
      errPassword.textContent = "";
      identity.classList.remove("is-invalid");
      password.classList.remove("is-invalid");

      if (!identity.value.trim()) {
        errIdentity.textContent = "Please enter your email or username.";
        identity.classList.add("is-invalid");
        valid = false;
      }

      if (password.value.length < 8) {
        errPassword.textContent = "Password must be at least 8 characters.";
        password.classList.add("is-invalid");
        valid = false;
      }

      if (!valid) return;

      statusBox.hidden = false;
      statusBox.className = "alert alert-success";
      statusBox.textContent = "Frontend validation passed! Taking you to the sample Dashboard...";
      setTimeout(() => {
        window.location.href = "dashboard.html";
      }, 900);
    });
  }

  // Register form preview validation + password strength bar
  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    const passwordInput = document.getElementById("reg-password");
    const meterFill = document.getElementById("password-meter-fill");
    const meterLabel = document.getElementById("password-strength-label");

    if (passwordInput && meterFill && meterLabel) {
      passwordInput.addEventListener("input", () => {
        const val = passwordInput.value;
        let score = 0;
        if (val.length >= 8) score += 1;
        if (/[A-Z]/.test(val) && /[a-z]/.test(val)) score += 1;
        if (/\d/.test(val)) score += 1;
        if (/[^A-Za-z0-9]/.test(val)) score += 1;

        const levels = [
          { width: "0%", color: "#CFC7B8", text: "Enter at least 8 characters" },
          { width: "30%", color: "#B43C3C", text: "Weak — add numbers or uppercase letters" },
          { width: "55%", color: "#C97A2B", text: "Fair — getting stronger" },
          { width: "80%", color: "#2D6A4F", text: "Good password" },
          { width: "100%", color: "#246B43", text: "Strong password" },
        ];
        const info = val.length === 0 ? levels[0] : levels[Math.max(1, score)];
        meterFill.style.width = info.width;
        meterFill.style.backgroundColor = info.color;
        meterLabel.textContent = info.text;
      });
    }

    registerForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const username = document.getElementById("reg-username");
      const email = document.getElementById("reg-email");
      const password = document.getElementById("reg-password");
      const confirm = document.getElementById("reg-confirm-password");
      const statusBox = document.getElementById("register-status");

      const errs = {
        username: document.getElementById("err-reg-username"),
        email: document.getElementById("err-reg-email"),
        password: document.getElementById("err-reg-password"),
        confirm: document.getElementById("err-reg-confirm"),
      };

      Object.values(errs).forEach((el) => (el.textContent = ""));
      [username, email, password, confirm].forEach((el) => el.classList.remove("is-invalid"));

      let valid = true;
      const uname = username.value.trim();
      if (uname.length < 3 || uname.length > 30 || !/^[A-Za-z0-9_.-]+$/.test(uname)) {
        errs.username.textContent = "Username must be 3-30 characters (letters, numbers, _ . -).";
        username.classList.add("is-invalid");
        valid = false;
      }

      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim())) {
        errs.email.textContent = "Please enter a valid email address.";
        email.classList.add("is-invalid");
        valid = false;
      }

      if (password.value.length < 8) {
        errs.password.textContent = "Password must be at least 8 characters long.";
        password.classList.add("is-invalid");
        valid = false;
      }

      if (confirm.value !== password.value) {
        errs.confirm.textContent = "Passwords do not match.";
        confirm.classList.add("is-invalid");
        valid = false;
      }

      if (!valid) return;

      statusBox.hidden = false;
      statusBox.className = "alert alert-success";
      statusBox.textContent = "Registration inputs look valid! Redirecting to the sample Dashboard...";
      setTimeout(() => {
        window.location.href = "dashboard.html";
      }, 900);
    });
  }
});
