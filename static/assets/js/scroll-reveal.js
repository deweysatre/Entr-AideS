(() => {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (reduceMotion || !("IntersectionObserver" in window)) {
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

    function observeTargets(root = document) {
        const targets = root.querySelectorAll("[data-reveal]:not(.is-observed)");
        targets.forEach((target) => {
            target.classList.add("is-observed");
            observer.observe(target);
        });
    }

    document.documentElement.classList.add("reveal-enabled");
    observeTargets();

    // Expose for dynamic content
    window.scrollRevealObserve = observeTargets;
})();
