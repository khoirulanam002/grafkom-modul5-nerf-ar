// Istiqlal AR Explainer -- viewer terpisah (Opsi 3, Modul 5).
// Struktur mengikuti pola ar_app Pak Amirul (model-viewer + hotspots JSON + panel info + toggle bahasa + quiz).
// Vanilla JS, tanpa build step.

(function () {
  "use strict";

  const viewer = document.getElementById("viewer");
  const infoPanel = document.getElementById("info-panel");
  const infoTitle = document.getElementById("info-title");
  const infoText = document.getElementById("info-text");
  const infoClose = document.getElementById("info-close");
  const langToggle = document.getElementById("lang-toggle");
  const quizToggle = document.getElementById("quiz-toggle");
  const quizBanner = document.getElementById("quiz-banner");
  const quizPrompt = document.getElementById("quiz-prompt");
  const quizTargetEl = document.getElementById("quiz-target");
  const quizScoreEl = document.getElementById("quiz-score");

  let lang = "id"; // default Indonesia
  let quizMode = false;
  let hotspots = [];
  let quizTarget = null;
  let quizScore = { correct: 0, attempts: 0 };
  let shownHotspot = null;

  function nameOf(h) { return (h.label && h.label[lang]) || h.id; }
  function titleOf(h) { return (h.title && h.title[lang]) || nameOf(h); }
  function bodyOf(h) { return (h.body && h.body[lang]) || ""; }

  function openPanel() {
    infoPanel.hidden = false;
    infoPanel.scrollIntoView({ block: "nearest" }); // hanya menggulir kalau panel belum terlihat utuh
  }

  function showInfo(hotspot) {
    shownHotspot = hotspot;
    infoTitle.textContent = titleOf(hotspot);
    infoText.textContent = bodyOf(hotspot);
    openPanel();
  }

  function hideInfo() {
    infoPanel.hidden = true;
    shownHotspot = null;
  }

  function updateQuizPrompt() {
    // keep the <strong id="quiz-target"> element intact
    quizPrompt.childNodes[0].textContent = lang === "id" ? "Ketuk bagian: " : "Tap the part named: ";
  }

  function pickNewQuizTarget() {
    if (hotspots.length === 0) return;
    const others = hotspots.filter((h) => h !== quizTarget);
    quizTarget = others[Math.floor(Math.random() * others.length)] || hotspots[0];
    quizTargetEl.textContent = nameOf(quizTarget);
    quizScoreEl.textContent = `${quizScore.correct}/${quizScore.attempts}`;
  }

  function handleHotspotClick(hotspot) {
    if (!quizMode) {
      showInfo(hotspot);
      return;
    }
    quizScore.attempts += 1;
    if (hotspot.id === quizTarget.id) {
      quizScore.correct += 1;
      infoTitle.textContent = lang === "id" ? "Benar!" : "Correct!";
      infoText.textContent = `${nameOf(hotspot)} — ${bodyOf(hotspot)}`;
    } else {
      infoTitle.textContent = lang === "id" ? "Belum tepat" : "Not quite";
      infoText.textContent = lang === "id"
        ? `Itu ${nameOf(hotspot)}. Yang dicari: ${nameOf(quizTarget)}.`
        : `That was ${nameOf(hotspot)}. Look for: ${nameOf(quizTarget)}.`;
    }
    openPanel();
    shownHotspot = null;
    pickNewQuizTarget();
  }

  function buildHotspotButton(hotspot, index) {
    const button = document.createElement("button");
    button.className = "hotspot";
    button.slot = hotspot.slot || `hotspot-${hotspot.id}`;
    button.dataset.position = hotspot.position;
    button.dataset.normal = hotspot.normal;
    button.dataset.visibilityAttribute = "visible";
    button.textContent = String(index + 1);
    button.setAttribute("aria-label", nameOf(hotspot));
    button.title = nameOf(hotspot);
    button.addEventListener("click", () => handleHotspotClick(hotspot));
    return button;
  }

  function loadHotspots() {
    fetch("assets/hotspots.json")
      .then((res) => {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then((data) => {
        hotspots = Array.isArray(data) ? data : (data.hotspots || []);
        hotspots.forEach((hotspot, i) => {
          viewer.appendChild(buildHotspotButton(hotspot, i));
        });
        pickNewQuizTarget();
      })
      .catch((err) => {
        console.error("Gagal memuat hotspots.json:", err);
        infoTitle.textContent = "Gagal memuat hotspot";
        infoText.textContent = "Pastikan dibuka lewat server (http://), bukan file://";
        infoPanel.hidden = false;
      });
  }

  langToggle.addEventListener("click", () => {
    lang = lang === "id" ? "en" : "id";
    langToggle.textContent = lang === "id" ? "EN / ID" : "ID / EN";
    updateQuizPrompt();
    if (quizTarget) quizTargetEl.textContent = nameOf(quizTarget);
    if (!infoPanel.hidden && shownHotspot) showInfo(shownHotspot);
    if (quizMode) {
      quizToggle.textContent = lang === "id" ? "Mode kuis: aktif" : "Quiz mode: on";
    } else {
      quizToggle.textContent = lang === "id" ? "Mode kuis: mati" : "Quiz mode: off";
    }
  });

  quizToggle.addEventListener("click", () => {
    quizMode = !quizMode;
    quizToggle.textContent = quizMode
      ? (lang === "id" ? "Mode kuis: aktif" : "Quiz mode: on")
      : (lang === "id" ? "Mode kuis: mati" : "Quiz mode: off");
    quizToggle.setAttribute("aria-pressed", String(quizMode));
    quizBanner.hidden = !quizMode;
    hideInfo();
    if (quizMode) {
      quizScore = { correct: 0, attempts: 0 };
      pickNewQuizTarget();
    }
  });

  infoClose.addEventListener("click", hideInfo);

  // Kalau AR terbuka di dalam Chrome (WebXR), HP hanya menampilkan isi <model-viewer>.
  // Panel dan banner kuis dipindah ke sana, lalu dikembalikan setelah AR ditutup.
  const page = infoPanel.parentElement;
  viewer.addEventListener("ar-status", (event) => {
    const status = event.detail.status;
    const parent = status === "session-started" || status === "object-placed" ? viewer : page;
    if (infoPanel.parentElement === parent) return;
    hideInfo();
    parent.append(infoPanel, quizBanner);
  });

  // script dimuat di akhir body, DOM sudah siap
  loadHotspots();
})();
