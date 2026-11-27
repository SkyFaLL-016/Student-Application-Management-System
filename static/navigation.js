const menuToggle = document.getElementById("menu-toggle");
const navigation = document.getElementById("site-navigation");

if (menuToggle && navigation) {

    function setMenu(open) {

        navigation.classList.toggle("is-open", open);

        menuToggle.setAttribute(
            "aria-expanded",
            String(open)
        );

        menuToggle.setAttribute(
            "aria-label",
            open ? "Close navigation" : "Open navigation"
        );
    }

    menuToggle.addEventListener("click", () => {

        const isOpen =
            navigation.classList.contains("is-open");

        setMenu(!isOpen);
    });

    document.addEventListener("keydown", event => {

        if (
            event.key === "Escape" &&
            navigation.classList.contains("is-open")
        ) {
            setMenu(false);
            menuToggle.focus();
        }
    });

    window.addEventListener("resize", () => {

        if (window.innerWidth > 768) {
            setMenu(false);
        }
    });
}