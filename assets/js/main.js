/* ELBRUS Fulfillment & Logistics — site scripts */
(function () {
  "use strict";

  var root = document.documentElement;
  var header = document.querySelector(".site-header");
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("main-nav");

  /* header state on scroll */
  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 20);
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* mobile menu */
  function closeMenu() {
    root.classList.remove("nav-open");
    if (toggle) toggle.setAttribute("aria-expanded", "false");
  }
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = root.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  if (nav) {
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeMenu();
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeMenu();
  });

  /* light / dark theme (dark is the default; choice is remembered) */
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  function applyTheme(t) {
    if (t === "light") root.dataset.theme = "light"; else delete root.dataset.theme;
    if (themeMeta) themeMeta.setAttribute("content", t === "light" ? "#f6f8f6" : "#060908");
  }
  applyTheme(root.dataset.theme);
  document.querySelectorAll(".theme-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = root.dataset.theme === "light" ? "dark" : "light";
      applyTheme(next);
      try { localStorage.setItem("elbrus-theme", next); } catch (err) {}
    });
  });

  /* remember language choice */
  document.querySelectorAll("[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () {
      try { localStorage.setItem("elbrus-lang", a.getAttribute("data-lang")); } catch (err) {}
    });
  });

  /* reveal on scroll */
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* only one FAQ open at a time */
  var faqs = document.querySelectorAll(".faq-list details");
  faqs.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (d.open) faqs.forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  /* year */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  /* quote form
     Until a backend / form service is connected, the request is handed to the
     visitor's e-mail app (mailto) so no lead is lost. Set data-endpoint on the
     form (e.g. a Formspree URL) to post it directly instead. */
  var form = document.getElementById("quote-form");
  if (!form) return;

  var status = form.querySelector(".form-status");

  function setError(field, on) {
    var wrap = field.closest(".field");
    if (wrap) wrap.classList.toggle("has-error", on);
  }

  function validate() {
    var ok = true;
    form.querySelectorAll("[required]").forEach(function (f) {
      var bad = f.type === "checkbox" ? !f.checked : !f.value.trim();
      if (!bad && f.type === "email") bad = !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value.trim());
      if (!bad && f.type === "tel") bad = f.value.replace(/\D/g, "").length < 7;
      setError(f, bad);
      if (bad && ok) { f.focus(); ok = false; }
    });
    return ok;
  }

  form.querySelectorAll("input, select, textarea").forEach(function (f) {
    f.addEventListener("input", function () { setError(f, false); });
    f.addEventListener("change", function () { setError(f, false); });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!validate()) return;

    var data = new FormData(form);
    var endpoint = form.getAttribute("data-endpoint");

    if (endpoint) {
      fetch(endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error("send failed");
          status.textContent = form.getAttribute("data-success");
          status.classList.add("is-visible");
          form.reset();
        })
        .catch(function () {
          status.textContent = form.getAttribute("data-error");
          status.classList.add("is-visible");
        });
      return;
    }

    var lines = [];
    form.querySelectorAll("[data-label]").forEach(function (f) {
      var v = f.tagName === "SELECT" ? f.options[f.selectedIndex].text : f.value;
      if (v && v.trim()) lines.push(f.getAttribute("data-label") + ": " + v.trim());
    });
    var to = form.getAttribute("data-mailto");
    var subject = form.getAttribute("data-subject") + " — " + (data.get("name") || "");
    window.location.href = "mailto:" + to + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));

    status.textContent = form.getAttribute("data-success");
    status.classList.add("is-visible");
  });
})();
