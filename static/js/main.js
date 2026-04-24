// static/js/main.js
document.addEventListener("DOMContentLoaded", () => {
    const navToggle = document.querySelector("[data-nav-toggle]");
    const siteNav = document.querySelector("[data-site-nav]");

    if (navToggle && siteNav) {
        navToggle.addEventListener("click", () => {
            const expanded = navToggle.getAttribute("aria-expanded") === "true";
            navToggle.setAttribute("aria-expanded", String(!expanded));
            siteNav.classList.toggle("is-open");
        });
    }

    document.querySelectorAll("[data-flash-message]").forEach((flash) => {
        const closeButton = flash.querySelector("[data-flash-close]");
        const dismiss = () => {
            flash.style.opacity = "0";
            flash.style.transform = "translateY(-4px)";
            window.setTimeout(() => flash.remove(), 180);
        };

        if (closeButton) {
            closeButton.addEventListener("click", dismiss);
        }

        window.setTimeout(dismiss, 5000);
    });

    document.querySelectorAll("[data-booking-calculator]").forEach((calculator) => {
        const startInput = calculator.querySelector("[data-start-date]");
        const endInput = calculator.querySelector("[data-end-date]");
        const daysOutput = calculator.querySelector("[data-booking-days]");
        const totalOutput = calculator.querySelector("[data-booking-total]");
        const bookingLink = calculator.querySelector("[data-booking-link]");
        const dailyRate = Number(calculator.dataset.dailyRate || 0);

        if (!startInput || !endInput) {
            return;
        }

        const syncEstimate = () => {
            if (!startInput.value) {
                return;
            }

            if (!endInput.value || endInput.value < startInput.value) {
                endInput.value = startInput.value;
            }

            const startDate = new Date(startInput.value);
            const endDate = new Date(endInput.value);
            const oneDay = 1000 * 60 * 60 * 24;
            const days = Math.max(Math.round((endDate - startDate) / oneDay) + 1, 1);
            const total = Math.round(days * dailyRate);

            if (daysOutput) {
                daysOutput.textContent = `${days} day(s)`;
            }

            if (totalOutput) {
                totalOutput.textContent = `$${total}`;
            }

            if (bookingLink) {
                const url = new URL(bookingLink.href, window.location.origin);
                url.searchParams.set("start_date", startInput.value);
                url.searchParams.set("end_date", endInput.value);
                bookingLink.href = `${url.pathname}${url.search}`;
            }
        };

        startInput.addEventListener("change", syncEstimate);
        endInput.addEventListener("change", syncEstimate);
        syncEstimate();
    });
});
