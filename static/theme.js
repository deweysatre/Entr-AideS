(() => {
    const root = document.documentElement;
    const toggle = document.querySelector(".theme-toggle");

    if (!toggle) {
        return;
    }

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let transitionTimer;

    toggle.addEventListener("click", () => {
        const isDark = root.dataset.theme !== "dark";

        if (!reduceMotion) {
            window.clearTimeout(transitionTimer);
            root.classList.add("theme-transition");
            transitionTimer = window.setTimeout(() => {
                root.classList.remove("theme-transition");
            }, 450);
        }

        root.dataset.theme = isDark ? "dark" : "light";
        toggle.setAttribute("aria-pressed", String(isDark));
        toggle.setAttribute("aria-label", isDark ? "Activer le thème clair" : "Activer le thème sombre");
    });
})();
