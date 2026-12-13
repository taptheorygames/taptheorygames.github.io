/* TapTheory Games — Lightweight progressive enhancements (v2) */
(function () {
  "use strict";

  var prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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

  // 2. Interactive Hero Live Trio Switcher (with video playback sync)
  var stage = document.getElementById("hero-stage");
  if (stage) {
    var slides = Array.prototype.slice.call(stage.querySelectorAll(".stage-slide"));
    var tabs = Array.prototype.slice.call(stage.querySelectorAll(".stage-tab"));
    var activeIdx = 0;
    var timer = null;

    function selectSlide(idx) {
      activeIdx = idx;
      slides.forEach(function (s, i) {
        var on = i === idx;
        s.classList.toggle("is-active", on);
        var vid = s.querySelector("video");
        if (vid) {
          if (on && !prefersReduced) {
            vid.play().catch(function () {});
          } else {
            vid.pause();
          }
        }
      });
      tabs.forEach(function (t, i) {
        t.classList.toggle("is-active", i === idx);
        t.setAttribute("aria-selected", String(i === idx));
      });
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () {
        selectSlide(i);
        if (timer) { clearInterval(timer); timer = null; }
      });
    });

    if (slides.length > 1 && !prefersReduced) {
      timer = setInterval(function () {
        selectSlide((activeIdx + 1) % slides.length);
      }, 7500);
      stage.addEventListener("mouseenter", function () {
        if (timer) { clearInterval(timer); timer = null; }
      });
    }
  }

  // 3. Unified Genre Filtering (Out Now + In the Pipeline)
  var genreGrid = document.getElementById("genre-grid");
  if (genreGrid) {
    var genreBtns = Array.prototype.slice.call(genreGrid.querySelectorAll(".genre-card"));
    var liveSection = document.getElementById("live-games");
    var pipelineSection = document.getElementById("pipeline");
    var filterableCards = Array.prototype.slice.call(document.querySelectorAll("[data-categories]"));

    genreBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-genre");
        genreBtns.forEach(function (b) {
          var isOn = b === btn;
          b.classList.toggle("is-active", isOn);
          b.setAttribute("aria-pressed", String(isOn));
        });

        filterableCards.forEach(function (card) {
          var cats = (card.getAttribute("data-categories") || "").split(",");
          var match = cat === "all" || cats.indexOf(cat) !== -1;
          card.hidden = !match;
        });

        if (liveSection) {
          var liveVisible = liveSection.querySelectorAll("[data-categories]:not([hidden])").length;
          liveSection.hidden = liveVisible === 0;
        }
        if (pipelineSection) {
          var pipeVisible = pipelineSection.querySelectorAll("[data-categories]:not([hidden])").length;
          pipelineSection.hidden = pipeVisible === 0;
        }
      });
    });
  }

  // 4. Smart Auto-Pause for Looping Gameplay Videos (respects reduced motion + viewport)
  var loopVideos = Array.prototype.slice.call(document.querySelectorAll("video[data-loop-preview]"));
  if (loopVideos.length > 0) {
    if (prefersReduced) {
      loopVideos.forEach(function (v) { v.pause(); });
    } else if ("IntersectionObserver" in window) {
      var vio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var v = entry.target;
          // Hero videos are controlled by hero switcher
          if (v.closest(".stage-slide") && !v.closest(".stage-slide.is-active")) {
            v.pause();
            return;
          }
          if (entry.isIntersecting) {
            v.play().catch(function () {});
          } else {
            v.pause();
          }
        });
      }, { threshold: 0.15 });
      loopVideos.forEach(function (v) { vio.observe(v); });
    }
  }

  // 5. Desktop QR Code Modal
  var qrTriggers = Array.prototype.slice.call(document.querySelectorAll("[data-qr-src]"));
  if (qrTriggers.length > 0) {
    var qrModal = document.createElement("div");
    qrModal.className = "lightbox";
    qrModal.setAttribute("role", "dialog");
    qrModal.setAttribute("aria-modal", "true");
    qrModal.setAttribute("aria-label", "Scan QR code to download on iPhone");
    qrModal.innerHTML =
      '<button type="button" class="lightbox-btn lightbox-close" aria-label="Close QR dialog">&times;</button>' +
      '<div class="qr-dialog-card">' +
        '<h3 class="qr-dialog-title"></h3>' +
        '<div class="qr-dialog-img-slot"></div>' +
        '<p>Point your phone camera at this code to open the App Store.</p>' +
        '<p style="font-size:12px;color:var(--ink-muted)">Android version coming soon.</p>' +
      '</div>';
    document.body.appendChild(qrModal);

    var qrTitle = qrModal.querySelector(".qr-dialog-title");
    var qrSlot = qrModal.querySelector(".qr-dialog-img-slot");

    function closeQr() {
      qrModal.classList.remove("is-open");
      document.body.style.overflow = "";
    }

    qrTriggers.forEach(function (btn) {
      btn.addEventListener("click", function () {
        qrTitle.textContent = btn.getAttribute("data-qr-title") || "Download on App Store";
        var img = qrSlot.querySelector("img");
        if (!img) {
          img = document.createElement("img");
          qrSlot.appendChild(img);
        }
        img.src = btn.getAttribute("data-qr-src");
        img.alt = "QR code for " + qrTitle.textContent;
        qrModal.classList.add("is-open");
        document.body.style.overflow = "hidden";
      });
    });

    qrModal.querySelector(".lightbox-close").addEventListener("click", closeQr);
    qrModal.addEventListener("click", function (e) { if (e.target === qrModal) closeQr(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && qrModal.classList.contains("is-open")) closeQr();
    });
  }

  // 6. Screenshot Lightbox on Game Pages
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
      item.addEventListener("click", function () { showLightbox(idx); });
    });

    lb.querySelector(".lightbox-close").addEventListener("click", closeLightbox);
    lb.querySelector(".lightbox-prev").addEventListener("click", function () { showLightbox(currentIndex - 1); });
    lb.querySelector(".lightbox-next").addEventListener("click", function () { showLightbox(currentIndex + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) closeLightbox(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") closeLightbox();
      if (e.key === "ArrowLeft") showLightbox(currentIndex - 1);
      if (e.key === "ArrowRight") showLightbox(currentIndex + 1);
    });
  }

  // 7. Copy Link Button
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

  // 8. Subtle Scroll Reveal
  if ("IntersectionObserver" in window && !prefersReduced) {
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

  // 9. Campaign attribution for social visitors.
  //    /?src=instagram|tiktok|youtube rewrites the App Store campaign token on every
  //    store link (ct=instagram-web / tiktok-web / youtube-web). Plain visits keep ct=website.
  //    The source is kept in sessionStorage so game pages opened from the hub keep it.
  (function () {
    var CT_BY_SRC = { instagram: "instagram-web", tiktok: "tiktok-web", youtube: "youtube-web" };
    var PROVIDER = "129796386";
    var KEY = "tt_src";
    var src = null;
    try {
      var q = new URLSearchParams(window.location.search).get("src");
      q = q ? String(q).toLowerCase() : "";
      if (CT_BY_SRC.hasOwnProperty(q)) {
        src = q;
        try { window.sessionStorage.setItem(KEY, q); } catch (e) {}
      } else {
        try {
          var saved = window.sessionStorage.getItem(KEY);
          if (saved && CT_BY_SRC.hasOwnProperty(saved)) src = saved;
        } catch (e) {}
      }
    } catch (e) {}
    var ct = src ? CT_BY_SRC[src] : "website";

    function storeUrl(href) {
      try {
        var u = new URL(href, window.location.href);
        if (u.hostname !== "apps.apple.com") return href;
        u.searchParams.set("pt", PROVIDER);
        u.searchParams.set("ct", ct);
        if (!u.searchParams.has("mt")) u.searchParams.set("mt", "8");
        return u.toString();
      } catch (e) { return href; }
    }
    document.querySelectorAll('a[href*="apps.apple.com"]').forEach(function (a) {
      a.setAttribute("href", storeUrl(a.getAttribute("href")));
    });

    // Social visitors arrive for the games in the videos, so the hub shows those four first.
    var main = document.getElementById("main-content");
    if (src && main && document.getElementById("live-games") && !document.getElementById("start-here")) {
      var picks = [
        { slug: "one-job", name: "One Job: Strict Teacher", id: "6840025324" },
        { slug: "fallwise", name: "Fallwise", id: "6838753073" },
        { slug: "over-easy", name: "Over Easy", id: "6840248107" },
        { slug: "lighthouse-keeper", name: "Lighthouse Keeper: Mystery", id: "6834683093" }
      ];
      var css = document.createElement("style");
      css.textContent =
        "#start-here{padding:22px 0 0}" +
        "#start-here .sh-label{font:600 12px/1 var(--font-sans);letter-spacing:.16em;text-transform:uppercase;color:var(--brass);margin:0 0 12px}" +
        "#start-here .sh-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}" +
        "#start-here .sh-card{display:flex;align-items:center;gap:10px;min-height:64px;padding:10px 12px;border-radius:var(--radius-md);background:var(--surface);border:1px solid var(--line-strong);color:var(--ink);text-decoration:none;font:600 14px/1.25 var(--font-sans)}" +
        "#start-here .sh-card:hover,#start-here .sh-card:focus-visible{border-color:var(--brass);background:var(--surface-elevated)}" +
        "#start-here .sh-card img{width:44px;height:44px;border-radius:10px;flex:none}" +
        "#start-here .sh-card span{flex:1;min-width:0}" +
        "#start-here .sh-card svg{width:16px;height:16px;flex:none;color:var(--brass)}" +
        "#start-here + .hero{padding-top:28px}" +
        "@media (max-width:860px){#start-here .sh-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}";
      document.head.appendChild(css);
      var sec = document.createElement("section");
      sec.id = "start-here";
      sec.setAttribute("aria-label", "Start with these games");
      var wrap = document.createElement("div");
      wrap.className = "container";
      var label = document.createElement("p");
      label.className = "sh-label";
      label.textContent = "start with these";
      var grid = document.createElement("div");
      grid.className = "sh-grid";
      picks.forEach(function (g) {
        var a = document.createElement("a");
        a.className = "sh-card";
        a.target = "_blank";
        a.rel = "noopener";
        a.href = storeUrl("https://apps.apple.com/app/apple-store/id" + g.id + "?pt=" + PROVIDER + "&ct=website&mt=8");
        a.setAttribute("aria-label", g.name + " on the App Store");
        var img = document.createElement("img");
        img.src = "/assets/media/" + g.slug + "/icon.webp";
        img.alt = "";
        img.width = 44; img.height = 44;
        var name = document.createElement("span");
        name.textContent = g.name;
        a.appendChild(img);
        a.appendChild(name);
        a.insertAdjacentHTML("beforeend", '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 10h11M11 5.5L15.5 10 11 14.5"/></svg>');
        grid.appendChild(a);
      });
      wrap.appendChild(label);
      wrap.appendChild(grid);
      sec.appendChild(wrap);
      main.insertBefore(sec, main.firstChild);
    }
  })();
})();
