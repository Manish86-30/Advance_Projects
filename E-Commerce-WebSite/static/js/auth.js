const container = document.getElementById('container');
const signUpBtn = document.getElementById('signUpBtn');
const signInBtn = document.getElementById('signInBtn');

signUpBtn.addEventListener('click', () => {
    container.classList.add("right-panel-active");
});

signInBtn.addEventListener('click', () => {
    container.classList.remove("right-panel-active");
});

// Detect navbar links (?form=login or ?form=register)

const params = new URLSearchParams(window.location.search);
const action = params.get("action");

if (action === "register") {
    container.classList.add("right-panel-active");
} else {
    container.classList.remove("right-panel-active");
}



setTimeout(() => {
    const messages = document.querySelectorAll('.alert');
    messages.forEach(msg => {
        msg.style.transition = "opacity 0.5s ease";
        msg.style.opacity = "0";
        setTimeout(() => msg.remove(), 500);
    });
}, 3000);