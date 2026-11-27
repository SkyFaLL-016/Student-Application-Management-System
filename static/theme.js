
const themeToggle = document.getElementById("theme-toggle");
const root = document.documentElement;

function updateThemeButton() {
    const isDark = root.dataset.theme === "dark";

    const label = isDark
        ? "Switch to light mode"
        : "Switch to dark mode";

    themeToggle.setAttribute("aria-label", label);
    themeToggle.setAttribute("title", label);
}

themeToggle.addEventListener("click", () => {
    const currentTheme = root.dataset.theme;

    const newTheme = currentTheme === "dark"
        ? "light"
        : "dark";

    root.dataset.theme = newTheme;

    try {
        localStorage.setItem("sams-theme", newTheme);
    } catch (error) {
        // Theme switching still works without storage.
    }

    updateThemeButton();
});

updateThemeButton();
