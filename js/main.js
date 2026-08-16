// VIPACH — mobile menu + dropdown toggle
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const links = document.querySelector(".nav-links");

  if (toggle && links) {
    toggle.addEventListener("click", () => {
      links.classList.toggle("open");
    });
  }

  document.querySelectorAll(".has-sub > a.top-link").forEach((el) => {
    el.addEventListener("click", (e) => {
      if (window.innerWidth <= 780) {
        e.preventDefault();
        el.parentElement.classList.toggle("open");
      }
    });
  });

  // simple contact/quote form handler (static hosting — no backend)
  document.querySelectorAll("form[data-static-form]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const note = form.querySelector(".form-success");
      if (note) note.style.display = "block";
      form.reset();
    });
  });
});
