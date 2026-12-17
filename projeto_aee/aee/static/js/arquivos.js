(() => {
    const main = document.querySelector("main");
    if (!main || !window.fetch || !window.DOMParser) return;

    const parser = new DOMParser();

    function showRequestError() {
        let status = main.querySelector("[data-ajax-status]");
        if (!status) {
            status = document.createElement("div");
            status.className = "messages";
            status.dataset.ajaxStatus = "";
            status.setAttribute("role", "alert");
            status.setAttribute("aria-live", "assertive");
            main.prepend(status);
        }
        status.textContent =
            "Não foi possível concluir a solicitação. Verifique sua conexão e tente novamente.";
    }

    async function updateContent(url, options = {}, historyMode = "none") {
        main.setAttribute("aria-busy", "true");
        try {
            const response = await fetch(url, {
                ...options,
                credentials: "same-origin",
                headers: {
                    Accept: "text/html",
                    "X-Requested-With": "XMLHttpRequest",
                    ...options.headers,
                },
            });
            const html = await response.text();
            const documentResponse = parser.parseFromString(html, "text/html");
            const nextMain = documentResponse.querySelector("main");

            if (!nextMain) {
                window.location.assign(response.url || url);
                return;
            }

            main.innerHTML = nextMain.innerHTML;
            document.title = documentResponse.title || document.title;

            const shouldUpdateHistory =
                response.ok &&
                (historyMode === "push" ||
                    (historyMode === "redirect" && response.redirected));
            if (shouldUpdateHistory) {
                const target = new URL(response.url || url, window.location.href);
                const current = new URL(window.location.href);
                if (target.href !== current.href) {
                    window.history.pushState({}, "", target);
                }
            }

            if (
                historyMode === "push" ||
                (historyMode === "redirect" && response.redirected)
            ) {
                window.scrollTo(0, 0);
                main.setAttribute("tabindex", "-1");
                main.focus({ preventScroll: true });
            }
        } catch (error) {
            if (error.name !== "AbortError") showRequestError();
        } finally {
            main.setAttribute("aria-busy", "false");
        }
    }

    document.addEventListener("click", (event) => {
        if (
            event.defaultPrevented ||
            event.button !== 0 ||
            event.metaKey ||
            event.ctrlKey ||
            event.shiftKey ||
            event.altKey
        ) {
            return;
        }

        const target =
            event.target instanceof Element ? event.target : event.target.parentElement;
        const link = target?.closest("a[href]");
        if (!link || link.target || link.hasAttribute("download")) return;

        const url = new URL(link.href, window.location.href);
        if (url.origin !== window.location.origin) return;
        if (
            url.pathname === window.location.pathname &&
            url.search === window.location.search &&
            url.hash
        ) {
            return;
        }

        event.preventDefault();
        updateContent(url, {}, "push");
    });

    document.addEventListener("submit", (event) => {
        const form = event.target;
        if (!(form instanceof HTMLFormElement) || form.dataset.ajax === "off") return;

        event.preventDefault();
        const method = (form.method || "GET").toUpperCase();
        const options = { method };
        let url = new URL(form.action || window.location.href, window.location.href);
        let historyMode = "none";

        if (method === "GET") {
            const params = new URLSearchParams(new FormData(form));
            url.search = params.toString();
            historyMode = "push";
        } else {
            options.body = new FormData(form);
            historyMode = "redirect";
        }

        updateContent(url, options, historyMode);
    });

    window.addEventListener("popstate", () => {
        updateContent(window.location.href);
    });
})();
