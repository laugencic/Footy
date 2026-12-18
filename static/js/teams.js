
document.addEventListener("DOMContentLoaded", () => {

    const nextBtn = document.getElementById("next");

    const teamIdInput = document.querySelector(
        'input[name="team_id_submitted"]'
    );

    if (!nextBtn || !teamIdInput) return;

    nextBtn.addEventListener("click", () => {

        const url = new URL(window.location.href);

        // Exclude the current club
        url.searchParams.set("exclude", teamIdInput.value);

        // Load another club using a GET request
        window.location.assign(url.toString());

    });

});
