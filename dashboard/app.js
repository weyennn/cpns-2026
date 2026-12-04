/* Peta Formasi CPNS 2026 - Interactive Dashboard Logic */
(function () {
  "use strict";

  var state = {
    data: null,
    agencyMap: {},
    searchBlob: [],
    filtered: [],
    page: 1,
    pageSize: 25,
    chartScope: "all",
    chartDim: "jenjang",
    compareSkb: "all",
    trackerFilter: "all",
    favs: {},
    onlyFavs: false,
    lastFocused: null,
    filters: {
      q: "",
      agency: "all",
      jenjang: "all",
      jalur: "all",
      lokasi: "all",
      prov: "all",
      skb: "all",
      ipk: "all",
      sort: "total_desc"
    }
  };

  var fmt = new Intl.NumberFormat("id-ID");

  function $(id) {
    return document.getElementById(id);
  }

  function esc(str) {
    if (str === null || str === undefined) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatSalary(pair) {
    if (!pair || (!pair[0] && !pair[1])) return "Lihat di SSCASN";
    var lo = pair[0] ? "Rp" + (pair[0] / 1000000).toFixed(2).replace(".", ",") + " jt" : "";
    var hi = pair[1] ? "Rp" + (pair[1] / 1000000).toFixed(2).replace(".", ",") + " jt" : "";
    if (lo && hi && lo !== hi) return lo + " - " + hi;
    return lo || hi;
  }

  function formatQuotaBreakdown(c) {
    if (c[4] > 0) return "Belum dipecah (SK): " + fmt.format(c[4]);
    var parts = [];
    if (c[0] > 0) parts.push("U " + fmt.format(c[0]));
    if (c[1] > 0) parts.push("CL " + fmt.format(c[1]));
    if (c[2] > 0) parts.push("Dis " + fmt.format(c[2]));
    if (c[3] > 0) parts.push("Papua " + fmt.format(c[3]));
    return parts.join(" | ");
  }

  /* Theme & Mobile Menu */
  function initTheme() {
    var btn = $("theme-toggle");
    var qBtn = $("quick-theme-toggle");
    var metaTheme = document.querySelector('meta[name="theme-color"]');
    function syncBtn() {
      var isDark = document.documentElement.getAttribute("data-theme") === "dark";
      if (btn) {
        btn.setAttribute("aria-pressed", String(isDark));
        btn.textContent = isDark ? "Aktifkan Mode Terang" : "Aktifkan Mode Gelap";
      }
      if (qBtn) {
        qBtn.setAttribute("aria-pressed", String(isDark));
        qBtn.textContent = isDark ? "Terang" : "Gelap";
      }
      if (metaTheme) {
        metaTheme.setAttribute("content", isDark ? "#121311" : "#F1F3EF");
      }
    }
    function toggleTheme() {
      var isDark = document.documentElement.getAttribute("data-theme") === "dark";
      if (isDark) {
        document.documentElement.removeAttribute("data-theme");
        try { localStorage.setItem("cpns2026-theme", "light"); } catch (e) {}
      } else {
        document.documentElement.setAttribute("data-theme", "dark");
        try { localStorage.setItem("cpns2026-theme", "dark"); } catch (e) {}
      }
      syncBtn();
    }
    syncBtn();
    if (btn) btn.addEventListener("click", toggleTheme);
    if (qBtn) qBtn.addEventListener("click", toggleTheme);
  }

  function initMobileMenu() {
    var toggle = $("menu-toggle");
    var closeBtn = $("drawer-close");
    var side = $("sidebar");
    var scrim = $("scrim");
    function setOpen(open) {
      if (toggle) {
        toggle.setAttribute("aria-expanded", String(open));
        toggle.textContent = open ? "Tutup" : "Menu";
      }
      if (side) side.classList.toggle("is-open", open);
      if (scrim) scrim.hidden = !open;
    }
    if (toggle) {
      toggle.addEventListener("click", function () {
        setOpen(!side.classList.contains("is-open"));
      });
    }
    if (closeBtn) {
      closeBtn.addEventListener("click", function () {
        setOpen(false);
        if (toggle) toggle.focus();
      });
    }
    if (scrim) scrim.addEventListener("click", function () { setOpen(false); });
    if (side) {
      side.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () { setOpen(false); });
      });
    }
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && side && side.classList.contains("is-open")) {
        setOpen(false);
        if (toggle) toggle.focus();
      }
    });
  }

  /* Pages: one visible group of sections per sidebar item */
  var PAGES = {
    "ringkasan": { title: "Ringkasan", ids: ["ringkasan"] },
    "cari-formasi": { title: "Cari Formasi", ids: ["cari-formasi"] },
    "analisis": { title: "Analitik", ids: ["analisis"] },
    "instansi": { title: "Instansi & Jadwal", ids: ["perbandingan", "status-jadwal"] },
    "pengaturan": { title: "Pengaturan", ids: ["pengaturan"] }
  };
  var currentPage = null;

  function pageForId(id) {
    for (var k in PAGES) {
      if (PAGES[k].ids.indexOf(id) !== -1) return k;
    }
    return "ringkasan";
  }

  function routeFromHash() {
    var id = decodeURIComponent((location.hash || "").replace(/^#/, "")) || "ringkasan";
    var page = PAGES[id] ? id : pageForId(id);
    if (page !== currentPage) {
      currentPage = page;
      document.querySelectorAll(".page-section").forEach(function (sec) {
        sec.hidden = PAGES[page].ids.indexOf(sec.id) === -1;
      });
      document.querySelectorAll(".side-nav a, .top-nav a").forEach(function (a) {
        if (a.getAttribute("data-nav") === page) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
      $("topbar-title").textContent = PAGES[page].title;
      document.title = PAGES[page].title + " | Peta Formasi CPNS 2026";
      if (PAGES[id] || (PAGES[page] && PAGES[page].ids[0] === id)) {
        window.scrollTo({ top: 0, behavior: "auto" });
        if (typeof requestAnimationFrame === "function") {
          requestAnimationFrame(function () { window.scrollTo({ top: 0, behavior: "auto" }); });
        }
      }
    }
    var target = document.getElementById(id);
    if (target && !PAGES[id] && PAGES[page].ids[0] !== id && id !== page) {
      target.scrollIntoView({ behavior: "auto" });
    }
  }

  function routeTo(id) {
    if (location.hash === "#" + id) routeFromHash();
    else location.hash = "#" + id;
  }

  function initPages() {
    window.addEventListener("hashchange", routeFromHash);
    routeFromHash();
    $("topbar-search").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = $("topbar-q").value.trim();
      routeTo("cari-formasi");
      $("f-query").value = q;
      $("f-query").dispatchEvent(new Event("input", { bubbles: true }));
    });
  }

  function renderDeadlines(list) {
    var box = $("deadline-list");
    if (!box || !list || !list.length) return;
    var months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
    var now = new Date();
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var foundActive = false;
    box.innerHTML = list.map(function (d, idx) {
      var p = d.date.split("-");
      var dt = new Date(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10));
      var days = Math.round((dt - today) / 86400000);
      var left = days > 0 ? fmt.format(days) + " hari lagi" : (days === 0 ? "Hari ini" : "Sudah lewat");
      var cls = ["course-node"];
      if (idx === list.length - 1) cls.push("cp-finish");
      if (days < 0) {
        cls.push("is-past");
      } else {
        if (!foundActive) {
          cls.push("is-active");
          foundActive = true;
        }
        if (days <= 7) cls.push("is-soon");
      }
      return '<li class="' + cls.join(" ") + '">' +
        '<div class="cp-rail">' +
          '<span class="cp-badge num">' + (idx + 1) + '</span>' +
          '<span class="dl-left num">' + left + '</span>' +
        '</div>' +
        '<div class="course-card">' +
          '<span class="dl-label">' + esc(d.label) + '</span>' +
          '<span class="dl-date num">' + dt.getDate() + " " + months[dt.getMonth()] + " " + dt.getFullYear() + '</span>' +
        '</div>' +
      '</li>';
    }).join("");
  }

  function renderOverview() {
    renderDeadlines(state.data.meta.deadlines);
    var gen = $("doc-general");
    if (gen) gen.innerHTML = "<h4>Dokumen acuan</h4>" + docList("_umum");
    var d = state.data, m = d.meta, ags = d.agencies;
    var groups = [
      { key: "lengkap", label: "Pengumuman lengkap", color: "var(--st-ok)", n: 0 },
      { key: "menunggu", label: "Menunggu pengumuman", color: "var(--st-wait-fill)", n: 0 },
      { key: "lain", label: "Sebagian / SK / info awal", color: "var(--st-other)", n: 0 }
    ];
    ags.forEach(function (a) {
      var g = groups[a.status === "lengkap" ? 0 : (a.status === "menunggu" ? 1 : 2)];
      g.n += 1;
    });
    var total = ags.length;
    $("ov-agencies").textContent = fmt.format(total);
    $("ov-rows").textContent = fmt.format(d.formations.length);
    $("ov-complete").textContent = fmt.format(groups[0].n);
    $("ov-pct").textContent = ((m.capturedTotal / m.nationalTargetTotal) * 100).toFixed(1).replace(".", ",") + "%";
    $("set-agencies").textContent = fmt.format(total);
    $("set-rows").textContent = fmt.format(d.formations.length);
    if ($("set-updated")) $("set-updated").textContent = m.updatedLabel;
    if ($("sec-finder-desc")) {
      $("sec-finder-desc").textContent =
        "Saring " + fmt.format(d.formations.length) + " rincian penempatan dari " + m.capturedAgenciesNumeric +
        " instansi berangka berdasarkan jurusan, jenjang, instansi, jalur kebutuhan, wilayah, provinsi, batas IPK, dan skema SKB.";
    }

    var withDataCount = ags.filter(function (a) { return a.totalFormasi > 0; }).length;
    var exKhCount = ags.filter(function (a) { return a.totalFormasi > 0 && a.id !== "kemenhut"; }).length;
    if ($("scope-all")) $("scope-all").textContent = "Semua (" + withDataCount + " Instansi)";
    if ($("scope-ex-kh")) $("scope-ex-kh").textContent = "Tanpa Kemenhut (" + exKhCount + " Instansi)";

    var catCount = ags.filter(function (a) { return a.totalFormasi > 0 && a.skbCategory === "cat_saja"; }).length;
    var tambCount = ags.filter(function (a) { return a.totalFormasi > 0 && (a.skbCategory === "tambahan" || a.skbCategory === "campuran"); }).length;
    document.querySelectorAll("[data-compare-skb]").forEach(function (btn) {
      var k = btn.getAttribute("data-compare-skb");
      if (k === "all") btn.textContent = "Semua (" + withDataCount + " Instansi)";
      else if (k === "cat_saja") btn.textContent = "SKB CAT Saja (" + catCount + ")";
      else if (k === "tambahan") btn.textContent = "Ada SKB Tambahan (" + tambCount + ")";
    });

    document.querySelectorAll("[data-tracker-filter]").forEach(function (btn) {
      var k = btn.getAttribute("data-tracker-filter");
      if (k === "all") btn.textContent = "Semua (" + total + ")";
      else if (k === "lengkap") btn.textContent = "Lengkap (" + groups[0].n + ")";
      else if (k === "parsial") btn.textContent = "Parsial / Info (" + groups[2].n + ")";
      else if (k === "menunggu") btn.textContent = "Menunggu (" + groups[1].n + ")";
    });

    $("ov-donut").innerHTML = groups.map(function (g) {
      return '<span style="width:' + ((g.n / total) * 100).toFixed(2) + '%;background:' + g.color + '"></span>';
    }).join("");
    $("ov-legend").innerHTML = groups.map(function (g) {
      return '<li><span class="dot" style="background:' + g.color + '"></span><span class="lg-label">' + g.label + '</span><span class="num lg-n">' + g.n + '</span><span class="num lg-pct">' + ((g.n / total) * 100).toFixed(1).replace(".", ",") + "%</span></li>";
    }).join("");
  }

  /* Data Loading */
  function loadData() {
    $("state-loading").hidden = false;
    $("state-error").hidden = true;
    $("state-empty").hidden = true;
    $("results-container").hidden = true;

    fetch("data/cpns2026.json")
      .then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then(function (data) {
        state.data = data;
        populateProvinces(data.formations);
        state.favs = storeGet(STORE.favs, {});
        pruneFavs(data.formations);
        updateFavsButton();
        updateProfileNote();
        state.agencyMap = {};
        data.agencies.forEach(function (a) {
          state.agencyMap[a.id] = a;
        });

        // Precompute lowercase search blobs for instant filtering across 5,000+ rows
        var qs = data.qualSets;
        var qLower = qs.map(function (arr) {
          return arr.join(" ; ").toLowerCase();
        });
        state.searchBlob = data.formations.map(function (r) {
          var ag = state.agencyMap[r.a];
          return (
            (ag ? ag.shortName + " " + ag.name : r.a) +
            " " + r.j +
            " " + r.u +
            " " + r.lv.join(" ") +
            " " + qLower[r.q] +
            " " + (r.n || "")
          ).toLowerCase();
        });

        hydrateMasthead();
        renderOverview();
        populateAgencyFilter();
        renderCharts();
        renderComparison();
        renderTrackerAndSchedule();
        applyFilters();
      })
      .catch(function (err) {
        $("state-loading").hidden = true;
        $("state-error").hidden = false;
        $("error-message").textContent =
          "Tidak dapat memuat data/cpns2026.json (" + err.message + "). Buka halaman melalui server web lokal atau Cloudflare Worker, lalu tekan Muat Ulang Data.";
      });
  }

  function hydrateMasthead() {
    var m = state.data.meta;
    var ags = state.data.agencies;
    var pct = Math.min(100, (m.capturedTotal / m.nationalTargetTotal) * 100);
    var nLen = ags.filter(function (a) { return a.status === "lengkap"; }).length;
    var nWait = ags.filter(function (a) { return a.status === "menunggu"; }).length;
    var nPart = ags.length - nLen - nWait;
    $("ledger-date").textContent = m.updatedLabel;
    $("stat-captured").textContent = fmt.format(m.capturedTotal);
    $("stat-target").textContent = fmt.format(m.nationalTargetTotal);
    $("national-progress-fill").style.width = pct.toFixed(1) + "%";
    $("national-progress-bar").setAttribute("aria-valuenow", pct.toFixed(1));
    $("stat-agency-coverage").textContent =
      pct.toFixed(1).replace(".", ",") +
      "% dari target nasional | " +
      m.capturedAgenciesNumeric +
      " dari " +
      m.nationalTotalAgencies +
      " instansi pusat berangka (" + nLen + " lengkap, " + nPart + " parsial/SK, " + nWait + " menunggu).";

    $("stat-umum").textContent = fmt.format(m.totals.umum);
    $("stat-papua").textContent = fmt.format(m.totals.papua);
    $("stat-disabilitas").textContent = fmt.format(m.totals.disabilitas);
    $("stat-cumlaude").textContent = fmt.format(m.totals.cumlaude);
    $("stat-unsplit").textContent = fmt.format(m.totals.belumDipecah);
  }

  function populateAgencyFilter() {
    var sel = $("f-agency");
    sel.innerHTML = '<option value="all">Semua Instansi (' + state.data.meta.capturedAgenciesNumeric + ' terdata)</option>';
    state.data.agencies
      .filter(function (a) { return a.totalFormasi > 0; })
      .sort(function (a, b) { return b.totalFormasi - a.totalFormasi; })
      .forEach(function (a) {
        var opt = document.createElement("option");
        opt.value = a.id;
        opt.textContent = a.shortName + " (" + fmt.format(a.totalFormasi) + ")";
        sel.appendChild(opt);
      });
  }

  /* Favorit dan filter tersimpan: disimpan di browser (localStorage), tanpa akun */
  var STORE = { favs: "cpns2026.favs", profile: "cpns2026.profile" };
  var FLAG_TEXT = {
    lokasi: "Lokasi dikelompokkan otomatis dari nama unit; cek di SSCASN.",
    kualifikasi: "Daftar prodi diambil dari baris lain untuk jabatan yang sama karena selnya kosong di tabel; cek di SSCASN.",
    sertifikat: "Lampiran tidak merinci prodi untuk guru; syaratnya sertifikat pendidik yang linier dengan mata pelajaran. Cek di SSCASN."
  };

  function storeGet(key, fallback) {
    try {
      var v = window.localStorage.getItem(key);
      return v ? JSON.parse(v) : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function storeSet(key, val) {
    try {
      window.localStorage.setItem(key, JSON.stringify(val));
      return true;
    } catch (e) {
      return false;
    }
  }

  function defaultFilters() {
    return { q: "", agency: "all", jenjang: "all", jalur: "all", lokasi: "all", prov: "all", skb: "all", ipk: "all", sort: "total_desc" };
  }

  function favKey(r) {
    return r.a + "|" + r.j + "|" + r.u + "|" + r.c.join(",");
  }

  function pruneFavs(rows) {
    // Buang favorit yang barisnya sudah tidak ada setelah data diperbarui
    var live = {};
    rows.forEach(function (r) { live[favKey(r)] = true; });
    var changed = false;
    Object.keys(state.favs).forEach(function (k) {
      if (!live[k]) {
        delete state.favs[k];
        changed = true;
      }
    });
    if (changed) storeSet(STORE.favs, state.favs);
  }

  function starSvg(on) {
    return '<svg viewBox="0 0 20 20" width="16" height="16" fill="' + (on ? "currentColor" : "none") + '" stroke="currentColor" stroke-width="1.75" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M10 2.5l2.3 4.7 5.2.8-3.8 3.6.9 5.2L10 14.3l-4.6 2.5.9-5.2-3.8-3.6 5.2-.8z"/>' +
    '</svg>';
  }

  function starBtn(idx, r) {
    var on = !!state.favs[favKey(r)];
    return '<button type="button" class="btn-star' + (on ? " is-on" : "") + '" data-fav-idx="' + idx + '" aria-pressed="' + on + '" aria-label="' +
      (on ? "Hapus dari favorit" : "Simpan ke favorit") + '" title="' + (on ? "Hapus dari favorit" : "Simpan ke favorit") + '">' + starSvg(on) + "</button>";
  }

  function checkBadge(r) {
    if (!r.f || !r.f.length) return "";
    var tip = r.f.map(function (k) { return FLAG_TEXT[k] || k; }).join(" ");
    return '<span class="tag tag-check" title="' + esc(tip) + '">Perlu dicek</span>';
  }

  function updateFavsButton() {
    var btn = $("btn-favs-toggle");
    if (!btn) return;
    var n = Object.keys(state.favs).length;
    btn.textContent = "Favorit (" + n + ")";
    btn.classList.toggle("is-active", state.onlyFavs);
    btn.setAttribute("aria-pressed", String(state.onlyFavs));
  }

  function refreshStarButtons() {
    var rows = state.data.formations;
    document.querySelectorAll("[data-fav-idx]").forEach(function (el) {
      var r = rows[parseInt(el.getAttribute("data-fav-idx"), 10)];
      var on = !!state.favs[favKey(r)];
      el.classList.toggle("is-on", on);
      el.setAttribute("aria-pressed", String(on));
      el.setAttribute("aria-label", on ? "Hapus dari favorit" : "Simpan ke favorit");
      el.title = on ? "Hapus dari favorit" : "Simpan ke favorit";
      el.innerHTML = starSvg(on);
    });
  }

  function toggleFav(idx) {
    var r = state.data.formations[idx];
    var k = favKey(r);
    if (state.favs[k]) delete state.favs[k];
    else state.favs[k] = 1;
    storeSet(STORE.favs, state.favs);
    updateFavsButton();
    if (state.onlyFavs) applyFilters();
    else refreshStarButtons();
  }

  function profileText(p) {
    var parts = [];
    if (p.q) parts.push('"' + p.q + '"');
    if (p.agency && p.agency !== "all" && state.agencyMap[p.agency]) parts.push(state.agencyMap[p.agency].shortName);
    if (p.jenjang && p.jenjang !== "all") parts.push(p.jenjang);
    if (p.jalur && p.jalur !== "all") {
      parts.push({ umum: "Umum", cumlaude: "Cum Laude", disabilitas: "Disabilitas", papua: "Putra/i Papua", belumDipecah: "Belum Dipecah" }[p.jalur] || p.jalur);
    }
    if (p.lokasi && p.lokasi !== "all") parts.push(p.lokasi);
    if (p.prov && p.prov !== "all") parts.push(p.prov);
    return parts.length ? parts.join(" \u00b7 ") : "tanpa filter";
  }

  function updateProfileNote(msg) {
    var el = $("profile-note");
    var applyBtn = $("btn-profile-apply");
    var saved = storeGet(STORE.profile, null);
    if (applyBtn) applyBtn.disabled = !saved;
    if (!el) return;
    el.textContent = msg || (saved ? "Filter tersimpan: " + profileText(saved) : "Belum ada filter tersimpan.");
  }

  function applyProfile() {
    var p = storeGet(STORE.profile, null);
    if (!p) {
      updateProfileNote("Belum ada filter tersimpan. Atur filter dulu lalu klik Simpan Filter.");
      return;
    }
    var f = defaultFilters();
    Object.keys(p).forEach(function (k) {
      if (k in f && k !== "sort") f[k] = p[k];
    });
    f.sort = state.filters.sort;
    state.filters = f;
    state.onlyFavs = false;
    setFilterControls();
    applyFilters();
  }

  function saveProfile() {
    var f = state.filters;
    var p = { q: f.q.trim(), agency: f.agency, jenjang: f.jenjang, jalur: f.jalur, lokasi: f.lokasi, prov: f.prov, skb: f.skb, ipk: f.ipk };
    var ok = storeSet(STORE.profile, p);
    updateProfileNote(ok ? "Filter tersimpan: " + profileText(p) : "Gagal menyimpan: browser memblokir penyimpanan lokal.");
  }

  function setFilterControls() {
    var f = state.filters;
    $("f-query").value = f.q;
    $("f-agency").value = f.agency;
    $("f-jenjang").value = f.jenjang;
    $("f-jalur").value = f.jalur;
    $("f-lokasi").value = f.lokasi;
    $("f-prov").value = f.prov;
    $("f-skb").value = f.skb;
    $("f-ipk").value = f.ipk;
    $("f-sort").value = f.sort;
    updateFavsButton();
  }

  /* Filtering & Sorting */
  function applyFilters() {
    if (!state.data) return;
    var f = state.filters;
    var tokens = f.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var rows = state.data.formations;
    var blobs = state.searchBlob;
    var agMap = state.agencyMap;

    var matched = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (f.agency !== "all" && r.a !== f.agency) continue;
      if (f.jenjang !== "all" && r.lv.indexOf(f.jenjang) === -1) continue;
      if (f.lokasi !== "all" && r.l !== f.lokasi) continue;
      if (f.prov !== "all" && r.p !== f.prov) continue;
      if (state.onlyFavs && !state.favs[favKey(r)]) continue;

      if (f.jalur === "umum" && r.c[0] <= 0) continue;
      if (f.jalur === "cumlaude" && r.c[1] <= 0) continue;
      if (f.jalur === "disabilitas" && r.c[2] <= 0) continue;
      if (f.jalur === "papua" && r.c[3] <= 0) continue;
      if (f.jalur === "belumDipecah" && r.c[4] <= 0) continue;

      var ag = agMap[r.a];
      if (f.skb !== "all" && ag.skbCategory !== f.skb) continue;

      if (f.ipk === "2.75" && ag.minIpk !== null && ag.minIpk > 2.75) continue;
      if (f.ipk === "3.00" && ag.minIpk !== null && ag.minIpk > 3.00) continue;
      if (f.ipk === "none" && ag.minIpk !== null && r.lv.indexOf("SLTA/SMK") === -1) continue;

      if (tokens.length > 0) {
        var blob = blobs[i];
        var ok = true;
        for (var t = 0; t < tokens.length; t++) {
          if (blob.indexOf(tokens[t]) === -1) {
            ok = false;
            break;
          }
        }
        if (!ok) continue;
      }

      matched.push(i);
    }

    // Sort indices
    if (f.sort === "total_desc") {
      var colIdx = f.jalur === "umum" ? 0 : f.jalur === "cumlaude" ? 1 : f.jalur === "disabilitas" ? 2 : f.jalur === "papua" ? 3 : f.jalur === "belumDipecah" ? 4 : 5;
      matched.sort(function (ia, ib) {
        var diff = rows[ib].c[colIdx] - rows[ia].c[colIdx];
        if (diff !== 0) return diff;
        return rows[ib].c[5] - rows[ia].c[5];
      });
    } else if (f.sort === "agency_asc") {
      matched.sort(function (ia, ib) {
        var a1 = agMap[rows[ia].a].shortName;
        var a2 = agMap[rows[ib].a].shortName;
        return a1.localeCompare(a2, "id") || rows[ia].j.localeCompare(rows[ib].j, "id");
      });
    } else if (f.sort === "jabatan_asc") {
      matched.sort(function (ia, ib) {
        return rows[ia].j.localeCompare(rows[ib].j, "id");
      });
    } else if (f.sort === "salary_desc") {
      matched.sort(function (ia, ib) {
        var s1 = rows[ia].s ? (rows[ia].s[1] || rows[ia].s[0] || 0) : 0;
        var s2 = rows[ib].s ? (rows[ib].s[1] || rows[ib].s[0] || 0) : 0;
        return s2 - s1 || rows[ib].c[5] - rows[ia].c[5];
      });
    }

    state.filtered = matched;
    state.page = 1;
    syncQuickChips();
    renderActiveFilterTags();
    renderResults();
  }

  function syncQuickChips() {
    var cur = state.filters.q.trim().toLowerCase();
    document.querySelectorAll("#quick-prodi-chips .chip-btn").forEach(function (btn) {
      var val = btn.getAttribute("data-query").toLowerCase();
      btn.classList.toggle("is-active", cur === val);
    });
  }

  function renderActiveFilterTags() {
    var box = $("active-filters");
    var f = state.filters;
    var tags = [];
    if (f.q.trim()) tags.push({ key: "q", label: "Kata kunci: " + f.q.trim() });
    if (f.agency !== "all") tags.push({ key: "agency", label: "Instansi: " + state.agencyMap[f.agency].shortName });
    if (f.jenjang !== "all") tags.push({ key: "jenjang", label: "Jenjang: " + f.jenjang });
    if (f.jalur !== "all") {
      var jl = { umum: "Umum", cumlaude: "Cum Laude", disabilitas: "Disabilitas", papua: "Putra/i Papua", belumDipecah: "Belum Dipecah (SK)" }[f.jalur];
      tags.push({ key: "jalur", label: "Jalur: " + jl });
    }
    if (f.lokasi !== "all") tags.push({ key: "lokasi", label: "Wilayah: " + f.lokasi });
    if (f.prov !== "all") tags.push({ key: "prov", label: "Provinsi: " + f.prov });
    if (state.onlyFavs) tags.push({ key: "favs", label: "Hanya favorit" });
    if (f.skb !== "all") {
      var sl = { cat_saja: "SKB CAT Saja", campuran: "SKB Campuran", tambahan: "Ada SKB Tambahan", belum_rilis: "SKB Menunggu" }[f.skb];
      tags.push({ key: "skb", label: sl });
    }
    if (f.ipk !== "all") tags.push({ key: "ipk", label: "IPK: " + f.ipk });

    if (tags.length === 0) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }

    box.hidden = false;
    box.innerHTML = tags.map(function (t) {
      return '<button type="button" class="active-tag" data-clear-key="' + esc(t.key) + '" aria-label="Hapus filter ' + esc(t.label) + '">' + esc(t.label) + ' &times;</button>';
    }).join("");
  }

  function renderResults() {
    $("state-loading").hidden = true;
    $("state-error").hidden = true;

    var rows = state.data.formations;
    var qs = state.data.qualSets;
    var agMap = state.agencyMap;
    var totalRows = state.filtered.length;

    // Aggregate totals on filtered set
    var sumTotal = 0, sumU = 0, sumCL = 0, sumD = 0, sumP = 0, sumUn = 0;
    var agSet = {};
    for (var i = 0; i < totalRows; i++) {
      var rec = rows[state.filtered[i]];
      sumU += rec.c[0];
      sumCL += rec.c[1];
      sumD += rec.c[2];
      sumP += rec.c[3];
      sumUn += rec.c[4];
      sumTotal += rec.c[5];
      agSet[rec.a] = true;
    }
    var agCount = Object.keys(agSet).length;

    var jalurNote = "";
    if (state.filters.jalur === "umum") jalurNote = " | Kuota Umum: " + fmt.format(sumU);
    else if (state.filters.jalur === "cumlaude") jalurNote = " | Kuota Cum Laude: " + fmt.format(sumCL);
    else if (state.filters.jalur === "disabilitas") jalurNote = " | Kuota Disabilitas: " + fmt.format(sumD);
    else if (state.filters.jalur === "papua") jalurNote = " | Kuota Putra/i Papua: " + fmt.format(sumP);
    else if (state.filters.jalur === "belumDipecah") jalurNote = " | Belum Dipecah: " + fmt.format(sumUn);

    $("result-summary").textContent =
      "Ditemukan " + fmt.format(totalRows) + " rincian (" + fmt.format(sumTotal) + " total formasi) pada " + agCount + " instansi" + jalurNote;

    if (totalRows === 0) {
      $("state-empty").hidden = false;
      $("results-container").hidden = true;
      return;
    }

    $("state-empty").hidden = true;
    $("results-container").hidden = false;

    var totalPages = Math.max(1, Math.ceil(totalRows / state.pageSize));
    if (state.page > totalPages) state.page = totalPages;
    var start = (state.page - 1) * state.pageSize;
    var end = Math.min(totalRows, start + state.pageSize);

    var tbHtml = [];
    var cardsHtml = [];

    for (var k = start; k < end; k++) {
      var idx = state.filtered[k];
      var r = rows[idx];
      var ag = agMap[r.a];
      var quals = qs[r.q];
      var qPreview = quals.slice(0, 4).join("; ") + (quals.length > 4 ? " (+" + (quals.length - 4) + " prodi lainnya)" : "");
      var lvTags = r.lv.map(function (lv) { return '<span class="tag">' + esc(lv) + '</span>'; }).join("");
      var skbBadge = ag.skbCategory === "cat_saja" ? '<span class="tag tag-ok">SKB CAT Saja</span>' : "";
      var unsplitBadge = r.c[4] > 0 ? '<span class="tag tag-partial">SK Belum Dipecah</span>' : "";
      var checkB = checkBadge(r);

      var focusSeat = r.c[5];
      if (state.filters.jalur === "umum") focusSeat = r.c[0];
      else if (state.filters.jalur === "cumlaude") focusSeat = r.c[1];
      else if (state.filters.jalur === "disabilitas") focusSeat = r.c[2];
      else if (state.filters.jalur === "papua") focusSeat = r.c[3];
      else if (state.filters.jalur === "belumDipecah") focusSeat = r.c[4];

      var seatSuffix = state.filters.jalur !== "all" ? '<span class="quota-breakdown">Total baris: ' + fmt.format(r.c[5]) + '</span>' : "";

      tbHtml.push(
        '<tr>' +
          '<td><span class="cell-agency">' + esc(ag.shortName) + '</span><span class="cell-sub">' + esc(r.l) + '</span>' + (skbBadge ? '<div class="tag-row" style="margin-top:6px">' + skbBadge + '</div>' : '') + (unsplitBadge ? '<div class="tag-row" style="margin-top:6px">' + unsplitBadge + '</div>' : '') + (checkB ? '<div class="tag-row" style="margin-top:6px">' + checkB + '</div>' : '') + '</td>' +
          '<td><span class="cell-job">' + esc(r.j) + '</span><span class="cell-unit">' + esc(r.u) + '</span></td>' +
          '<td><div class="tag-row">' + lvTags + '</div><div class="qual-preview">' + esc(qPreview) + '</div></td>' +
          '<td class="col-num"><span class="quota-main num">' + fmt.format(focusSeat) + '</span><span class="quota-breakdown num">' + esc(formatQuotaBreakdown(r.c)) + '</span>' + seatSuffix + '</td>' +
          '<td class="col-act"><div class="act-row">' + starBtn(idx, r) + '<button type="button" class="btn btn-outline btn-compact" data-detail-idx="' + idx + '">Rincian</button></div></td>' +
        '</tr>'
      );

      cardsHtml.push(
        '<article class="m-card">' +
          '<div class="m-card-top">' +
            '<div><span class="cell-agency">' + esc(ag.shortName) + '</span><span class="cell-sub">' + esc(r.l) + '</span></div>' +
            '<div class="col-num"><span class="quota-main num">' + fmt.format(focusSeat) + '</span><span class="quota-breakdown num">' + esc(formatQuotaBreakdown(r.c)) + '</span></div>' +
          '</div>' +
          '<div><span class="cell-job">' + esc(r.j) + '</span><span class="cell-unit">' + esc(r.u) + '</span></div>' +
          '<div class="tag-row">' + lvTags + skbBadge + unsplitBadge + checkB + '</div>' +
          '<div class="qual-preview">' + esc(qPreview) + '</div>' +
          '<div class="m-card-actions">' + starBtn(idx, r) + '<button type="button" class="btn btn-outline" data-detail-idx="' + idx + '">Lihat Rincian &amp; Daftar Prodi (' + quals.length + ')</button></div>' +
        '</article>'
      );
    }

    $("formations-tbody").innerHTML = tbHtml.join("");
    $("formations-cards").innerHTML = cardsHtml.join("");

    $("page-info").textContent = "Halaman " + fmt.format(state.page) + " dari " + fmt.format(totalPages) + " (baris " + fmt.format(start + 1) + "-" + fmt.format(end) + ")";
    $("page-prev").disabled = state.page <= 1;
    $("page-next").disabled = state.page >= totalPages;
  }

  /* Detail Drawer / Modal */
  /* Dokumen PDF sumber per instansi (berkas ada di folder dokumen/) */
  var DOCS = {
    "kemendukbangga": [
      {"f": "kemendukbangga-pengumuman.pdf", "l": "Pengumuman seleksi CPNS Kemendukbangga/BKKBN (7608/KP.02.02/B4/2026)", "mb": 1.0},
      {"f": "kemendukbangga-lampiran-1-kualifikasi.pdf", "l": "Lampiran I: formasi jabatan dan kualifikasi pendidikan (28 hal.)", "mb": 0.4},
      {"f": "kemendukbangga-lampiran-2-rincian.pdf", "l": "Lampiran II: rincian formasi (4 hal.)", "mb": 0.1},
      {"f": "kemendukbangga-lampiran-3-deskripsi.pdf", "l": "Lampiran III: deskripsi tugas dan rentang penghasilan (2 hal.)", "mb": 0.2}
    ],
    "kemendikdasmen": [{"f": "kemendikdasmen-pengumuman-dan-rincian.pdf", "l": "Pengumuman 26289/B/MDM.A/KP.01.01/2026 dan rincian kebutuhan (157 hal., berkas bertanda draft)", "mb": 1.3}],
    "kemenlu": [{"f": "kemenlu-pengumuman.pdf", "l": "Pengumuman PENGUMUMAN/00006/KP/11/2026/03 beserta lampiran (26 hal., hasil pindaian)", "mb": 2.0}],
    "bgn": [{"f": "bgn-pengumuman.pdf", "l": "Pengumuman seleksi CPNS BGN (167 hal.)", "mb": 1.9}],
    "bps": [
      {"f": "bps-pengumuman.pdf", "l": "Pengumuman seleksi CPNS BPS (B-2/02000/KP.100/2026)", "mb": 0.8},
      {"f": "bps-lampiran-1-rincian.pdf", "l": "Lampiran 1: rincian alokasi kebutuhan (184 hal.)", "mb": 1.6}
    ],
    "kkp": [{"f": "kkp-pengumuman.pdf", "l": "Pengumuman CPNS KKP beserta lampiran (88 hal.)", "mb": 2.0}],
    "kementan": [{"f": "kementan-pengumuman.pdf", "l": "Pengumuman seleksi CPNS Kementan (rincian per jabatan dari portal CASN)", "mb": 1.4}],
    "kemenhut": [
      {
        "f": "kemenhut-pengumuman.pdf",
        "l": "Pengumuman CPNS Kemenhut 2026",
        "mb": 20.0
      },
      {
        "f": "kemenhut-lampiran-rincian.pdf",
        "l": "Lampiran rincian kebutuhan",
        "mb": 4.6
      }
    ],
    "ma": [
      {
        "f": "mahkamah-agung-pengumuman.pdf",
        "l": "Pengumuman seleksi CPNS Mahkamah Agung",
        "mb": 0.3
      }
    ],
    "bpkp": [
      {
        "f": "bpkp-pengumuman.pdf",
        "l": "Pengumuman seleksi BPKP",
        "mb": 1.3
      },
      {
        "f": "bpkp-lampiran-1-rincian-jabatan.pdf",
        "l": "Lampiran I: rincian jabatan",
        "mb": 0.2
      },
      {
        "f": "bpkp-lampiran-2-alokasi.pdf",
        "l": "Lampiran II: alokasi penempatan",
        "mb": 0.4
      },
      {
        "f": "bpkp-lampiran-3-surat-pernyataan.pdf",
        "l": "Lampiran III: poin surat pernyataan",
        "mb": 0.2
      }
    ],
    "kemenkeu": [
      {
        "f": "kemenkeu-formasi.pdf",
        "l": "Dokumen formasi Kemenkeu",
        "mb": 17.2
      }
    ],
    "kejagung": [
      {
        "f": "kejagung-pengumuman.pdf",
        "l": "Pengumuman Kejaksaan RI",
        "mb": 1.2
      },
      {
        "f": "kejagung-formasi.pdf",
        "l": "Dokumen formasi Kejaksaan",
        "mb": 2.5
      }
    ],
    "kemenkum": [
      {
        "f": "kemenkum-pengumuman.pdf",
        "l": "Pengumuman Kementerian Hukum",
        "mb": 1.4
      }
    ],
    "kemenham": [
      {
        "f": "kemenham-pengumuman.pdf",
        "l": "Pengumuman Kementerian HAM",
        "mb": 1.0
      }
    ],
    "kemenkop": [
      {
        "f": "kemenkop-pengumuman.pdf",
        "l": "Pengumuman Kementerian Koperasi",
        "mb": 1.3
      }
    ],
    "bpk": [
      {
        "f": "bpk-pengumuman.pdf",
        "l": "Pengumuman BPK",
        "mb": 0.9
      }
    ],
    "polri": [
      {
        "f": "polri-pengumuman.pdf",
        "l": "Dokumen CPNS Polri",
        "mb": 4.7
      }
    ],
    "bssn": [
      {
        "f": "bssn-pengumuman.pdf",
        "l": "Pengumuman BSSN",
        "mb": 1.2
      }
    ],
    "kemenkes": [
      {
        "f": "kemenkes-surat-str.pdf",
        "l": "Surat informasi STR Kemenkes",
        "mb": 0.2
      }
    ],
    "_umum": [
      {
        "f": "mekanisme-cpns-passing-grade.pdf",
        "l": "Keputusan MenPANRB: mekanisme dan passing grade",
        "mb": 0.3
      },
      {
        "f": "bkn-jadwal-seleksi.pdf",
        "l": "Surat Kepala BKN: jadwal seleksi CPNS 2026 dan daftar 24 instansi",
        "mb": 0.4
      }
    ]
  };

  function docList(agId) {
    var list = DOCS[agId];
    if (!list || !list.length) return "";
    var extSvg = '<svg viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3H3v10h10v-3M9 3h4v4M13 3L7 9"/></svg>';
    return '<ul class="doc-list">' + list.map(function (d) {
      return '<li><a href="dokumen/' + encodeURI(d.f) + '" target="_blank" rel="noopener noreferrer">' + esc(d.l) + ' ' + extSvg + '</a><span>PDF, ' + String(d.mb).replace(".", ",") + ' MB</span></li>';
    }).join("") + '</ul>';
  }

  function openDetail(idx, triggerEl) {
    var r = state.data.formations[idx];
    var ag = state.agencyMap[r.a];
    var quals = state.data.qualSets[r.q];
    state.lastFocused = triggerEl || document.activeElement;

    $("modal-agency").textContent = ag.name + " (" + ag.statusLabel + ")";
    $("modal-title").textContent = r.j;

    var quotaGrid =
      '<div class="modal-grid">' +
        '<div class="modal-kv"><span>Total Formasi Baris Ini</span><strong class="num">' + fmt.format(r.c[5]) + ' kursi</strong></div>' +
        '<div class="modal-kv"><span>Rincian Jalur</span><strong class="num">' + esc(formatQuotaBreakdown(r.c)) + '</strong></div>' +
        '<div class="modal-kv"><span>Wilayah Penempatan</span><strong>' + esc(r.l) + '</strong></div>' +
        '<div class="modal-kv"><span>Kisaran Penghasilan</span><strong>' + esc(r.s ? formatSalary(r.s) : (ag.salaryLabel || "Lihat di SSCASN")) + '</strong></div>' +
        '<div class="modal-kv"><span>IPK / Nilai Minimal Instansi</span><strong>' + esc(ag.minIpkLabel || "-") + '</strong></div>' +
        '<div class="modal-kv"><span>Skema SKB Instansi</span><strong>' + esc(ag.skbType || "-") + '</strong></div>' +
      '</div>';

    var notesHtml = r.n
      ? '<div class="modal-section"><h3>Catatan Baris Formasi</h3><p>' + esc(r.n) + '</p></div>'
      : "";

    var flagHtml = (r.f && r.f.length)
      ? '<div class="modal-section"><h3>Perlu dicek di SSCASN</h3><ul class="check-list">' +
          r.f.map(function (k) { return '<li>' + esc(FLAG_TEXT[k] || k) + '</li>'; }).join("") + '</ul></div>'
      : "";

    var bodyHtml =
      quotaGrid +
      flagHtml +
      '<div class="modal-section"><h3>Unit Penempatan</h3><p>' + esc(r.u) + '</p></div>' +
      '<div class="modal-section"><h3>Kualifikasi Pendidikan (' + quals.length + ' prodi terdaftar)</h3>' +
        '<ul class="qual-list">' + quals.map(function (q) { return '<li>' + esc(q) + '</li>'; }).join("") + '</ul>' +
      '</div>' +
      notesHtml +
      (DOCS[r.a] ? '<div class="modal-section"><h3>Dokumen Sumber (PDF)</h3>' + docList(r.a) + '</div>' : '') +
      '<div class="modal-section"><h3>Ringkasan Ketentuan ' + esc(ag.shortName) + '</h3>' +
        '<p><strong>Nomor Dokumen:</strong> ' + esc(ag.docNumber || "-") + '</p>' +
        '<p style="margin-top:6px"><strong>Batas Usia:</strong> ' + esc(ag.maxAge || "-") + '</p>' +
        '<p style="margin-top:6px"><strong>Rincian SKB:</strong> ' + esc(ag.skbDetails || "-") + '</p>' +
        '<p style="margin-top:6px"><strong>Ikatan Dinas / Sanksi:</strong> ' + esc(ag.bond || "-") + '</p>' +
        (ag.specialRules ? '<p style="margin-top:6px"><strong>Syarat Khusus:</strong> ' + esc(ag.specialRules) + '</p>' : '') +
      '</div>';

    $("modal-body").innerHTML = bodyHtml;
    var agLink = $("modal-agency-link");
    agLink.href = ag.officialUrl || "https://sscasn.bkn.go.id";
    agLink.textContent = "Portal " + ag.shortName;

    $("detail-backdrop").hidden = false;
    document.body.style.overflow = "hidden";
    $("modal-close").focus();
  }

  function closeDetail() {
    var bd = $("detail-backdrop");
    if (bd.hidden) return;
    bd.hidden = true;
    document.body.style.overflow = "";
    if (state.lastFocused && typeof state.lastFocused.focus === "function") {
      state.lastFocused.focus();
    }
  }

  /* CSV Export */
  function exportCsv() {
    if (!state.data || state.filtered.length === 0) return;
    var rows = state.data.formations;
    var qs = state.data.qualSets;
    var agMap = state.agencyMap;

    function csvCell(v) {
      var s = String(v === null || v === undefined ? "" : v);
      if (/[",\n\r]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
      return s;
    }

    var lines = [
      ["Instansi", "Jabatan", "Unit Penempatan", "Wilayah", "Provinsi", "Jenjang", "Umum", "Cum Laude", "Disabilitas", "Putra/i Papua", "Belum Dipecah", "Total", "Kualifikasi Pendidikan", "Skema SKB", "IPK Minimal", "Perlu dicek"].map(csvCell).join(",")
    ];

    for (var i = 0; i < state.filtered.length; i++) {
      var r = rows[state.filtered[i]];
      var ag = agMap[r.a];
      lines.push([
        ag.shortName,
        r.j,
        r.u,
        r.l,
        r.p,
        r.lv.join("; "),
        r.c[0], r.c[1], r.c[2], r.c[3], r.c[4], r.c[5],
        qs[r.q].join("; "),
        ag.skbType || "",
        ag.minIpkLabel || "",
        (r.f || []).map(function (k) { return k === "lokasi" ? "lokasi perkiraan" : k === "sertifikat" ? "prodi tidak dirinci (sertifikat pendidik)" : "kualifikasi dari baris lain"; }).join("; ")
      ].map(csvCell).join(","));
    }

    var blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv;charset=utf-8;" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = "formasi-cpns-2026-terfilter.csv";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  /* Visual Analytics */
  function renderCharts() {
    if (!state.data) return;
    var exKh = state.chartScope === "ex_kh";

    // 1. Agencies Bar Chart
    var agList = state.data.agencies
      .filter(function (a) { return a.totalFormasi > 0 && (!exKh || a.id !== "kemenhut"); })
      .sort(function (a, b) { return b.totalFormasi - a.totalFormasi; });
    var maxAg = agList.length ? agList[0].totalFormasi : 1;
    var sumAg = agList.reduce(function (acc, a) { return acc + a.totalFormasi; }, 0);
    var khObj = state.agencyMap["kemenhut"];
    if ($("chart-scale-note") && khObj && state.data.meta.capturedTotal > 0) {
      var khPct = ((khObj.totalFormasi / state.data.meta.capturedTotal) * 100).toFixed(1).replace(".", ",");
      $("chart-scale-note").textContent =
        "Skala Kemenhut (" + fmt.format(khObj.totalFormasi) + " kursi) mendominasi " + khPct + "% data saat ini. Keluarkan Kemenhut untuk membandingkan instansi lain secara proporsional.";
    }

    $("chart-agency-sub").textContent = exKh
      ? "Menampilkan " + agList.length + " instansi selain Kemenhut (total " + fmt.format(sumAg) + " kursi). Klik batang untuk menyaring tabel."
      : "Menampilkan " + agList.length + " instansi yang sudah memiliki data angka (total " + fmt.format(sumAg) + " kursi). Klik batang untuk menyaring tabel.";

    $("chart-agencies").innerHTML = agList.map(function (a, idx) {
      var pct = Math.max(1.5, (a.totalFormasi / maxAg) * 100);
      var cls = idx === 0 ? "bar-fill bar-fill-accent" : (a.status === "sk_sementara" ? "bar-fill bar-fill-partial" : "bar-fill");
      var sub = a.status === "sk_sementara" ? "SK Penetapan (belum pengumuman)" : a.skbType;
      return (
        '<button type="button" class="bar-row" data-chart-agency="' + esc(a.id) + '" role="listitem">' +
          '<span class="bar-label">' + esc(a.shortName) + '<span class="bar-meta">' + esc(sub) + '</span></span>' +
          '<span class="bar-track"><span class="' + cls + '" style="display:block;width:' + pct.toFixed(1) + '%"></span></span>' +
          '<span class="bar-val">' + fmt.format(a.totalFormasi) + '</span>' +
        '</button>'
      );
    }).join("");

    // 2. Breakdown Chart (Jenjang / Jalur / Wilayah)
    var rows = state.data.formations;
    var items = [];
    if (state.chartDim === "jenjang") {
      $("chart-breakdown-title").textContent = "Bagaimana sebaran formasi menurut jenjang pendidikan?";
      $("chart-breakdown-sub").textContent = "Satu lowongan yang menerima beberapa jenjang dihitung pada tiap jenjang yang sesuai. Klik untuk menyaring.";
      var orderLv = ["D-IV/S-1", "SLTA/SMK", "D-III", "Profesi", "S-2", "S-3"];
      var mapLv = {};
      orderLv.forEach(function (l) { mapLv[l] = 0; });
      for (var i = 0; i < rows.length; i++) {
        if (exKh && rows[i].a === "kemenhut") continue;
        for (var j = 0; j < rows[i].lv.length; j++) {
          var lv = rows[i].lv[j];
          if (mapLv[lv] !== undefined) mapLv[lv] += rows[i].c[5];
        }
      }
      items = orderLv.map(function (l) {
        return { label: l, meta: "Filter jenjang " + l, val: mapLv[l], actionType: "jenjang", actionVal: l };
      }).filter(function (x) { return x.val > 0; }).sort(function (a, b) { return b.val - a.val; });
    } else if (state.chartDim === "jalur") {
      $("chart-breakdown-title").textContent = "Bagaimana komposisi jalur kebutuhan formasi?";
      $("chart-breakdown-sub").textContent = "Menampilkan alokasi kursi per jenis kebutuhan resmi. Klik untuk menyaring tabel.";
      var sums = [0, 0, 0, 0, 0];
      for (var k = 0; k < rows.length; k++) {
        if (exKh && rows[k].a === "kemenhut") continue;
        for (var s = 0; s < 5; s++) sums[s] += rows[k].c[s];
      }
      items = [
        { label: "Kebutuhan Umum", meta: "Terbuka untuk seluruh WNI memenuhi syarat", val: sums[0], actionType: "jalur", actionVal: "umum" },
        { label: "Belum Dipecah (SK Kemenkeu)", meta: "Menunggu Pengumuman resmi Kemenkeu", val: sums[4], actionType: "jalur", actionVal: "belumDipecah" },
        { label: "Putra/i Papua", meta: "Kebutuhan khusus keturunan Papua", val: sums[3], actionType: "jalur", actionVal: "papua" },
        { label: "Penyandang Disabilitas", meta: "Kebutuhan khusus disabilitas", val: sums[2], actionType: "jalur", actionVal: "disabilitas" },
        { label: "Cum Laude", meta: "Putra/i lulusan terbaik berpredikat pujian", val: sums[1], actionType: "jalur", actionVal: "cumlaude" }
      ].filter(function (x) { return x.val > 0; }).sort(function (a, b) { return b.val - a.val; });
    } else {
      $("chart-breakdown-title").textContent = "Di mana sebaran wilayah penempatan formasi?";
      $("chart-breakdown-sub").textContent = "Klasifikasi berdasarkan keterangan unit penempatan pada pengumuman instansi.";
      var locMap = { "Daerah / Regional": 0, "Pusat & Daerah": 0, "Pusat (Jakarta)": 0 };
      for (var m = 0; m < rows.length; m++) {
        if (exKh && rows[m].a === "kemenhut") continue;
        locMap[rows[m].l] = (locMap[rows[m].l] || 0) + rows[m].c[5];
      }
      items = Object.keys(locMap).map(function (loc) {
        return { label: loc, meta: "Klik untuk saring wilayah ini", val: locMap[loc], actionType: "lokasi", actionVal: loc };
      }).filter(function (x) { return x.val > 0; }).sort(function (a, b) { return b.val - a.val; });
    }

    var maxB = items.length ? items[0].val : 1;
    $("chart-breakdown").innerHTML = items.map(function (it, idx) {
      var pct = Math.max(1.5, (it.val / maxB) * 100);
      var cls = idx === 0 ? "bar-fill bar-fill-accent" : "bar-fill";
      return (
        '<button type="button" class="bar-row" data-chart-dim-type="' + esc(it.actionType) + '" data-chart-dim-val="' + esc(it.actionVal) + '" role="listitem">' +
          '<span class="bar-label">' + esc(it.label) + '<span class="bar-meta">' + esc(it.meta) + '</span></span>' +
          '<span class="bar-track"><span class="' + cls + '" style="display:block;width:' + pct.toFixed(1) + '%"></span></span>' +
          '<span class="bar-val">' + fmt.format(it.val) + '</span>' +
        '</button>'
      );
    }).join("");

    // 3. Top Prodi Chart
    var prodiList = (exKh ? state.data.topProdiExKemenhut : state.data.topProdiAll).slice(0, 12);
    var maxP = prodiList.length ? prodiList[0].seats : 1;
    $("chart-prodi").innerHTML = prodiList.map(function (p, idx) {
      var pct = Math.max(2, (p.seats / maxP) * 100);
      var cls = idx === 0 ? "bar-fill bar-fill-accent" : "bar-fill";
      var cleanQuery = p.prodi.replace(/^SLTA\/SMA SEDERAJAT$/i, "SLTA").replace(/^(S-1|D-IV|D-III|S-2)\s+/i, "");
      return (
        '<button type="button" class="bar-row" data-chart-prodi="' + esc(cleanQuery) + '" role="listitem">' +
          '<span class="bar-label">' + esc(p.prodi) + '<span class="bar-meta">Tersedia di ' + p.agencies + ' instansi</span></span>' +
          '<span class="bar-track"><span class="' + cls + '" style="display:block;width:' + pct.toFixed(1) + '%"></span></span>' +
          '<span class="bar-val">' + fmt.format(p.seats) + '</span>' +
        '</button>'
      );
    }).join("");
  }

  /* Agency Comparison Table */
  function renderComparison() {
    if (!state.data) return;
    var list = state.data.agencies
      .filter(function (a) {
        if (a.totalFormasi <= 0) return false;
        if (state.compareSkb === "cat_saja") return a.skbCategory === "cat_saja";
        if (state.compareSkb === "tambahan") return a.skbCategory === "tambahan" || a.skbCategory === "campuran";
        return true;
      })
      .sort(function (a, b) { return b.totalFormasi - a.totalFormasi; });

    $("compare-tbody").innerHTML = list.map(function (a) {
      var skbTag = a.skbCategory === "cat_saja"
        ? '<span class="tag tag-ok">' + esc(a.skbType) + '</span>'
        : (a.skbCategory === "belum_rilis" ? '<span class="tag tag-partial">' + esc(a.skbType) + '</span>' : '<span class="tag">' + esc(a.skbType) + '</span>');
      return (
        '<tr>' +
          '<td><span class="cell-agency">' + esc(a.shortName) + '</span><span class="cell-sub">' + esc(a.statusLabel) + '</span><span class="cell-sub"><a href="' + esc(a.officialUrl) + '" target="_blank" rel="noopener noreferrer">' + esc(a.officialUrl.replace(/^https?:\/\//, "")) + '</a></span></td>' +
          '<td class="col-num"><span class="quota-main num">' + fmt.format(a.totalFormasi) + '</span><span class="quota-breakdown num">' + fmt.format(a.rowCount) + ' baris</span></td>' +
          '<td>' + esc(a.minIpkLabel || "-") + '</td>' +
          '<td>' + esc(a.maxAge || "-") + '</td>' +
          '<td>' + skbTag + '<span class="cell-sub" style="margin-top:6px">' + esc(a.skbDetails || "-") + '</span></td>' +
          '<td class="num">' + esc(a.salaryLabel || "Lihat SSCASN") + '</td>' +
          '<td>' + esc(a.bond || "-") + (a.specialRules ? '<span class="cell-sub" style="margin-top:6px">' + esc(a.specialRules) + '</span>' : '') + '</td>' +
        '</tr>'
      );
    }).join("");

    $("compare-cards").innerHTML = list.map(function (a) {
      var skbTag = a.skbCategory === "cat_saja"
        ? '<span class="tag tag-ok">' + esc(a.skbType) + '</span>'
        : (a.skbCategory === "belum_rilis" ? '<span class="tag tag-partial">' + esc(a.skbType) + '</span>' : '<span class="tag">' + esc(a.skbType) + '</span>');
      return (
        '<article class="m-card">' +
          '<div class="m-card-top">' +
            '<div><span class="cell-agency">' + esc(a.name) + '</span><span class="cell-sub">' + esc(a.statusLabel) + '</span></div>' +
            '<span class="quota-main num">' + fmt.format(a.totalFormasi) + '</span>' +
          '</div>' +
          '<div class="tag-row">' + skbTag + '<span class="tag">Gaji: ' + esc(a.salaryLabel || "Lihat SSCASN") + '</span></div>' +
          '<p class="tracker-note"><strong>IPK/Nilai:</strong> ' + esc(a.minIpkLabel || "-") + '</p>' +
          '<p class="tracker-note"><strong>Usia:</strong> ' + esc(a.maxAge || "-") + '</p>' +
          '<p class="tracker-note"><strong>SKB:</strong> ' + esc(a.skbDetails || "-") + '</p>' +
          '<p class="tracker-note"><strong>Ikatan/Catatan:</strong> ' + esc(a.bond || "-") + ' ' + esc(a.specialRules || "") + '</p>' +
          (DOCS[a.id] ? '<div class="tracker-docs"><h4>Dokumen PDF</h4>' + docList(a.id) + '</div>' : '') +
          '<div class="tracker-foot"><a href="' + esc(a.officialUrl) + '" target="_blank" rel="noopener noreferrer">Portal Resmi ' + esc(a.shortName) + '</a></div>' +
        '</article>'
      );
    }).join("");
  }

  /* 24 Agencies Tracker & National Schedule */
  function renderTrackerAndSchedule() {
    if (!state.data) return;
    renderTrackerCards();

    $("schedule-list").innerHTML = state.data.meta.schedule.map(function (s) {
      return '<li><span>' + esc(s.stage) + '</span><span class="sched-date">' + esc(s.dates) + '</span></li>';
    }).join("");

    $("pg-tbody").innerHTML = state.data.meta.passingGrades.map(function (p) {
      return (
        '<tr>' +
          '<td><strong>' + esc(p.jalur) + '</strong></td>' +
          '<td class="num">' + esc(p.twk) + '</td>' +
          '<td class="num">' + esc(p.tiu) + '</td>' +
          '<td class="num">' + esc(p.tkp) + '</td>' +
          '<td>' + esc(p.kumulatif) + '</td>' +
        '</tr>'
      );
    }).join("");

    $("skd-reuse-note").textContent = state.data.meta.skd2024Note;
  }

  function renderTrackerCards() {
    var flt = state.trackerFilter;
    var list = state.data.agencies.filter(function (a) {
      if (flt === "lengkap") return a.status === "lengkap";
      if (flt === "parsial") return a.status === "sk_sementara" || a.status === "info_str" || a.status === "sebagian";
      if (flt === "menunggu") return a.status === "menunggu";
      return true;
    });

    $("tracker-grid").innerHTML = list.map(function (a) {
      var badgeCls = a.status === "lengkap" ? "tag tag-ok" : (a.status === "menunggu" ? "tag tag-wait" : "tag tag-partial");
      var seatsTxt = a.totalFormasi > 0 ? fmt.format(a.totalFormasi) + " formasi" : "Belum rilis";
      var filterBtn = a.totalFormasi > 0
        ? '<button type="button" class="btn btn-outline btn-compact" data-tracker-agency="' + esc(a.id) + '">Lihat Formasi</button>'
        : '<a href="' + esc(a.officialUrl) + '" target="_blank" rel="noopener noreferrer">Cek Portal</a>';
      return (
        '<article class="tracker-card">' +
          '<div class="tracker-card-head">' +
            '<h4>' + esc(a.name) + '</h4>' +
            '<span class="' + badgeCls + '">' + esc(a.statusLabel) + '</span>' +
          '</div>' +
          '<p class="tracker-note">' + esc(a.dataNotes || "") + '</p>' +
          (DOCS[a.id] ? '<div class="tracker-docs">' + docList(a.id) + '</div>' : '') +
          '<div class="tracker-foot">' +
            '<span class="tracker-seats num">' + seatsTxt + '</span>' +
            filterBtn +
          '</div>' +
        '</article>'
      );
    }).join("");
  }

  /* Filter Helpers */
  // Isi pilihan Provinsi dari data: provinsi bernama dulu (abjad), lalu Pusat (Jakarta), lalu Tidak dirinci
  function populateProvinces(formations) {
    var sel = $("f-prov");
    if (!sel) return;
    var seen = {};
    formations.forEach(function (r) { seen[r.p] = (seen[r.p] || 0) + 1; });
    var names = Object.keys(seen).filter(function (k) { return k !== "Pusat (Jakarta)" && k !== "Tidak dirinci"; }).sort();
    var extra = ["Pusat (Jakarta)", "Tidak dirinci"].filter(function (k) { return seen[k]; });
    sel.innerHTML = '<option value="all">Semua Provinsi</option>' + names.concat(extra).map(function (k) {
      return '<option value="' + esc(k) + '">' + esc(k) + "</option>";
    }).join("");
  }

  function resetAllFilters() {
    state.filters = defaultFilters();
    state.onlyFavs = false;
    setFilterControls();
    applyFilters();
  }

  function jumpToFinder() {
    routeTo("cari-formasi");
  }

  /* Event Wiring */
  function bindEvents() {
    var debounceTimer = null;
    $("f-query").addEventListener("input", function (e) {
      state.filters.q = e.target.value;
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(applyFilters, 160);
    });

    $("filter-form").addEventListener("submit", function (e) {
      e.preventDefault();
      state.filters.q = $("f-query").value;
      applyFilters();
    });

    [
      ["f-agency", "agency"],
      ["f-jenjang", "jenjang"],
      ["f-jalur", "jalur"],
      ["f-lokasi", "lokasi"],
      ["f-prov", "prov"],
      ["f-skb", "skb"],
      ["f-ipk", "ipk"],
      ["f-sort", "sort"]
    ].forEach(function (pair) {
      $(pair[0]).addEventListener("change", function (e) {
        state.filters[pair[1]] = e.target.value;
        applyFilters();
      });
    });

    $("f-page-size").addEventListener("change", function (e) {
      state.pageSize = parseInt(e.target.value, 10) || 25;
      state.page = 1;
      renderResults();
    });

    $("btn-reset").addEventListener("click", resetAllFilters);
    if ($("btn-home-finder")) {
      $("btn-home-finder").addEventListener("click", jumpToFinder);
    }
    document.querySelectorAll("[data-jump-jalur]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        resetAllFilters();
        var j = btn.getAttribute("data-jump-jalur");
        state.filters.jalur = j;
        $("f-jalur").value = j;
        applyFilters();
        jumpToFinder();
      });
    });
    $("btn-profile-apply").addEventListener("click", applyProfile);
    $("btn-profile-save").addEventListener("click", saveProfile);
    $("btn-favs-toggle").addEventListener("click", function () {
      state.onlyFavs = !state.onlyFavs;
      updateFavsButton();
      applyFilters();
    });
    $("btn-empty-reset").addEventListener("click", resetAllFilters);
    $("btn-retry").addEventListener("click", loadData);
    $("btn-export-csv").addEventListener("click", exportCsv);

    $("page-prev").addEventListener("click", function () {
      if (state.page > 1) {
        state.page--;
        renderResults();
        routeTo("cari-formasi");
      }
    });

    $("page-next").addEventListener("click", function () {
      var maxP = Math.ceil(state.filtered.length / state.pageSize);
      if (state.page < maxP) {
        state.page++;
        renderResults();
        routeTo("cari-formasi");
      }
    });

    // Quick prodi chips
    $("quick-prodi-chips").addEventListener("click", function (e) {
      var btn = e.target.closest(".chip-btn");
      if (!btn) return;
      var q = btn.getAttribute("data-query");
      state.filters.q = state.filters.q.trim().toLowerCase() === q.toLowerCase() ? "" : q;
      $("f-query").value = state.filters.q;
      applyFilters();
    });

    // Dismiss individual active filter tags
    $("active-filters").addEventListener("click", function (e) {
      var btn = e.target.closest(".active-tag");
      if (!btn) return;
      var key = btn.getAttribute("data-clear-key");
      if (key === "q") {
        state.filters.q = "";
        $("f-query").value = "";
      } else if (key === "favs") {
        state.onlyFavs = false;
        updateFavsButton();
      } else {
        state.filters[key] = "all";
        var idMap = { agency: "f-agency", jenjang: "f-jenjang", jalur: "f-jalur", lokasi: "f-lokasi", prov: "f-prov", skb: "f-skb", ipk: "f-ipk" };
        if (idMap[key]) $(idMap[key]).value = "all";
      }
      applyFilters();
    });

    // Detail drawer triggers (delegated for desktop table & mobile cards)
    $("results-container").addEventListener("click", function (e) {
      var star = e.target.closest("[data-fav-idx]");
      if (star) {
        toggleFav(parseInt(star.getAttribute("data-fav-idx"), 10));
        return;
      }
      var btn = e.target.closest("[data-detail-idx]");
      if (!btn) return;
      openDetail(parseInt(btn.getAttribute("data-detail-idx"), 10), btn);
    });

    $("modal-close").addEventListener("click", closeDetail);
    $("detail-backdrop").addEventListener("click", function (e) {
      if (e.target === $("detail-backdrop")) closeDetail();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeDetail();
    });

    // Analytics toggles
    function setSeg(activeId, inactiveIds) {
      $(activeId).classList.add("is-active");
      $(activeId).setAttribute("aria-pressed", "true");
      inactiveIds.forEach(function (id) {
        $(id).classList.remove("is-active");
        $(id).setAttribute("aria-pressed", "false");
      });
    }

    $("scope-all").addEventListener("click", function () {
      state.chartScope = "all";
      setSeg("scope-all", ["scope-ex-kh"]);
      renderCharts();
    });
    $("scope-ex-kh").addEventListener("click", function () {
      state.chartScope = "ex_kh";
      setSeg("scope-ex-kh", ["scope-all"]);
      renderCharts();
    });

    $("dim-jenjang").addEventListener("click", function () {
      state.chartDim = "jenjang";
      setSeg("dim-jenjang", ["dim-jalur", "dim-lokasi"]);
      renderCharts();
    });
    $("dim-jalur").addEventListener("click", function () {
      state.chartDim = "jalur";
      setSeg("dim-jalur", ["dim-jenjang", "dim-lokasi"]);
      renderCharts();
    });
    $("dim-lokasi").addEventListener("click", function () {
      state.chartDim = "lokasi";
      setSeg("dim-lokasi", ["dim-jenjang", "dim-jalur"]);
      renderCharts();
    });

    // Chart interactive cross-filtering
    $("chart-agencies").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-chart-agency]");
      if (!btn) return;
      var agId = btn.getAttribute("data-chart-agency");
      state.filters.agency = agId;
      $("f-agency").value = agId;
      applyFilters();
      jumpToFinder();
    });

    $("chart-breakdown").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-chart-dim-type]");
      if (!btn) return;
      var tp = btn.getAttribute("data-chart-dim-type");
      var val = btn.getAttribute("data-chart-dim-val");
      state.filters[tp] = val;
      var idMap = { jenjang: "f-jenjang", jalur: "f-jalur", lokasi: "f-lokasi" };
      if (idMap[tp]) $(idMap[tp]).value = val;
      applyFilters();
      jumpToFinder();
    });

    $("chart-prodi").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-chart-prodi]");
      if (!btn) return;
      var q = btn.getAttribute("data-chart-prodi");
      state.filters.q = q;
      $("f-query").value = q;
      applyFilters();
      jumpToFinder();
    });

    // Comparison SKB filter
    document.querySelectorAll("[data-compare-skb]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.compareSkb = btn.getAttribute("data-compare-skb");
        document.querySelectorAll("[data-compare-skb]").forEach(function (b) {
          var on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", String(on));
        });
        renderComparison();
      });
    });

    // Tracker filters & cross-filter button
    document.querySelectorAll("[data-tracker-filter]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.trackerFilter = btn.getAttribute("data-tracker-filter");
        document.querySelectorAll("[data-tracker-filter]").forEach(function (b) {
          var on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", String(on));
        });
        renderTrackerCards();
      });
    });

    $("tracker-grid").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-tracker-agency]");
      if (!btn) return;
      var agId = btn.getAttribute("data-tracker-agency");
      resetAllFilters();
      state.filters.agency = agId;
      $("f-agency").value = agId;
      applyFilters();
      jumpToFinder();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initTheme();
    initMobileMenu();
    initPages();
    bindEvents();
    loadData();
  });
})();
