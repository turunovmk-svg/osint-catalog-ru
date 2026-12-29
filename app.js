(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const els = {
    search: $("#search"), category: $("#categoryFilter"), opsec: $("#opsecFilter"),
    marker: $("#markerFilter"), pricing: $("#pricingFilter"), statusFilter: $("#statusFilter"), fav: $("#favBtn"), list: $("#toolsList"),
    summary: $("#resultsSummary"), clear: $("#clearFilters"), status: $("#status"), dialog: $("#toolDialog"),
    dialogContent: $("#dialogContent")
  };
  const FAVORITES_KEY = "osint-catalog-ru:favorites:v1";
  let tools = [];
  let favorites = new Set();
  let favoritesOnly = false;
  const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
  const getFavorites = () => {
    try {
      const parsed = JSON.parse(localStorage.getItem(FAVORITES_KEY) || "[]");
      return new Set(Array.isArray(parsed) ? parsed.filter((id) => typeof id === "string") : []);
    } catch { return new Set(); }
  };
  const saveFavorites = () => {
    try { localStorage.setItem(FAVORITES_KEY, JSON.stringify([...favorites])); }
    catch { showStatus("Избранное нельзя сохранить в этом режиме браузера.", "error"); }
  };
  const showStatus = (message, type = "") => {
    els.status.textContent = message;
    els.status.className = "status" + (type ? " " + type : "");
  };
  const normalize = (value) => String(value ?? "").toLocaleLowerCase("ru").normalize("NFKC");
  const toolMarkers = (tool) => {
    const markers = Array.isArray(tool.markers) ? [...tool.markers] : [];
    if (tool.localInstall === true || tool.install === true) markers.push("T");
    if (tool.googleDork === true) markers.push("D");
    if (tool.registration === true) markers.push("R");
    if (tool.editUrl === true) markers.push("M");
    return [...new Set(markers.filter((m) => ["T", "D", "R", "M"].includes(m)))];
  };
  const pricingLabel = (value) => ({
    free: "Бесплатно",
    freemium: "Условно бесплатно",
    paid: "Платный",
    unknown: "Стоимость неизвестна",
    "free/freemium": "Бесплатно / условно бесплатно"
  }[String(value || "").toLowerCase()] || "");
  const recordedStatusLabel = (value) => ({
    live: "отмечен в каталоге как доступный",
    unconfirmed: "не подтверждён",
    degraded: "отмечен в каталоге как работающий с ограничениями",
    down: "отмечен в каталоге как недоступный",
    defunct: "проект отмечен как закрытый"
  }[String(value || "").toLowerCase()] || "не указан");
  const opsecValue = (tool) => {
    const value = normalize(tool.opsec || "");
    if (value === "active" || value.includes("актив")) return "active";
    if (value === "passive" || value.includes("пассив")) return "passive";
    return "unknown";
  };
  const categoryValue = (tool) => (Array.isArray(tool.categoryPathRu) && tool.categoryPathRu.length ? tool.categoryPathRu[0] : (tool.categoryRu || tool.category || "Без категории"));
  let searchIndex = new Map();
  const searchableText = (tool) => normalize([
    tool.nameRu, tool.nameEn, categoryValue(tool), tool.categoryEn, ...(tool.categoryPathRu || []), ...(tool.categoryPath || []), tool.description, tool.descriptionRu, tool.descriptionRuSpecific, tool.purpose, tool.purposeRu, tool.bestFor, tool.input, tool.output, tool.url, ...(tool.keywords || [])
  ].join(" "));
  const searchable = (tool) => searchIndex.get(tool.id) || searchableText(tool);
  const visibleTools = () => {
    const query = normalize(els.search.value.trim());
    return tools.filter((tool) => {
      if (query && !searchable(tool).includes(query)) return false;
      if (els.category.value && categoryValue(tool) !== els.category.value) return false;
      if (els.opsec.value && opsecValue(tool) !== els.opsec.value) return false;
      if (els.marker.value && !toolMarkers(tool).includes(els.marker.value)) return false;
      if (els.pricing.value && String(tool.pricing || "unknown").toLowerCase() !== els.pricing.value) return false;
      if (els.statusFilter.value && String(tool.status || "unconfirmed").toLowerCase() !== els.statusFilter.value) return false;
      if (favoritesOnly && !favorites.has(tool.id)) return false;
      return true;
    });
  };
  const renderCategories = () => {
    const current = els.category.value;
    const categories = [...new Set(tools.map(categoryValue))].sort((a,b) => a.localeCompare(b, "ru"));
    els.category.innerHTML = '<option value="">Все категории</option>' + categories.map((c) =>
      '<option value="' + escapeHtml(c) + '">' + escapeHtml(c) + '</option>').join("");
    if (categories.includes(current)) els.category.value = current;
  };
  const render = () => {
    const filtered = visibleTools();
    els.summary.textContent = filtered.length + " / " + tools.length + " ИНСТРУМЕНТОВ";
    if (els.clear) els.clear.disabled = !els.search.value && !els.category.value && !els.opsec.value && !els.marker.value && !els.pricing.value && !els.statusFilter.value && !favoritesOnly;
    els.fav.setAttribute("aria-pressed", String(favoritesOnly));
    els.fav.innerHTML = (favoritesOnly ? "♥" : "♡") + " <span>Избранное" + (favoritesOnly ? " · ВКЛ" : "") + "</span>";
    if (!filtered.length) {
      els.list.innerHTML = '<div class="empty"><strong>Ничего не найдено.</strong><p>Измени запрос или сбрось фильтры.</p><button class="clear-filters" type="button" data-clear-empty>Сбросить фильтры ↺</button></div>';
      return;
    }
    els.list.innerHTML = filtered.map((tool) => {
      const title = tool.nameRu || tool.nameEn || "Без названия";
      const description = tool.descriptionRuSpecific || tool.descriptionRu || tool.description || tool.bestFor || "Описание пока не добавлено.";
      const markers = toolMarkers(tool);
      const chips = [
        pricingLabel(tool.pricing) || "Стоимость неизвестна",
        tool.registration ? "Регистрация" : "",
        tool.localInstall === true || tool.install === true ? "Установка" : "",
        opsecValue(tool) === "active" ? "Активный сбор" : opsecValue(tool) === "passive" ? "Пассивный сбор" : "Режим сбора не указан"
      ].filter(Boolean);
      return '<article class="tool-card"><div class="card-top"><span class="category-label">' + escapeHtml(categoryValue(tool)) +
        '</span><button class="favorite-toggle" type="button" data-favorite="' + escapeHtml(tool.id) + '" aria-label="' +
        (favorites.has(tool.id) ? "Убрать из избранного" : "Добавить в избранное") + '" aria-pressed="' + favorites.has(tool.id) + '">' +
        (favorites.has(tool.id) ? "♥" : "♡") + '</button></div><h2>' + escapeHtml(title) + '</h2><p>' +
        escapeHtml(description) + '</p><div class="card-meta">' + chips.map((c) => '<span class="chip">' + escapeHtml(c) + '</span>').join("") +
        markers.map((m) => '<span class="chip" title="' + ({T:"Локальная установка",D:"Поисковый оператор",R:"Нужна регистрация",M:"Нужно изменить URL вручную"}[m]) + '">' + m + '</span>').join("") +
        '</div><div class="card-actions"><button class="detail-button" type="button" data-details="' + escapeHtml(tool.id) + '">Подробнее ↗</button>' +
        (isSafeUrl(tool.url) ? '<a class="text-link" href="' + escapeHtml(tool.url) + '" target="_blank" rel="noopener noreferrer">Открыть сайт ↗</a>' : "") +
        '</div></article>';
    }).join("");
  };
  const isSafeUrl = (value) => {
    try { const u = new URL(value); return u.protocol === "https:" || u.protocol === "http:"; }
    catch { return false; }
  };
  const openDetails = (id) => {
    const tool = tools.find((item) => item.id === id);
    if (!tool) return;
    const section = (heading, content) => '<section class="detail-section"><h3>' + heading + '</h3><p>' + escapeHtml(content || "Не указано в источнике.") + '</p></section>';
    const title = tool.nameRu || tool.nameEn || "Инструмент";
    const categoryPath = Array.isArray(tool.categoryPathRu) && tool.categoryPathRu.length ? tool.categoryPathRu.join(" / ") : categoryValue(tool);
    const url = isSafeUrl(tool.url) ? '<a class="detail-open" href="' + escapeHtml(tool.url) + '" target="_blank" rel="noopener noreferrer">Перейти к оригинальному ресурсу ↗</a>' : "";
    els.dialogContent.innerHTML = '<span class="category-label">' + escapeHtml(categoryPath) + '</span><h2 class="detail-title" id="dialogTitle">' + escapeHtml(title) + '</h2>' +
      (tool.nameEn && tool.nameEn !== title ? '<p class="muted">' + escapeHtml(tool.nameEn) + '</p>' : "") +
      (tool.descriptionRuSpecific ? section("ОПИСАНИЕ ИНСТРУМЕНТА ПО-РУССКИ", tool.descriptionRuSpecific) : "") +
      section("ПОЯСНЕНИЕ К КАТЕГОРИИ", tool.descriptionRu || tool.description) +
      (tool.purposeRu && tool.purposeRu !== tool.descriptionRu
        ? section("НАЗНАЧЕНИЕ", tool.purposeRu)
        : (!tool.purposeRu && tool.purpose && tool.purpose !== tool.description
          ? section("НАЗНАЧЕНИЕ (ИЗ ИСТОЧНИКА)", tool.purpose)
          : "")) +
      (tool.description ? section("ОПИСАНИЕ ИЗ ПЕРВОИСТОЧНИКА", tool.description) : "") +
      section("ВХОДНЫЕ ДАННЫЕ", tool.input) + section("РЕЗУЛЬТАТ", tool.output) +
      section("OPSEC / ПРИВАТНОСТЬ", tool.opsecNote || tool.privacyWarning || (tool.opsec ? "Режим: " + tool.opsec : "")) +
      section("ДОСТУП И УСТАНОВКА", [tool.registration ? "Требуется регистрация" : "Регистрация не отмечена как обязательная", (tool.localInstall === true || tool.install === true) ? "Требуется локальная установка" : "Локальная установка не отмечена как обязательная", tool.pricing ? "Стоимость: " + (pricingLabel(tool.pricing) || "Стоимость неизвестна") : "Стоимость: неизвестна"].filter(Boolean).join(" · ")) +
      section("ПЕРВОИСТОЧНИК / ПРОВЕРКА", [
        tool.url,
        tool.checked ? "Дата проверки, указанная в записи: " + tool.checked : "Дата проверки ссылки не указана",
        tool.status ? "Записанная метка статуса: " + recordedStatusLabel(tool.status) + (tool.checked ? "" : " (не проверен автоматически)") : ""
      ].filter(Boolean).join(" · ")) +
      (isSafeUrl(tool.sourceUrl) ? '<a class="text-link" href="' + escapeHtml(tool.sourceUrl) + '" target="_blank" rel="noopener noreferrer">Источник записи ↗</a>' : "") + url;
    if (typeof els.dialog.showModal === "function") els.dialog.showModal();
    else els.dialog.setAttribute("open", "");
  };
  els.list.addEventListener("click", (event) => {
    if (event.target.closest("[data-clear-empty]")) { els.clear?.click(); return; }
    if (event.target.closest("[data-retry-load]")) { loadCatalog(); return; }
    const favoriteButton = event.target.closest("[data-favorite]");
    if (favoriteButton) {
      const id = favoriteButton.dataset.favorite;
      if (favorites.has(id)) favorites.delete(id); else favorites.add(id);
      saveFavorites(); render(); return;
    }
    const detailButton = event.target.closest("[data-details]");
    if (detailButton) openDetails(detailButton.dataset.details);
  });
  [els.search, els.category, els.opsec, els.marker, els.pricing, els.statusFilter].forEach((el) => el.addEventListener(el === els.search ? "input" : "change", render));
  els.fav.addEventListener("click", () => { favoritesOnly = !favoritesOnly; render(); });
  if (els.clear) els.clear.addEventListener("click", () => {
    els.search.value = ""; els.category.value = ""; els.opsec.value = ""; els.marker.value = ""; els.pricing.value = ""; els.statusFilter.value = "";
    favoritesOnly = false; render(); els.search.focus();
  });
  document.addEventListener("keydown", (event) => {
    const active = document.activeElement;
    const isEditing = active && (
      ["INPUT", "TEXTAREA", "SELECT"].includes(active.tagName) ||
      active.isContentEditable ||
      active.closest("[contenteditable='true']")
    );
    if (event.key === "/" && !event.defaultPrevented && !isEditing &&
        !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault(); els.search.focus();
    }
    if (event.key === "Escape" && els.dialog.hasAttribute("open") && typeof els.dialog.close !== "function") els.dialog.removeAttribute("open");
  });
  favorites = getFavorites();
  const loadCatalog = () => {
    showStatus("Загружаем каталог…");
    els.summary.textContent = "ЗАГРУЗКА…";
    fetch("data/tools.json").then((response) => {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    }).then((data) => {
      if (!data || !Array.isArray(data.tools)) throw new Error("В data/tools.json ожидается массив tools.");
      tools = data.tools.filter((tool) => tool && typeof tool.id === "string" && tool.id.trim());
      // Build normalized search text once; recomputing every long description on each
      // keystroke is unnecessarily expensive for the full catalog.
      searchIndex = new Map(tools.map((tool) => [tool.id, searchableText(tool)]));
      renderCategories(); showStatus(tools.some((t) => t.source === "upstream") ? (() => { const unchecked = tools.filter((t) => !String(t.checked || "").trim()).length; return "Загружено " + tools.length.toLocaleString("ru-RU") + " записей OSINT Framework. Русские описания есть у всех записей; дата проверки ссылки не указана у " + unchecked.toLocaleString("ru-RU") + " из " + tools.length.toLocaleString("ru-RU") + ". Сверяйте актуальность по первоисточнику."; })() : "Загружен начальный демонстрационный набор — полный импорт ещё не выполнен.");
      render();
    }).catch((error) => {
      console.error("Не удалось загрузить каталог:", error);
      showStatus("Не удалось загрузить каталог. Проверьте подключение и повторите попытку.", "error");
      els.list.innerHTML = '<div class="empty"><strong>Данные каталога недоступны.</strong><p>Проверьте подключение или попробуйте загрузить данные ещё раз.</p><button class="clear-filters" type="button" data-retry-load>Повторить загрузку ↻</button></div>';
      els.summary.textContent = "ОШИБКА ЗАГРУЗКИ";
    });
  };
  loadCatalog();
  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    window.addEventListener("load", () => navigator.serviceWorker.register("service-worker.js").catch((error) => console.warn("Service worker не зарегистрирован:", error)));
  }
})();