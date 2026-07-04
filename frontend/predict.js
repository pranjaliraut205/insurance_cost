// Determine the base URL dynamically
const BASE_URL = window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost"
    ? "http://127.0.0.1:8000"
    : "";  // empty means same domain on deployed server


window.onload = function () {

    const isLoggedIn =
        localStorage.getItem("isLoggedIn");

    if (!isLoggedIn) {
        window.location.href =
            "/frontend/login.html";
        return;
    }

    const username =
        localStorage.getItem("userName");

    if (username) {
        document.getElementById("name").value =
            username;
    }
};

function validateForm() {
    console.log("VALIDATE FUNCTION CALLED");
    let valid = true;

    const name = document.getElementById("name").value.trim();
    const age = document.getElementById("age").value;
    const gender = document.getElementById("gender").value;
    const bmi = document.getElementById("bmi").value;
    const children = document.getElementById("children").value;
    const smoker = document.getElementById("smoker").value;
    const region = document.getElementById("region").value;

    // Clear previous errors
    document.querySelectorAll(".error").forEach(e => e.innerText = "");

    if (name === "") {
        document.getElementById("nameError").innerText = "Please enter your name";
        valid = false;
    }

    if (age === "" || age < 1 || age > 100) {
        document.getElementById("ageError").innerText = "Enter valid age (1–100)";
        valid = false;
    }

    if (gender === "") {
        document.getElementById("genderError").innerText = "Select gender";
        valid = false;
    }

    if (bmi === "" || bmi < 10 || bmi > 60) {
        document.getElementById("bmiError").innerText = "BMI must be between 10–60";
        valid = false;
    }

    if (children === "" || children < 0 || children > 10) {
        document.getElementById("childrenError").innerText = "Children 0–10 only";
        valid = false;
    }

    if (smoker === "") {
        document.getElementById("smokerError").innerText = "Select smoker option";
        valid = false;
    }

    if (region === "") {
        document.getElementById("regionError").innerText = "Select region";
        valid = false;
    }

    if (!valid) return;

   const data = {

    fullname: localStorage.getItem("userName"),

    email: localStorage.getItem("userEmail"),

    age: parseInt(age),
    gender: gender,
    bmi: parseFloat(bmi),
    children: parseInt(children),
    smoker: smoker,
    region: region
};

    fetch(`${BASE_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(result => {
        console.log(result);

        // show price
        document.querySelector(".price").innerText =
            "₹ " + result.predicted_cost;

        // show name in status
        document.getElementById("statusText").innerText =
            "✅ Hello, " + name + "! Prediction successful";
        document.getElementById("statusText").style.color = "green";

        // date from backend
        const dateVal = result.prediction_date;
        document.getElementById("predictionDate").innerText =
            dateVal ? dateVal : "Not available";
    })
    .catch(err => {
        console.error(err);

        // show unsuccessful message in red
        document.getElementById("statusText").innerText =
            "❌ Prediction unsuccessful";
        document.getElementById("statusText").style.color = "red";

        document.querySelector(".price").innerText ="₹ " + Number(result.predicted_cost).toFixed(2);
        document.getElementById("predictionDate").innerText = "—";
    });
}

function logout() {

    localStorage.clear();

    window.location.href = "/frontend/login.html";
}