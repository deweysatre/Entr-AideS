(() => {
    const targets = document.querySelectorAll("[data-reveal]");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (reduceMotion || !("IntersectionObserver" in window) || targets.length === 0) {
        return;
    }

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
            } else {
                entry.target.classList.remove("is-visible");
            }
        });
    }, {
        rootMargin: "0px 0px -8% 0px",
        threshold: 0.08
    });

    document.documentElement.classList.add("reveal-enabled");
    targets.forEach((target) => observer.observe(target));
})();
