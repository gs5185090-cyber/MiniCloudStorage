// dashboard.js
// Small shared UI behaviors used across pages (currently: the
// mobile nav toggle used in base.html).

document.addEventListener("DOMContentLoaded", function () {
    const toggle = document.getElementById("navToggle");
    const links = document.getElementById("navLinks");
    if (toggle && links) {
        toggle.addEventListener("click", function () {
            links.classList.toggle("open");
        });
    }
});
