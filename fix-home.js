(function () {
  "use strict";

  function fixDuplicateH1() {
    const h1s = Array.from(document.querySelectorAll("h1"));
    if (h1s.length > 1) {
      h1s.forEach((el, idx) => {
        if (idx > 0 || el.textContent.trim().toLowerCase().includes("footlive pro")) {
          const span = document.createElement("span");
          span.className = el.className || "brand-title";
          span.innerHTML = el.innerHTML;
          el.replaceWith(span);
        }
      });
    }
    if (!document.querySelector("h1")) {
      const main = document.querySelector("main") || document.body;
      const h1 = document.createElement("h1");
      h1.id = "main-seo-title";
      h1.textContent = "Scores de football en direct, résultats et programme TV";
      h1.style.cssText = "font-size:1.35rem;font-weight:700;margin:12px 16px 6px;line-height:1.3;";
      main.insertBefore(h1, main.firstChild);
    }
  }

  function syncPageDates() {
    const now = new Date();
    const lang = document.documentElement.lang || "fr";
    const dayNum = now.getDate();

    const todayPrefix = {
      fr: "AUJ.",
      ar: "اليوم",
      en: "TODAY",
      es: "HOY",
      de: "HEUTE",
      it: "OGGI",
      nl: "VANDAAG"
    }[lang.slice(0, 2)] || "AUJ.";

    const badgeEl = document.getElementById("today-ribbon-badge");
    if (badgeEl) {
      badgeEl.textContent = `${todayPrefix} ${dayNum}`;
    }

    document.querySelectorAll("*").forEach((el) => {
      if (el.children.length === 0 && /^AUJ\.\s*\d{1,2}$/i.test(el.textContent.trim())) {
        el.textContent = `${todayPrefix} ${dayNum}`;
      }
    });

    const formattedDate = new Intl.DateTimeFormat(lang, {
      weekday: "long",
      day: "numeric",
      month: "long",
      year: "numeric"
    }).format(now);

    const headingEl = document.getElementById("dynamic-date-heading");
    if (headingEl) {
      headingEl.textContent = formattedDate;
    }

    document.querySelectorAll("h2, .date-title, [data-date-heading]").forEach((el) => {
      if (el.children.length === 0 && /(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+\d{1,2}\s+[a-zéûîôà]+\s+20\d{2}/i.test(el.textContent.trim())) {
        el.textContent = formattedDate;
      }
    });

    if (document.title && /\d{1,2}\s+[a-zéûîôà]+\s+20\d{2}/i.test(document.title)) {
      document.title = document.title.replace(/\d{1,2}\s+[a-zéûîôà]+\s+20\d{2}/i, formattedDate);
    }
  }

  function cleanErrorText(root = document.body) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    const nodesToClean = [];
    let node;
    while ((node = walker.nextNode())) {
      const trimmed = node.nodeValue.trim();
      if (trimmed === "Erreur" || trimmed === "Error" || trimmed === "Erreur de chargement") {
        nodesToClean.push(node);
      }
    }
    nodesToClean.forEach((n) => {
      if (n.parentElement) {
        n.parentElement.style.display = "none";
      }
      n.nodeValue = "";
    });
  }

  window.showLiveStatusMessage = function (message, isTemporary = true) {
    let banner = document.getElementById("live-status-banner");
    if (!banner) {
      banner = document.createElement("div");
      banner.id = "live-status-banner";
      banner.setAttribute("role", "status");
      banner.setAttribute("aria-live", "polite");
      banner.style.cssText = "background:#fff3cd;color:#664d03;padding:8px 14px;border-radius:6px;margin:8px 16px;font-size:0.9rem;";
      const main = document.querySelector("main") || document.body;
      main.insertBefore(banner, main.firstChild);
    }
    if (!message) {
      banner.hidden = true;
      banner.textContent = "";
      return;
    }
    banner.textContent = message;
    banner.hidden = false;
    if (isTemporary) {
      setTimeout(() => {
        banner.hidden = true;
      }, 6000);
    }
  };

  function init() {
    fixDuplicateH1();
    syncPageDates();
    cleanErrorText();

    const observer = new MutationObserver(() => {
      cleanErrorText();
      syncPageDates();
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
