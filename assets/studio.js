/* TapTheory Games. No trackers, no cookies, no libraries. */
(function () {
  "use strict";
  var root = document.documentElement;
  function $(s, el) { return (el || document).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }
  function make(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  var calmQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  var calm = calmQuery.matches;
  var saver = !!(navigator.connection && navigator.connection.saveData);

  /* ---- 1. Which of our own channels someone came from ----
     /?src=instagram|tiktok|youtube changes the App Store campaign on every store link
     (ct=instagram and so on). Everyone else keeps ct=website. Kept for this tab only. */
  var CT = { instagram: "instagram", tiktok: "tiktok", youtube: "youtube" };
  var src = null;
  try {
    var q = (new URLSearchParams(location.search).get("src") || "").toLowerCase();
    if (Object.prototype.hasOwnProperty.call(CT, q)) { src = q; try { sessionStorage.setItem("tt_src", q); } catch (e) {} }
    else { var kept = sessionStorage.getItem("tt_src"); if (kept && Object.prototype.hasOwnProperty.call(CT, kept)) src = kept; }
  } catch (e) {}
  function storeUrl(href) {
    try {
      var u = new URL(href, location.href);
      if (u.hostname !== "apps.apple.com") return href;
      u.searchParams.set("pt", "129796386");
      u.searchParams.set("ct", src ? CT[src] : "website");
      if (!u.searchParams.has("mt")) u.searchParams.set("mt", "8");
      return u.toString();
    } catch (e) { return href; }
  }
  $$('a[href*="apps.apple.com"]').forEach(function (a) { a.href = storeUrl(a.href); });

  /* ---- 2. Gameplay loops ----
     A loop is only fetched when it comes into view, and stops when it leaves. With reduced motion,
     data saver, or after "Pause videos", the picture stays still and a tap plays that one. */
  var paused = calm || saver;
  try { if (sessionStorage.getItem("tt_still") === "1") paused = true; } catch (e) {}
  function play(win) {
    var v = $("video", win);
    if (!v || !v.dataset.src) return;
    if (v.getAttribute("src") !== v.dataset.src) v.src = v.dataset.src;
    v.muted = true;
    var p = v.play();
    if (p) p.then(function () { win.classList.add("on"); }).catch(function () { offerTap(win); });
  }
  function stop(win) { var v = $("video", win); if (v) v.pause(); }
  function offerTap(win) {
    if ($(".tap", win) || !$("video", win) || win.closest("a")) return;
    var b = make("button", "tap"); b.type = "button"; b.setAttribute("aria-label", "Play this clip");
    b.addEventListener("click", function () { b.remove(); play(win); });
    win.appendChild(b);
  }
  var seen = new Set();
  function refresh(win) {
    if (paused) { stop(win); offerTap(win); }
    else { var t = $(".tap", win); if (t) t.remove(); if (seen.has(win)) play(win); else stop(win); }
  }
  var watcher = new IntersectionObserver(function (list) {
    list.forEach(function (en) {
      if (en.isIntersecting) seen.add(en.target); else { seen.delete(en.target); stop(en.target); }
      if (en.isIntersecting && !paused) play(en.target);
    });
  }, { threshold: 0.35 });
  $$(".win").forEach(function (w) { watcher.observe(w); if (paused) offerTap(w); });
  function setPaused(on) {
    paused = on;
    try { sessionStorage.setItem("tt_still", on ? "1" : "0"); } catch (e) {}
    $$(".win").forEach(refresh);
    $$(".hush").forEach(function (b) { b.textContent = on ? "Play videos" : "Pause videos"; b.setAttribute("aria-pressed", String(on)); });
  }
  $$(".hush").forEach(function (b) {
    b.textContent = paused ? "Play videos" : "Pause videos";
    b.setAttribute("aria-pressed", String(paused));
    b.addEventListener("click", function () { setPaused(!paused); });
  });
  document.addEventListener("visibilitychange", function () { if (!document.hidden && !paused) seen.forEach(play); });

  /* ---- 3. Android ---- */
  if (/android/i.test(navigator.userAgent)) $$(".droid").forEach(function (d) { d.hidden = false; });

  /* ---- 4. Share, or copy the link where there is no share sheet ---- */
  $$("[data-share]").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.dataset.share, was = b.textContent;
      function said(t) { b.textContent = t; setTimeout(function () { b.textContent = was; }, 2200); }
      function copy() {
        if (!navigator.clipboard) { said(url); return; }
        navigator.clipboard.writeText(url).then(function () { said("Link copied"); }, function () { said(url); });
      }
      if (navigator.share) navigator.share({ title: document.title, url: url }).catch(function (e) { if (e.name !== "AbortError") copy(); });
      else copy();
    });
  });

  /* ---- 5. The deck ---- */
  var data = $("#games"), deck = $("#deck");
  if (data && deck) (function () {
    var all = JSON.parse(data.textContent), picks = ["one-job", "over-easy", "lighthouse-keeper", "escape-the-manor", "fallwise"];
    if (src) {
      all.sort(function (a, b) { var x = picks.indexOf(a.slug), y = picks.indexOf(b.slug); return (x < 0 ? 9 : x) - (y < 0 ? 9 : y); });
      begin(picks.map(function (s) { return all.filter(function (g) { return g.slug === s; })[0]; }).filter(Boolean));
    }
    var list = all, at = 0, busy = false, auto = null, touched = false;
    var c1 = $(".c1"), c2 = $(".c2"), c3 = $(".c3"), cards = $(".cards"), pitch = $("#pitch");
    var who = $(".who", pitch), qrBox = $(".qr", pitch), buy = $(".act .btn", pitch), more = $(".act .more", pitch);

    function face(g) {
      var w = make("div", "win");
      if (g.clip) {
        var v = document.createElement("video");
        v.muted = true; v.loop = true; v.playsInline = true; v.preload = "none"; v.dataset.src = g.clip;
        v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("aria-hidden", "true"); v.tabIndex = -1;
        w.appendChild(v);
      } else w.classList.add("pic");
      var i = make("img", g.clip ? "still" : ""); i.src = g.poster; i.alt = g.name + (g.clip ? " being played" : " screenshot"); i.draggable = false;
      w.appendChild(i);
      return w;
    }
    function fill(card, g) { $$(".win", card).forEach(function (w) { watcher.unobserve(w); seen.delete(w); }); card.textContent = ""; if (g) card.appendChild(face(g)); card.style.visibility = g ? "" : "hidden"; }
    function back() { fill(c2, list.length > 1 ? list[(at + 1) % list.length] : null); fill(c3, list.length > 2 ? list[(at + 2) % list.length] : null); }
    function show(first) {
      var g = list[at];
      if (!first) { fill(c1, g); var w = $(".win", c1); watcher.observe(w); if (paused) offerTap(w); }
      back();
      $("h2", who).textContent = g.name;
      $(".feel", who).textContent = g.feel;
      $(".start", pitch).textContent = g.start;
      buy.href = storeUrl(g.store); buy.setAttribute("aria-label", "Get it on the App Store: " + g.name);
      more.setAttribute("href", g.href);
      if (qrBox) { qrBox.hidden = !g.qr; if (g.qr) { $("img", qrBox).src = g.qr; $("img", qrBox).alt = "QR code that opens " + g.name + " on the App Store"; } }
      $("#count").textContent = (at + 1) + " of " + list.length;
      $("#prev").disabled = $("#next").disabled = list.length < 2;
      if (!first && !calm) pitch.animate([{ opacity: 0, transform: "translateY(12px)" }, { opacity: 1, transform: "none" }], { duration: 320, easing: "ease-out" });
    }
    function deal(step, from) {
      if (busy || list.length < 2) return;
      if (calm) { at = (at + step + list.length) % list.length; show(); return; }
      busy = true;
      var gone = c1.cloneNode(true); gone.className = "card"; gone.style.zIndex = 3; gone.setAttribute("aria-hidden", "true");
      var v = $("video", gone), live = $("video", c1); if (v && live) {
        /* leave the frame that was playing on the card as it flies off */
        if (live.readyState > 1 && live.videoWidth) {
          var shot = make("canvas"); shot.width = live.videoWidth; shot.height = live.videoHeight;
          try { shot.getContext("2d").drawImage(live, 0, 0); v.parentNode.insertBefore(shot, v); } catch (e) { $(".win", gone).classList.remove("on"); }
        } else $(".win", gone).classList.remove("on");
        v.remove();
      }
      var start = getComputedStyle(c1).transform;
      cards.appendChild(gone);
      c1.style.transform = "";
      at = (at + step + list.length) % list.length; show();
      var dir = from || (step > 0 ? -1 : 1);
      var wide = innerWidth >= 760; /* on a wide screen the text sits beside the cards, so fade before reaching it */
      gone.animate([{ transform: start === "none" ? "none" : start }, { transform: "translate(" + dir * (wide ? 42 : 135) + "%,-6%) rotate(" + dir * (wide ? 11 : 20) + "deg)", opacity: wide ? 0 : 0.9 }], { duration: wide ? 300 : 380, easing: "cubic-bezier(.4,0,.8,.6)" }).finished.then(end, end);
      c1.animate([{ transform: "rotate(6deg) translate(5%,1%) scale(.97)" }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2,.9,.25,1.2)" });
      function end() { gone.remove(); busy = false; }
    }
    function hands() { if (!touched) { touched = true; clearInterval(auto); who.setAttribute("aria-live", "polite"); } }

    $("#next").addEventListener("click", function () { hands(); deal(1); });
    $("#prev").addEventListener("click", function () { hands(); deal(-1); });
    deck.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { hands(); deal(1); } else if (e.key === "ArrowLeft") { hands(); deal(-1); }
    });
    $(".hush", deck).addEventListener("click", hands);

    var x0 = null, dx = 0;
    c1.addEventListener("pointerdown", function (e) { if (e.target.closest(".tap") || busy || list.length < 2) return; x0 = e.clientX; dx = 0; hands(); });
    addEventListener("pointermove", function (e) {
      if (x0 === null) return;
      dx = e.clientX - x0;
      c1.style.transform = "translateX(" + dx + "px) rotate(" + dx / 16 + "deg)";
    });
    function drop() {
      if (x0 === null) return;
      x0 = null;
      if (Math.abs(dx) > 60) deal(dx < 0 ? 1 : -1, dx < 0 ? -1 : 1);
      else { var t = c1.style.transform; c1.style.transform = ""; if (t && !calm) c1.animate([{ transform: t }, { transform: "none" }], { duration: 260, easing: "ease-out" }); }
    }
    addEventListener("pointerup", drop); addEventListener("pointercancel", drop);

    var chips = $$("[data-mood]");
    function press(b) { chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c === b)); }); }
    chips.forEach(function (b) {
      b.addEventListener("click", function () {
        if (busy) return;
        hands(); press(b);
        if (b.dataset.mood === "any") return shuffle(b);
        list = all.filter(function (g) { return g.moods.indexOf(b.dataset.mood) >= 0; });
        if (list.length > 1) { at = list.length - 1; deal(1); } else { at = 0; show(); }
      });
    });
    function shuffle(b) {
      var last = list[at], pick;
      list = all;
      do { pick = Math.floor(Math.random() * all.length); } while (all[pick] === last);
      if (calm) { at = pick; show(); return; }
      busy = true; b.classList.add("roll");
      var n = 0, img = make("img");
      img.alt = ""; fill(c1, all[pick]); $(".win", c1).appendChild(img); img.style.zIndex = 3;
      (function flick() {
        if (n === 11) { busy = false; b.classList.remove("roll"); at = pick; show(); c1.animate([{ transform: "scale(1.12) rotate(-3deg)" }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2,.9,.25,1.3)" }); return; }
        var g = all[(pick + 1 + n * 3) % all.length];
        img.src = g.icon;
        c1.style.transform = "rotate(" + (n % 2 ? 3 : -3) + "deg)";
        n++; setTimeout(flick, 60 + n * n * 1.9);
      })();
      setTimeout(function () { c1.style.transform = ""; }, 60);
    }
    $$("img", c1).forEach(function (i) { i.draggable = false; });
    show(true);
    addEventListener("pointerdown", hands, { once: true });
    if (!paused) auto = setInterval(function () {
      if (document.hidden || paused || busy || !seen.has($(".win", c1))) return;
      if (deck.matches(":hover") || pitch.matches(":hover") || deck.contains(document.activeElement) || pitch.contains(document.activeElement)) return;
      deal(1);
    }, 7500);

    function begin(games) {
      var s = make("section", "begin"), w = make("div", "wrap"), ul = make("ul");
      s.id = "start-here"; s.setAttribute("aria-label", "Games from our videos");
      w.appendChild(make("p", "", "From the videos"));
      games.forEach(function (g) {
        var li = make("li"), a = make("a"), i = make("img");
        a.href = storeUrl(g.store); a.target = "_blank"; a.rel = "noopener"; a.setAttribute("aria-label", g.name + " on the App Store");
        i.src = g.icon; i.alt = ""; i.width = i.height = 60;
        /* phones show the name up to the colon; the label above always has all of it */
        var cut = g.name.indexOf(":"), label = make("span", "", cut < 0 ? g.name : g.name.slice(0, cut));
        if (cut > 0) label.appendChild(make("b", "", g.name.slice(cut)));
        a.appendChild(i); a.appendChild(label); li.appendChild(a); ul.appendChild(li);
      });
      w.appendChild(ul); s.appendChild(w); var m = $("#main-content"); m.insertBefore(s, m.firstChild);
    }
  })();

  /* ---- 6. Filter the wall of games ---- */
  var wall = $("#live-games .wall");
  if (wall) (function () {
    var tiles = $$(".tile", wall), btns = $$("[data-filter]"), tally = $(".tally");
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        var f = b.dataset.filter, n = 0;
        btns.forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
        wall.classList.toggle("filtered", f !== "all");
        tiles.forEach(function (t) {
          var on = f === "all" || t.dataset.moods.split(" ").indexOf(f) >= 0;
          t.hidden = !on; t.classList.remove("in");
          if (on) { void t.offsetWidth; t.style.animationDelay = Math.min(n, 10) * 35 + "ms"; t.classList.add("in"); n++; }
        });
        tally.textContent = f === "all" ? "" : n === 1 ? "One game for that" : n + " games for that";
      });
    });
  })();

  /* ---- 7. Little tastes ---- */
  function taste(id, start) { var el = $("#" + id); if (el) start(el, function (t) { $(".say", el).textContent = t; }); }

  taste("taste-job", function (el) {
    var order = $(".order", el), keys = $(".keys", el), paper = $(".paper", el), timer, tries = 0;
    function key(label, fill, ink, cls, go) {
      var b = make("button", cls, label); b.type = "button"; b.style.setProperty("--k", fill); b.style.setProperty("--t", ink);
      b.addEventListener("click", go); keys.appendChild(b); return b;
    }
    function one() {
      clearTimeout(timer); order.textContent = "Tap the green button."; keys.textContent = "";
      key("RED", "#137a3a", "#fff", "", two).setAttribute("aria-label", "Green button that says red");
      key("GREEN", "#c8203c", "#fff", "", function () { fail("That one's red. It only says green."); }).setAttribute("aria-label", "Red button that says green");
    }
    function two() {
      order.textContent = "Now do nothing."; keys.textContent = "";
      key("TAP ME", "#c2257f", "#fff", "tempt", function () { fail("Nothing. That was the whole job."); });
      timer = setTimeout(function () {
        order.textContent = tries ? "You did nothing. Finally." : "You did nothing. Perfectly."; keys.textContent = "";
        key("Again", "#fff", "#1e1a2e", "", function () { tries = 0; one(); });
      }, 5000);
    }
    function fail(why) {
      clearTimeout(timer); tries++;
      order.textContent = why; keys.textContent = "";
      paper.classList.remove("wrong"); void paper.offsetWidth; paper.classList.add("wrong");
      key("Back to the start", "#2f5fd0", "#fff", "", one);
    }
    one();
  });

  taste("taste-light", function (el, say) {
    /* 5 by 4 grid, 75 wide and 60 high. lean: 1 is "/", -1 is "\" */
    var M = [{ x: 2, y: 3, lean: -1 }, { x: 2, y: 0, lean: -1 }, { x: 4, y: 0, lean: 1 }];
    var NS = "http://www.w3.org/2000/svg", g = $(".mirrors", el), beam = $(".beam", el), done = false;
    function X(x) { return 26 + x * 68.5; } function Y(y) { return 30 + y * 60; }
    M.forEach(function (m, i) {
      var b = document.createElementNS(NS, "g"), c = document.createElementNS(NS, "circle"), l = document.createElementNS(NS, "line");
      b.setAttribute("class", "mirror"); b.setAttribute("tabindex", "0"); b.setAttribute("role", "button"); b.setAttribute("aria-label", "Turn mirror " + (i + 1));
      c.setAttribute("cx", X(m.x)); c.setAttribute("cy", Y(m.y)); c.setAttribute("r", 25);
      l.setAttribute("x1", X(m.x) - 15); l.setAttribute("x2", X(m.x) + 15); l.setAttribute("y1", Y(m.y)); l.setAttribute("y2", Y(m.y));
      b.appendChild(c); b.appendChild(l); g.appendChild(b); m.line = l;
      function turn() { m.lean = -m.lean; draw(); }
      b.addEventListener("click", turn);
      b.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); turn(); } });
    });
    function draw() {
      var x = 0, y = 3, dx = 1, dy = 0, d = "M" + X(0) + " " + Y(3), hit = false, lit = 0;
      for (var s = 0; s < 30; s++) {
        x += dx; y += dy;
        if (x < 0 || x > 4 || y < 0 || y > 4) { d += "L" + X(x) + " " + Y(y); break; }
        if (x === 4 && y === 2 && dy === 1) { d += "L" + X(4) + " 160"; hit = true; break; }
        var m = M.filter(function (k) { return k.x === x && k.y === y; })[0];
        if (m) { lit++; d += "L" + X(x) + " " + Y(y); var t = dx; dx = -dy * m.lean; dy = -t * m.lean; }
      }
      beam.setAttribute("d", d);
      M.forEach(function (m) { m.line.style.rotate = m.lean > 0 ? "-45deg" : "45deg"; });
      el.classList.toggle("won", hit);
      say(hit ? "The lamp is lit. Somewhere on the island, something wakes up." : lit > 2 ? "Close. Look at the last mirror." : lit > 1 ? "Two mirrors have the light." : done ? "The lamp is dark again." : "The light comes in from the left.");
      if (hit) done = true;
    }
    draw();
  });

  taste("taste-fall", function (el, say) {
    var room = $(".room", el), crate = $(".crate", el), W = 300, H = 220, S = 38;
    var p = { x: 130, y: H - S }, v = { x: 0, y: 0 }, g = { x: 0, y: 1 }, run = false, last = 0, won = false, turns = 0;
    var shelf = { x: 0, y: H * 0.42, w: W * 0.62, h: H * 0.05 };
    function put() { crate.style.left = p.x / W * 100 + "%"; crate.style.top = p.y / H * 100 + "%"; }
    function hits() { return p.x < shelf.x + shelf.w && p.x + S > shelf.x && p.y < shelf.y + shelf.h && p.y + S > shelf.y; }
    function step(dt) {
      var A = 1500, still = true;
      ["x", "y"].forEach(function (k) {
        var max = (k === "x" ? W : H) - S, was = p[k];
        v[k] = g[k] ? v[k] + g[k] * A * dt : v[k] * 0.86;
        p[k] += v[k] * dt;
        if (p[k] < 0) { p[k] = 0; v[k] *= -0.22; } else if (p[k] > max) { p[k] = max; v[k] *= -0.22; }
        if (hits()) {
          /* rest against the side it came from */
          var near = (k === "x" ? shelf.x : shelf.y) - S, far = k === "x" ? shelf.x + shelf.w : shelf.y + shelf.h;
          p[k] = was <= near + 0.01 ? near : was >= far - 0.01 ? far : was;
          v[k] *= -0.22;
        }
        if (Math.abs(p[k] - was) > 0.12) still = false;
      });
      if (!won && p.x < 52 && p.y < 56) {
        won = true; el.classList.add("won");
        say("Ding. " + (turns < 3 ? "Two turns, very tidy." : "Got there in " + turns + ".") + " There are 200 more rooms.");
      }
      return still;
    }
    function loop(now) {
      var dt = Math.max(0, Math.min(0.032, (now - last) / 1000)), idle; last = now; idle = step(dt); put();
      if (idle && ++quiet > 6) { run = false; return; }
      if (!idle) quiet = 0;
      requestAnimationFrame(loop);
    }
    var quiet = 0;
    function fall(x, y) {
      if (won) { won = false; turns = 0; el.classList.remove("won"); p = { x: 130, y: H - S }; v = { x: 0, y: 0 }; say("Again. Can you do it in fewer?"); }
      turns++; g = { x: x, y: y }; quiet = 0;
      $("b", crate).style.rotate = Math.atan2(x, -y) * 180 / Math.PI + "deg";
      if (calm) { for (var i = 0; i < 400; i++) step(0.016); put(); return; }
      if (!run) { run = true; last = performance.now(); requestAnimationFrame(loop); }
      if (!won && turns > 1) say("Every way is down if you say so.");
    }
    $$("[data-d]", el).forEach(function (b) { b.addEventListener("click", function () { var d = b.dataset.d.split(","); fall(+d[0], +d[1]); }); });
    var a = null;
    room.addEventListener("pointerdown", function (e) { a = [e.clientX, e.clientY]; });
    addEventListener("pointerup", function (e) {
      if (!a) return;
      var x = e.clientX - a[0], y = e.clientY - a[1]; a = null;
      if (Math.hypot(x, y) < 18) return;
      var t = Math.round(Math.atan2(y, x) / (Math.PI / 4)) * Math.PI / 4; fall(Math.round(Math.cos(t)), Math.round(Math.sin(t)));
    });
    put();
  });

  taste("taste-manor", function (el, say) {
    var room = $(".dark", el), spots = $$("button", room), held = false;
    function light(x, y) { room.style.setProperty("--x", x + "%"); room.style.setProperty("--y", y + "%"); }
    function move(e) { var r = room.getBoundingClientRect(); light((e.clientX - r.left) / r.width * 100, (e.clientY - r.top) / r.height * 100); }
    room.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse" || held) move(e); });
    room.addEventListener("pointerdown", function (e) { held = true; move(e); });
    addEventListener("pointerup", function () { held = false; });
    spots.forEach(function (b) {
      b.addEventListener("focus", function () { light(parseFloat(b.style.left), parseFloat(b.style.top)); });
      b.addEventListener("click", function () {
        b.classList.add("got");
        var left = spots.filter(function (s) { return !s.classList.contains("got"); }).length;
        if (!left) el.classList.add("won");
        say(left ? b.dataset.n + ". " + (left === 1 ? "One more." : left + " more.") : "All three. The game has 23 rooms like this one.");
      });
    });
  });

  taste("taste-magnet", function (el, say) {
    /* 5 wide, 4 high. Magnets pull the orb along a row or column until it touches them. */
    var board = $(".board", el), mags = [[4, 0], [0, 1]], hole = [1, 1], from = [4, 3], orb, at, cells = [], done;
    for (var y = 0; y < 4; y++) for (var x = 0; x < 5; x++) {
      var m = mags.some(function (k) { return k[0] === x && k[1] === y; });
      var c = make(m ? "button" : "span", x === hole[0] && y === hole[1] ? "hole" : "");
      if (m) { c.type = "button"; c.setAttribute("aria-label", x ? "Top right magnet" : "Left magnet"); (function (mx, my) { c.addEventListener("click", function () { pull(mx, my); }); })(x, y); }
      board.appendChild(c); cells.push(c);
    }
    orb = make("i", "orb"); orb.setAttribute("aria-hidden", "true"); board.appendChild(orb);
    function cell(p) { return cells[p[1] * 5 + p[0]]; }
    function put() {
      var c = cell(at), z = c.offsetWidth * 0.78;
      orb.style.width = orb.style.height = z + "px"; orb.style.left = orb.style.top = "0";
      orb.style.translate = c.offsetLeft + (c.offsetWidth - z) / 2 + "px " + (c.offsetTop + (c.offsetHeight - z) / 2) + "px";
    }
    function pull(mx, my) {
      if (done) { at = from.slice(); done = false; el.classList.remove("won"); put(); say("Back to the start. Tap a magnet."); return; }
      if (at[0] === mx && Math.abs(at[1] - my) > 1) { at = [mx, my + (at[1] > my ? 1 : -1)]; say("The orb slides up. Now it's in line with the other one."); }
      else if (at[1] === my && Math.abs(at[0] - mx) > 1) at = [mx + (at[0] > mx ? 1 : -1), my];
      else { say("Nothing is in line with that one yet."); return; }
      put();
      if (at[0] === hole[0] && at[1] === hole[1]) { done = true; el.classList.add("won"); say("Parked. The next hundred get trickier."); }
    }
    at = from.slice(); done = false; put();
    if (window.ResizeObserver) new ResizeObserver(put).observe(board);
  });

  /* ---- 8. Game pages: the App Store bar and bigger pictures ---- */
  var bar = $(".bar"), solo = $(".hero.solo .act");
  if (bar && solo) new IntersectionObserver(function (l) { bar.classList.toggle("up", !l[0].isIntersecting && l[0].boundingClientRect.top < 0); }).observe(solo);

  var shots = $$("[data-shot]");
  if (shots.length && window.HTMLDialogElement) (function () {
    var d = document.createElement("dialog"), img = make("img"), f = make("form"), n = 0;
    f.method = "dialog"; d.setAttribute("aria-label", "Picture");
    ["Back", "Close", "Next"].forEach(function (t, i) {
      var b = make("button", "", t); if (i !== 1) { b.type = "button"; b.addEventListener("click", function () { go(n + i - 1); }); } f.appendChild(b);
    });
    d.appendChild(img); d.appendChild(f); document.body.appendChild(d);
    function go(i) { n = (i + shots.length) % shots.length; img.src = shots[n].dataset.shot; img.alt = $("img", shots[n]).alt; }
    d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
    d.addEventListener("keydown", function (e) { if (e.key === "ArrowRight") go(n + 1); if (e.key === "ArrowLeft") go(n - 1); });
    shots.forEach(function (b, i) { b.addEventListener("click", function () { go(i); d.showModal(); }); });
  })();
})();
