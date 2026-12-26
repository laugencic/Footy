
document.addEventListener("DOMContentLoaded", () => {

    const nextBtn = document.getElementById("next");
    const playerIdInput = document.querySelector(
        'input[name="player_id_submitted"]'
    );

    if (!nextBtn) return;

    nextBtn.addEventListener("click", () => {

        const url = new URL(window.location.href);

        if (playerIdInput) {
            url.searchParams.set("exclude", playerIdInput.value);
        }

        // Navigate to a fresh GET request
        window.location.assign(url.toString());

    });

});
