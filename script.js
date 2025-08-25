document.getElementById("resume-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const formData = new FormData();
    formData.append("file", document.getElementById("resume-file").files[0]);

    try {
        const response = await fetch("http://127.0.0.1:5000/predict", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            alert("Error: " + error.error);
            return;
        }

        const result = await response.json();
        document.getElementById("ats-score").textContent = result.ATS_score;
    } catch (error) {
        alert("Error: " + error.message);
    }
});
