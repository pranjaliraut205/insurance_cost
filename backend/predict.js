function validateForm() {
    let valid = true;

    // Get values
    const age = document.getElementById("age").value;
    const gender = document.getElementById("gender").value;
    const bmi = document.getElementById("bmi").value;
    const children = document.getElementById("children").value;
    const smoker = document.getElementById("smoker").value;
    const region = document.getElementById("region").value;

    // Clear errors
    document.querySelectorAll(".error").forEach(e => e.innerText = "");

    // Age validation
    if (age === "" || age < 1 || age > 100) {
        document.getElementById("ageError").innerText = "Enter valid age (1–100)";
        valid = false;
    }

    // Gender
    if (gender === "") {
        document.getElementById("genderError").innerText = "Select gender";
        valid = false;
    }

    // BMI
    if (bmi === "" || bmi < 10 || bmi > 60) {
        document.getElementById("bmiError").innerText = "BMI must be between 10–60";
        valid = false;
    }

    // Children
    if (children === "" || children < 0 || children > 10) {
        document.getElementById("childrenError").innerText = "Children 0–10 only";
        valid = false;
    }

    // Smoker
    if (smoker === "") {
        document.getElementById("smokerError").innerText = "Select smoker option";
        valid = false;
    }

    // Region
    if (region === "") {
        document.getElementById("regionError").innerText = "Select region";
        valid = false;
    }

    // If valid → show dummy prediction
    if (valid) {
        document.querySelector(".price").innerText = "₹ 18,500";
        document.querySelector(".result-card p").innerText = "Prediction successful ✅";
    }
}
