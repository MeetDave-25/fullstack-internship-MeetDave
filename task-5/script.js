// Meet Dave portfolio, Day 5: mobile menu, theme switch and form validation.
// Plain JavaScript, no libraries.

/* ---------- Mobile menu ---------- */
const menuButton = document.querySelector(".menu-toggle");
const menu = document.querySelector("#menu");

function setMenu(open) {
  menu.classList.toggle("max-sm:hidden", !open);
  menuButton.setAttribute("aria-expanded", open);
  menuButton.textContent = open ? "Close" : "Menu";
}

// Without JavaScript the links stay visible. With it, the menu starts closed on mobile.
setMenu(false);
menuButton.hidden = false;

menuButton.addEventListener("click", () => {
  setMenu(menuButton.getAttribute("aria-expanded") !== "true");
});

// Close the menu after choosing a section
menu.addEventListener("click", (event) => {
  if (event.target.closest("a")) setMenu(false);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menuButton.getAttribute("aria-expanded") === "true") {
    setMenu(false);
    menuButton.focus();
  }
});

/* ---------- Light and dark theme ---------- */
const themeButton = document.querySelector(".theme-toggle");

// localStorage can be blocked by the browser, so reading and saving are both wrapped
function getSavedTheme() {
  try {
    return localStorage.getItem("theme");
  } catch {
    return null;
  }
}

function saveTheme(theme) {
  try {
    localStorage.setItem("theme", theme);
  } catch {
    // The theme still changes, it is just not remembered
  }
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeButton.textContent = `${theme === "dark" ? "Light" : "Dark"} mode`;
}

themeButton.hidden = false;
setTheme(getSavedTheme() === "dark" ? "dark" : "light");

themeButton.addEventListener("click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  setTheme(theme);
  saveTheme(theme);
});

/* ---------- Contact form validation ---------- */
const MIN_MESSAGE = 20;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

const form = document.querySelector("#contact form");
const formStatus = document.querySelector(".form-status");
const fields = [...form.querySelectorAll("input, textarea")];

// Returns the error message for a field, or an empty string when it is valid
function getError(field) {
  const value = field.value.trim();

  if (value === "") return `Enter your ${field.id}.`;

  if (field.id === "email" && !EMAIL_PATTERN.test(value)) {
    return "Enter a valid email, like name@example.com.";
  }

  if (field.id === "message" && value.length < MIN_MESSAGE) {
    return `Write at least ${MIN_MESSAGE} characters. You have ${value.length} so far.`;
  }

  return "";
}

// Shows or clears the message under the field, and returns true when it is valid
function checkField(field) {
  const error = getError(field);
  document.querySelector(`#${field.id}-error`).textContent = error;
  field.setAttribute("aria-invalid", error !== "");
  return error === "";
}

// Builds a mailto link with the subject and message filled in
function getMailLink() {
  const [name, email, message] = fields.map((field) => field.value.trim());
  const subject = `Portfolio message from ${name}`;
  const body = `${message}\n\nFrom: ${name}\nEmail: ${email}`.replace(/\r?\n/g, "\r\n");
  return `${form.action}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

// Turn off the browser's own pop-ups, so only our messages show
form.noValidate = true;

fields.forEach((field) => {
  // Check when leaving a field that has something in it
  field.addEventListener("blur", () => {
    if (field.value !== "") checkField(field);
  });

  // Once a field has an error, update it while typing
  field.addEventListener("input", () => {
    formStatus.textContent = "";
    if (field.getAttribute("aria-invalid") === "true") checkField(field);
  });
});

form.addEventListener("submit", (event) => {
  // JavaScript handles the form, so the browser never posts it to the mailto address
  event.preventDefault();

  const invalidFields = fields.filter((field) => !checkField(field));

  if (invalidFields.length > 0) {
    formStatus.textContent = "";
    invalidFields[0].focus();
    return;
  }

  // Everything is valid: open the visitor's email app with the message filled in
  window.location.href = getMailLink();
  const name = form.querySelector("#name").value.trim();
  formStatus.textContent = `Thanks, ${name}. Press send in your email app to finish. If it did not open, use the email address below.`;
});
