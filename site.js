(() => {
  const params = new URLSearchParams(location.search);
  const validLanguage = (value) => value === "en" || value === "fa";
  let savedLanguage;
  try {
    savedLanguage = localStorage.getItem("ariai-language");
  } catch {
    /* Storage can be disabled. */
  }
  const requestedLanguage = params.get("lang");
  // An explicit URL or saved choice wins; browser locale never changes the English default.
  let language = validLanguage(requestedLanguage)
    ? requestedLanguage
    : validLanguage(savedLanguage)
      ? savedLanguage
      : "en";
  const translations = [...document.querySelectorAll("[data-fa]")].map(
    (element) => ({ element, english: element.textContent }),
  );
  const languageButton = document.querySelector(".language");
  const menuButton = document.querySelector(".menu-toggle");
  const menu = document.querySelector("#mobile-nav");

  function closeMenu() {
    menu.hidden = true;
    menuButton.setAttribute("aria-expanded", "false");
  }

  function applyLanguage() {
    document.documentElement.lang = language;
    document.documentElement.dir = language === "fa" ? "rtl" : "ltr";
    translations.forEach(({ element, english }) => {
      element.textContent = language === "fa" ? element.dataset.fa : english;
    });
    languageButton.textContent = language === "fa" ? "English ◎" : "فارسی ◎";
    languageButton.lang = language === "fa" ? "en" : "fa";
    languageButton.dir = language === "fa" ? "ltr" : "rtl";
    languageButton.setAttribute(
      "aria-label",
      language === "fa" ? "تغییر زبان به English" : "Switch to فارسی",
    );
    document
      .querySelector(".hero-visual")
      ?.setAttribute(
        "aria-label",
        language === "fa"
          ? "نشان آریا در کنار ارائه‌دهندگان پشتیبانی‌شده"
          : "AriAI logo, surrounded by supported providers",
      );
    document.querySelectorAll("a[href]").forEach((anchor) => {
      const url = new URL(anchor.getAttribute("href"), location.href);
      if (
        url.origin === location.origin &&
        !anchor.getAttribute("href").startsWith("#")
      ) {
        url.searchParams.set("lang", language);
        anchor.setAttribute("href", url.pathname + url.search + url.hash);
      }
    });
    menuButton.setAttribute("aria-label", language === "fa" ? "فهرست" : "Menu");
    try {
      localStorage.setItem("ariai-language", language);
    } catch {
      /* Navigation also carries the language. */
    }
  }

  languageButton.hidden = false;
  languageButton.addEventListener("click", () => {
    language = language === "en" ? "fa" : "en";
    const url = new URL(location.href);
    url.searchParams.set("lang", language);
    history.replaceState(null, "", url);
    applyLanguage();
  });
  menuButton.hidden = false;
  menuButton.addEventListener("click", () => {
    const expanded = menuButton.getAttribute("aria-expanded") !== "true";
    menuButton.setAttribute("aria-expanded", String(expanded));
    menu.hidden = !expanded;
  });
  menu.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !menu.hidden) {
      closeMenu();
      menuButton.focus();
    }
  });
  document.addEventListener("click", (event) => {
    if (!menu.hidden && !event.target.closest(".site-header")) closeMenu();
  });
  matchMedia("(min-width: 801px)").addEventListener("change", (event) => {
    if (event.matches) closeMenu();
  });
  applyLanguage();
})();
