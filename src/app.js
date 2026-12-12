/* 병원 데모 템플릿 — 390px 모바일 우선 (framework 없음) */
(function () {
  "use strict";

  var cfg = window.__CLINIC__ || {};
  var DAYS = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
  var DAY_KO = { sun: "일", mon: "월", tue: "화", wed: "수", thu: "목", fri: "금", sat: "토" };

  /* ---------------- tracking hooks (GA4 + 자체 이벤트 로그) ---------------- */
  function track(name, params) {
    try {
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push(Object.assign({ event: name }, params || {}));
      if (window.gtag) window.gtag("event", name, params || {});
      var body = JSON.stringify({
        e: name,
        sid: cfg.id,
        t: cfg.hospitalType,
        p: params || {},
        path: location.pathname,
        ts: Date.now()
      });
      if (navigator.sendBeacon) {
        navigator.sendBeacon("/api/event", new Blob([body], { type: "application/json" }));
      }
    } catch (e) {}
  }
  window.__track = track;

  /* ---------------- 진료 상태 계산 (클라이언트 시각 기준) ---------------- */
  function toMin(hhmm) {
    var p = String(hhmm).split(":");
    return parseInt(p[0], 10) * 60 + parseInt(p[1], 10);
  }
  function fmt(m) {
    var h = Math.floor(m / 60), mm = m % 60;
    return (h < 10 ? "0" : "") + h + ":" + (mm < 10 ? "0" : "") + mm;
  }

  function todayState(now) {
    now = now || new Date();
    var key = DAYS[now.getDay()];
    var hours = cfg.hours || {};
    var today = hours[key];
    var mins = now.getHours() * 60 + now.getMinutes();

    if (!today) return { state: "off", label: "오늘 휴진", sub: cfg.closedNote || "", key: key };
    var open = toMin(today[0]), close = toMin(today[1]);
    var lunch = cfg.lunch;

    if (mins < open) {
      return { state: "closed", label: "진료 전", sub: "오늘 " + today[0] + " 시작", key: key };
    }
    if (lunch && mins >= toMin(lunch[0]) && mins < toMin(lunch[1])) {
      return { state: "lunch", label: "점심시간", sub: lunch[0] + "–" + lunch[1], key: key };
    }
    if (mins >= close) {
      return { state: "closed", label: "진료 종료", sub: "오늘 " + today[0] + "–" + today[1], key: key };
    }
    if (close - mins <= 10) {
      return { state: "open", label: "진료 중 · 마감 임박", sub: "접수 " + close + "까지", key: key };
    }
    return { state: "open", label: "진료 중", sub: "오늘 " + today[0] + "–" + today[1], key: key };
  }

  function paintStatus() {
    var s = todayState(new Date());
    document.querySelectorAll("[data-status]").forEach(function (el) {
      el.setAttribute("data-state", s.state);
      var label = el.querySelector("[data-status-label]");
      if (label) label.textContent = s.label;
      var dot = el.querySelector(".dot");
      if (dot) dot.classList.toggle("pulse", s.state === "open");
    });
    var sub = document.querySelector("[data-hours-sub]");
    if (sub && s.sub) sub.textContent = s.sub;

    // 오늘 요일 열 강조
    var idx = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"].indexOf(s.key);
    var order = ["mon", "tue", "wed", "thu", "fri", "sat"];
    var col = order.indexOf(s.key); // 표는 월~토 6열
    document.querySelectorAll("[data-col]").forEach(function (el, i) {
      if (i === col) el.classList.add("is-today");
    });
    document.querySelectorAll("[data-day-head]").forEach(function (el, i) {
      el.classList.toggle("is-today", i === col);
      el.setAttribute("aria-current", i === col ? "date" : "false");
    });
  }

  /* ---------------- 잠금 모달 ---------------- */
  var modal = document.getElementById("lock-modal");
  var lastFocus = null;

  function openModal(button) {
    if (!modal) return;
    lastFocus = document.activeElement;
    modal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    track("cta_locked_click", { button: button || "unknown" });
    var f = modal.querySelector("[data-modal-focus]");
    if (f) setTimeout(function () { f.focus(); }, 60);
  }
  function closeModal() {
    if (!modal) return;
    modal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }

  document.addEventListener("click", function (e) {
    var lock = e.target.closest("[data-lock]");
    if (lock) {
      e.preventDefault();
      openModal(lock.getAttribute("data-lock"));
      return;
    }
    if (e.target.closest("[data-modal-close]")) {
      e.preventDefault();
      closeModal();
    }
    if (e.target === modal) closeModal();
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && modal && modal.getAttribute("aria-hidden") === "false") closeModal();
  });

  /* ---------------- 메뉴 패널 ---------------- */
  var nav = document.getElementById("site-nav");
  var navBtn = document.getElementById("nav-toggle");
  function setNav(open) {
    if (!nav || !navBtn) return;
    nav.setAttribute("aria-hidden", open ? "false" : "true");
    navBtn.setAttribute("aria-expanded", open ? "true" : "false");
    navBtn.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
  }
  if (navBtn) {
    navBtn.addEventListener("click", function () {
      setNav(nav.getAttribute("aria-hidden") !== "false");
    });
  }
  if (nav) {
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) setNav(false);
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") setNav(false);
  });

  /* ---------------- 스크롤 상태 ---------------- */
  var head = document.querySelector(".site-head");
  function onScroll() {
    if (head) head.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });

  /* ---------------- 페이지 노출 애니메이션 ---------------- */
  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add("is-in");
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---------------- GA4 이벤트: 체류/스크롤 ---------------- */
  function initEngagement() {
    track("sample_view", { sample_id: cfg.id, hospital_type: cfg.hospitalType });
    var done75 = false;
    window.addEventListener("scroll", function () {
      if (done75) return;
      var h = document.documentElement;
      var ratio = (h.scrollTop + window.innerHeight) / h.scrollHeight;
      if (ratio >= 0.75) {
        done75 = true;
        track("scroll_75", { sample_id: cfg.id });
      }
    }, { passive: true });
    setTimeout(function () { track("time_30s", { sample_id: cfg.id }); }, 30000);
  }


  /* ---------------- 의료진 캐러셀 ---------------- */
  function initCarousels() {
    document.querySelectorAll("[data-carousel]").forEach(function (root) {
      var track = root.querySelector(".doc-track");
      var prev = root.querySelector("[data-carousel-prev]");
      var next = root.querySelector("[data-carousel-next]");
      var dotsBox = root.querySelector("[data-carousel-dots]");
      if (!track) return;

      function step() {
        var card = track.querySelector(".doc-card");
        if (!card) return track.clientWidth;
        var gap = parseFloat(getComputedStyle(track).columnGap || "10") || 10;
        return card.getBoundingClientRect().width + gap;
      }
      function pages() {
        return Math.max(1, Math.round((track.scrollWidth - track.clientWidth) / step()) + 1);
      }
      function buildDots() {
        if (!dotsBox) return;
        dotsBox.innerHTML = "";
        for (var i = 0; i < pages(); i++) {
          var b = document.createElement("button");
          b.className = "doc-dot" + (i === 0 ? " on" : "");
          b.type = "button";
          b.setAttribute("aria-label", (i + 1) + "번째 의료진으로 이동");
          (function (idx) {
            b.addEventListener("click", function () { stopAuto(); track.scrollTo({ left: idx * step(), behavior: "smooth" }); });
          })(i);
          dotsBox.appendChild(b);
        }
      }
      function sync() {
        var i = Math.round(track.scrollLeft / step());
        if (dotsBox) {
          Array.prototype.forEach.call(dotsBox.children, function (d, k) { d.classList.toggle("on", k === i); });
        }
        if (prev) prev.disabled = track.scrollLeft <= 4;
        if (next) next.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 4;
      }
      var timer = null;
      function stopAuto() { if (timer) { clearInterval(timer); timer = null; } }
      function startAuto() {
        stopAuto();
        timer = setInterval(function () {
          var max = track.scrollWidth - track.clientWidth;
          if (track.scrollLeft >= max - 4) track.scrollTo({ left: 0, behavior: "smooth" });
          else track.scrollBy({ left: step(), behavior: "smooth" });
        }, 4800);
      }
      if (prev) prev.addEventListener("click", function () { stopAuto(); track.scrollBy({ left: -step(), behavior: "smooth" }); });
      if (next) next.addEventListener("click", function () { stopAuto(); track.scrollBy({ left: step(), behavior: "smooth" }); });
      track.addEventListener("scroll", sync, { passive: true });
      ["pointerdown", "touchstart", "wheel"].forEach(function (ev) {
        track.addEventListener(ev, stopAuto, { passive: true });
      });
      window.addEventListener("resize", function () { buildDots(); sync(); });
      buildDots();
      sync();
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      if (window.matchMedia("(hover: none)").matches || window.innerWidth < 760) startAuto();
    });
  }

  function boot() {
    paintStatus();
    onScroll();
    initReveal();
    initCarousels();
    initEngagement();
    // 상태 배지는 1분마다 다시 계산
    setInterval(paintStatus, 60000);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
