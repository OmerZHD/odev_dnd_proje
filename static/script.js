const contentForm = document.getElementById("content-form");

if (contentForm) {
    const titleInput = document.getElementById("content-title");
    const descriptionInput = document.getElementById("content-description");
    const informationInput = document.getElementById("content-information");
    const formMessage = document.getElementById("content-form-message");
    const submitButton = contentForm.querySelector('button[type="submit"]');

    const showFormMessage = (message, isError = false) => {
        formMessage.textContent = message;
        formMessage.hidden = false;
        formMessage.setAttribute("role", isError ? "alert" : "status");
        formMessage.setAttribute("aria-live", isError ? "assertive" : "polite");
    };

    const clearFormMessage = () => {
        formMessage.textContent = "";
        formMessage.hidden = true;
        titleInput.removeAttribute("aria-invalid");
    };

    contentForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        clearFormMessage();

        const baslik = titleInput.value.trim();
        if (!baslik) {
            titleInput.setAttribute("aria-invalid", "true");
            showFormMessage("Başlık alanı zorunludur. Lütfen bir başlık girin.", true);
            titleInput.focus();
            return;
        }

        submitButton.disabled = true;
        try {
            const response = await fetch(contentForm.action, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    baslik,
                    aciklama: descriptionInput.value.trim(),
                    bilgi: informationInput.value.trim(),
                }),
            });
            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "İçerik kaydedilemedi.");
            }

            showFormMessage("İçerik kaydedildi. İçerikler sayfasına yönlendiriliyorsunuz.");
            window.setTimeout(() => {
                window.location.assign("/icerikler");
            }, 1200);
        } catch (error) {
            showFormMessage(error.message || "İçerik kaydedilirken bir hata oluştu.", true);
            submitButton.disabled = false;
        }
    });
}

const contentSearchInput = document.getElementById("content-search-input");
const clearContentSearchButton = document.getElementById("clear-content-search");
const contentResultsCount = document.getElementById("content-results-count");
const contentNoResults = document.getElementById("content-no-results");
const contentCards = document.getElementById("content-cards");

if (contentSearchInput && clearContentSearchButton && contentResultsCount && contentNoResults && contentCards) {
    let contents = [];

    const renderContents = (items) => {
        contentCards.replaceChildren();

        items.forEach((item) => {
            const card = document.createElement("article");
            card.className = "event-card";

            const cardContent = document.createElement("div");
            cardContent.className = "event-card-content";

            const heading = document.createElement("div");
            heading.className = "event-card-heading";

            const category = document.createElement("span");
            category.className = "event-category";
            category.textContent = "İçerik";

            const title = document.createElement("h2");
            title.textContent = item.baslik;

            heading.append(category, title);
            cardContent.append(heading);

            if (item.aciklama) {
                const description = document.createElement("p");
                description.textContent = item.aciklama;
                cardContent.append(description);
            }

            if (item.bilgi) {
                const information = document.createElement("p");
                information.textContent = item.bilgi;
                cardContent.append(information);
            }

            card.append(cardContent);
            contentCards.append(card);
        });

        contentResultsCount.textContent = `${items.length} içerik gösteriliyor`;
        contentNoResults.hidden = items.length > 0;
    };

    const filterContents = () => {
        const query = contentSearchInput.value.trim().toLocaleLowerCase("tr-TR");
        const filteredContents = contents.filter((item) =>
            item.baslik.toLocaleLowerCase("tr-TR").includes(query)
        );
        renderContents(filteredContents);
    };

    contentSearchInput.addEventListener("input", filterContents);
    clearContentSearchButton.addEventListener("click", () => {
        contentSearchInput.value = "";
        filterContents();
        contentSearchInput.focus();
    });

    fetch("/api/icerikler")
        .then((response) => {
            if (!response.ok) {
                throw new Error("İçerikler yüklenemedi.");
            }
            return response.json();
        })
        .then((data) => {
            if (!Array.isArray(data)) {
                throw new Error("İçerik yanıtı beklenen biçimde değil.");
            }
            contents = data.filter(
                (item) => item && typeof item.baslik === "string"
            );
            filterContents();
        })
        .catch((error) => {
            contentNoResults.textContent = error.message;
            contentNoResults.hidden = false;
        });
}

const aboutCarousel = document.querySelector("[data-carousel]");

if (aboutCarousel) {
    const slides = Array.from(aboutCarousel.querySelectorAll(".about-slide"));
    const slideDots = Array.from(aboutCarousel.querySelectorAll(".about-slide-dot"));
    const caption = aboutCarousel.querySelector("#about-slide-caption");
    const arrowButtons = aboutCarousel.querySelectorAll(".about-slide-arrow");
    let activeSlide = 0;

    const showSlide = (index, announce = true) => {
        activeSlide = (index + slides.length) % slides.length;

        slides.forEach((slide, slideIndex) => {
            const isActive = slideIndex === activeSlide;
            slide.classList.toggle("is-active", isActive);
            slide.setAttribute("aria-hidden", String(!isActive));
        });

        slideDots.forEach((dot, dotIndex) => {
            const isActive = dotIndex === activeSlide;
            dot.classList.toggle("is-active", isActive);
            dot.setAttribute("aria-pressed", String(isActive));
        });

        caption.textContent = slides[activeSlide].dataset.caption;
        caption.setAttribute("aria-live", announce ? "polite" : "off");
    };

    slideDots.forEach((dot) => {
        dot.addEventListener("click", () => {
            showSlide(Number(dot.dataset.slideTo));
        });
    });

    arrowButtons[0].addEventListener("click", () => {
        showSlide(activeSlide - 1);
    });

    arrowButtons[1].addEventListener("click", () => {
        showSlide(activeSlide + 1);
    });

    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        window.setInterval(() => {
            showSlide(activeSlide + 1, false);
        }, 5000);
    }
}