document.addEventListener('DOMContentLoaded', () => {
    console.log('SkinNova loaded');
});

// ===============================
// REGISTER PASSWORD VALIDATION
// ===============================

const passwordInput = document.getElementById("password");
const confirmPasswordInput = document.getElementById("confirm_password");

if (passwordInput && confirmPasswordInput) {

    passwordInput.addEventListener("input", function () {

        const password = passwordInput.value;

        const lengthRule = document.getElementById("length-rule");
        const uppercaseRule = document.getElementById("uppercase-rule");
        const lowercaseRule = document.getElementById("lowercase-rule");
        const numberRule = document.getElementById("number-rule");
        const specialRule = document.getElementById("special-rule");

        // Minimum 8 characters
        if (password.length >= 8) {
            lengthRule.textContent = "✓ At least 8 characters";
            lengthRule.classList.add("valid");
        } else {
            lengthRule.textContent = "✗ At least 8 characters";
            lengthRule.classList.remove("valid");
        }

        // Uppercase
        if (/[A-Z]/.test(password)) {
            uppercaseRule.textContent = "✓ One uppercase letter";
            uppercaseRule.classList.add("valid");
        } else {
            uppercaseRule.textContent = "✗ One uppercase letter";
            uppercaseRule.classList.remove("valid");
        }

        // Lowercase
        if (/[a-z]/.test(password)) {
            lowercaseRule.textContent = "✓ One lowercase letter";
            lowercaseRule.classList.add("valid");
        } else {
            lowercaseRule.textContent = "✗ One lowercase letter";
            lowercaseRule.classList.remove("valid");
        }

        // Number
        if (/[0-9]/.test(password)) {
            numberRule.textContent = "✓ One number";
            numberRule.classList.add("valid");
        } else {
            numberRule.textContent = "✗ One number";
            numberRule.classList.remove("valid");
        }

        // Special character
        if (/[^A-Za-z0-9]/.test(password)) {
            specialRule.textContent = "✓ One special character";
            specialRule.classList.add("valid");
        } else {
            specialRule.textContent = "✗ One special character";
            specialRule.classList.remove("valid");
        }

        checkPasswordMatch();
    });

    confirmPasswordInput.addEventListener("input", checkPasswordMatch);

    function checkPasswordMatch() {

        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        const matchMessage = document.getElementById("password-match");

        if (confirmPassword === "") {
            matchMessage.textContent = "";
            matchMessage.classList.remove("valid");
            return;
        }

        if (password === confirmPassword) {
            matchMessage.textContent = "✓ Passwords match";
            matchMessage.classList.add("valid");
        } else {
            matchMessage.textContent = "✗ Passwords do not match";
            matchMessage.classList.remove("valid");
        }
    }
}