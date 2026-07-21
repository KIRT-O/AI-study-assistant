document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".pdf-input").forEach(input => {
        const label = input.closest(".upload-box")?.querySelector(".file-name");
        const uploadBox = input.closest(".upload-box");

        if (!label || !uploadBox) {
            return;
        }

        const defaultLabel = label.textContent.trim();

        input.addEventListener("change", () => {
            if (input.files && input.files.length > 0) {
                label.textContent = "📄 File uploaded";
                uploadBox.classList.add("is-file-selected");
            } else {
                label.textContent = defaultLabel;
                uploadBox.classList.remove("is-file-selected");
            }
        });
    });

    const navbar = document.querySelector(".navbar");

    if (!navbar) {
        return;
    }

    let lastScroll = window.scrollY;

    window.addEventListener("scroll", () => {
        const currentScroll = window.scrollY;

        if (currentScroll > lastScroll && currentScroll > 100) {
            navbar.classList.add("hide");
        } else {
            navbar.classList.remove("hide");
        }

        lastScroll = currentScroll;
    });
});