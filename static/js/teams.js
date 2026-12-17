document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("team_answer");
    if (!form) return;                       // fail loud-ish but don't crash

    const submitBtn = form.querySelector('button[type="submit"]');
    const nextBtn = document.getElementById("next");
    const inputs = form.querySelectorAll('input[type="text"], input[type="number"]');

    form.addEventListener("submit", (e) => {
        const anyFilled = Array.from(inputs).some(i => i.value.trim() !== "");
        if (!anyFilled) {
            e.preventDefault();
            inputs[0].focus();
            return;
        }
        submitBtn.disabled = true;
        submitBtn.textContent = "Checking...";
    });

    nextBtn.addEventListener("click", () => {
        window.location.href = window.location.pathname;   // clean GET
    });
});