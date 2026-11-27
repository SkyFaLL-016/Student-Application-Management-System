document.querySelectorAll("[data-password-toggle]")
    .forEach(button => {

        button.addEventListener("click", () => {

            const field = document.getElementById(
                button.dataset.passwordToggle
            );

            if (!field) return;

            const isHidden = field.type === "password";

            field.type = isHidden ? "text" : "password";

            button.textContent = isHidden
                ? "Hide"
                : "Show";

            button.setAttribute(
                "aria-label",
                isHidden
                    ? "Hide password"
                    : "Show password"
            );

        });

    });