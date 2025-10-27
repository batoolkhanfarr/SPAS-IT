(function ($) {
  "use strict";

  $(document).ready(function () {
    // Initialize AOS (if you're using it)
    if (typeof AOS !== "undefined") {
      AOS.init({
        duration: 1200,
      });
    }

    // Mobile menu functionality
    const hamburger = document.querySelector(".hamburger");
    const navMenu = document.querySelector(".nav-menu");
    const navLinks = document.querySelectorAll(".nav-link");

    if (hamburger && navMenu) {
      hamburger.addEventListener("click", function () {
        hamburger.classList.toggle("active");
        navMenu.classList.toggle("active");
      });

      navLinks.forEach((link) => {
        link.addEventListener("click", function () {
          hamburger.classList.remove("active");
          navMenu.classList.remove("active");
        });
      });
    }
  });
})(jQuery);
