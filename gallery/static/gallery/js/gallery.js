document.addEventListener("DOMContentLoaded", function () {

    const images = document.querySelectorAll(
        ".image-link img"
    );

    images.forEach(function (image) {

        const link = image.closest(
            ".image-link"
        );

        function markLoaded() {

            link.classList.add(
                "loaded"
            );
        }

        function markFailed() {

            link.classList.add(
                "failed"
            );
        }

        if (image.complete) {

            if (image.naturalWidth > 0) {

                markLoaded();

            } else {

                markFailed();
            }

        } else {

            image.addEventListener(
                "load",
                markLoaded,
                { once: true }
            );

            image.addEventListener(
                "error",
                markFailed,
                { once: true }
            );
        }
    });
});
