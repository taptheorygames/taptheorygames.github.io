/* TapTheory Games — Lightweight progressive enhancements */
(function () {
  "use strict";

  // 1. Mobile Navigation Drawer
  var toggle = document.getElementById("nav-toggle");
  var navLinks = document.getElementById("nav-links");
  if (toggle && navLinks) {
    toggle.addEventListener("click", function () {
      var open = navLinks.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    navLinks.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        navLinks.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && navLinks.classList.contains("is-open")) {
        navLinks.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // 2. Interactive Hero Live Showcase Switcher
  var stage = document.getElementById("hero-stage");
  if (stage) {
    var slides = Array.prototype.slice.call(stage.querySelectorAll(".stage-slide"));
    var tabs = Array.prototype.slice.call(stage.querySelectorAll(".stage-tab"));
    var backdrop = stage.querySelector(".stage-backdrop");
    var activeIdx = 0;
    var timer = null;
    var prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function selectSlide(idx) {
      activeIdx = idx;
      slides.forEach(function (s, i) {
        s.classList.toggle("is-active", i === idx);
      });
      tabs.forEach(function (t, i) {
        t.classList.toggle("is-active", i === idx);
        t.setAttribute("aria-selected", String(i === idx));
      });
      if (backdrop && slides[idx]) {
        var bg = slides[idx].getAttribute("data-backdrop");
        if (bg) backdrop.style.backgroundImage = 'url("' + bg + '")';
      }
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () {
        selectSlide(i);
        if (timer) {
          clearInterval(timer);
          timer = null;
        }
      });
    });

    if (slides.length > 1 && !prefersReduced) {
      timer = setInterval(function () {
        selectSlide((activeIdx + 1) % slides.length);
      }, 6500);
      stage.addEventListener("mouseenter", function () {
        if (timer) { clearInterval(timer); timer = null; }
      });
    }
  }

  // 3. Workshop Category Filters
  var filterBar = document.getElementById("workshop-filters");
  var workshopGrid = document.getElementById("workshop-grid");
  if (filterBar && workshopGrid) {
    var filterBtns = Array.prototype.slice.call(filterBar.querySelectorAll(".filter-btn"));
    var cards = Array.prototype.slice.call(workshopGrid.querySelectorAll(".workshop-card"));

    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-filter");
        filterBtns.forEach(function (b) {
          var isOn = b === btn;
          b.classList.toggle("is-active", isOn);
          b.setAttribute("aria-pressed", String(isOn));
        });
        cards.forEach(function (card) {
          var match = cat === "all" || card.getAttribute("data-category") === cat;
          card.hidden = !match;
        });
      });
    });
  }

  // 4. Screenshot Lightbox on Game Pages
  var galleryItems = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox-src]"));
  if (galleryItems.length > 0) {
    var lb = document.createElement("div");
    lb.className = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", "Screenshot preview");
    lb.innerHTML =
      '<button type="button" class="lightbox-btn lightbox-close" aria-label="Close preview">&times;</button>' +
      '<button type="button" class="lightbox-btn lightbox-prev" aria-label="Previous screenshot">&#8249;</button>' +
      '<div class="lightbox-inner">' +
        '<div class="lightbox-stage"></div>' +
        '<div class="lightbox-caption"></div>' +
      '</div>' +
      '<button type="button" class="lightbox-btn lightbox-next" aria-label="Next screenshot">&#8250;</button>';
    document.body.appendChild(lb);

    var lbStage = lb.querySelector(".lightbox-stage");
    var lbCap = lb.querySelector(".lightbox-caption");
    var currentIndex = 0;

    function showLightbox(idx) {
      currentIndex = (idx + galleryItems.length) % galleryItems.length;
      var item = galleryItems[currentIndex];
      var img = lbStage.querySelector(".lightbox-img");
      if (!img) {
        img = document.createElement("img");
        img.className = "lightbox-img";
        lbStage.appendChild(img);
      }
      img.src = item.getAttribute("data-lightbox-src");
      img.alt = item.getAttribute("data-lightbox-caption") || "";
      lbCap.textContent = item.getAttribute("data-lightbox-caption") || "";
      lb.classList.add("is-open");
      document.body.style.overflow = "hidden";
    }

    function closeLightbox() {
      lb.classList.remove("is-open");
      document.body.style.overflow = "";
    }

    galleryItems.forEach(function (item, idx) {
      item.addEventListener("click", function () {
        showLightbox(idx);
      });
    });

    lb.querySelector(".lightbox-close").addEventListener("click", closeLightbox);
    lb.querySelector(".lightbox-prev").addEventListener("click", function () { showLightbox(currentIndex - 1); });
    lb.querySelector(".lightbox-next").addEventListener("click", function () { showLightbox(currentIndex + 1); });
    lb.addEventListener("click", function (e) {
      if (e.target === lb) closeLightbox();
    });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") closeLightbox();
      if (e.key === "ArrowLeft") showLightbox(currentIndex - 1);
      if (e.key === "ArrowRight") showLightbox(currentIndex + 1);
    });
  }

  // 5. Copy Link Button
  document.querySelectorAll("[data-copy-url]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var url = btn.getAttribute("data-copy-url") || window.location.href;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () {
          var original = btn.textContent;
          btn.textContent = "Link copied";
          setTimeout(function () { btn.textContent = original; }, 1800);
        });
      }
    });
  });

  // 6. Subtle Scroll Reveal
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var reveals = document.querySelectorAll(".reveal");
    if (reveals.length > 0) {
      document.documentElement.classList.add("js-enhanced");
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
      reveals.forEach(function (el) { io.observe(el); });
    }
  }
})();
