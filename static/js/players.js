document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("player_answer");
    const answerInput = document.getElementById("answer");
    const nextBtn = document.getElementById("next");
    const playerIdInput = form.querySelector('input[name="player_id_submitted"]');

    // ---------- submit the guess ----------
    form.addEventListener("submit", (e) => {
        // let the browser do the normal POST — the view needs CSRF + player_id.
        // Only guard against empty submissions.
        if (!answerInput.value.trim()) {
            e.preventDefault();
            answerInput.focus();
            return;
        }
        // optional: disable the submit button so double-clicks don't double-post
        const submitBtn = document.getElementById("submit");
        submitBtn.disabled = true;
        submitBtn.textContent = "Checking...";
    });

    // ---------- "Next" button ----------
    if (nextBtn) {
        nextBtn.addEventListener("click", () => {
            // Ask the server for a new random player.
            // Easiest: reload the page — the view already picks a random player
            // on every GET, so a plain reload gives you the next one.
            window.location.reload();
        });
    }

    // ---------- nice-to-have: Enter key from the input ----------
    answerInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();          // don't double-submit via implicit form submission
            form.requestSubmit();        // fires the submit handler above
        }
    });
});