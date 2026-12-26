
document.addEventListener("DOMContentLoaded", () => {

    const slides = document.querySelectorAll(".hero-slide");
    const indicators = document.querySelectorAll(
        "#slide-indicators button"
    );

    const previous = document.getElementById("previous-slide");
    const next = document.getElementById("next-slide");
    const counter = document.getElementById("current-slide");
    const slideshow = document.querySelector(".home-hero");

    if (!slides.length || !slideshow) return;

    let currentIndex = 0;
    let slideshowInterval;

    function showSlide(index) {

        slides[currentIndex].classList.remove("active");
        indicators[currentIndex]?.classList.remove("active");

        currentIndex = (index + slides.length) % slides.length;

        slides[currentIndex].classList.add("active");
        indicators[currentIndex]?.classList.add("active");

        if (counter) {
            counter.textContent = String(currentIndex + 1).padStart(2, "0");
        }
    }

    function nextSlide() {
        showSlide(currentIndex + 1);
    }

    function previousSlide() {
        showSlide(currentIndex - 1);
    }

    function startSlideshow() {
        stopSlideshow();

        slideshowInterval = setInterval(nextSlide, 6000);
    }

    function stopSlideshow() {
        clearInterval(slideshowInterval);
    }

    next?.addEventListener("click", () => {
        nextSlide();
        startSlideshow();
    });

    previous?.addEventListener("click", () => {
        previousSlide();
        startSlideshow();
    });

    indicators.forEach((indicator, index) => {

        indicator.addEventListener("click", () => {
            showSlide(index);
            startSlideshow();
        });

    });

    slideshow.addEventListener("mouseenter", stopSlideshow);
    slideshow.addEventListener("mouseleave", startSlideshow);

    startSlideshow();

});
