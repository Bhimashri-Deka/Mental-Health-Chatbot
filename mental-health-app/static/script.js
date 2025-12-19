const motivationalMessages = [
    "You’re doing your best 🌸",
    "It’s okay to take things one step at a time 💙",
    "You matter, even on hard days 🌱",
    "You’re not alone — I’m here with you 🤍",
    "Take a deep breath, you’re safe here 🌿",
    "Healing is not linear, and that’s okay ✨"
];
function showMotivation() {
    const msg = motivationalMessages[
        Math.floor(Math.random() * motivationalMessages.length)
    ];

    const chatBox = document.getElementById("chat-box");
    const botDiv = document.createElement("div");
    botDiv.className = "bot-msg";
    botDiv.innerText = msg;

    chatBox.appendChild(botDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}



async function sendMessage() {
  const input = document.getElementById("user-input");
  const message = input.value.trim();
  if (!message) return;

  const chatBox = document.getElementById("chat-box");

  chatBox.innerHTML += `<div class="user">You: ${message}</div>`;
  input.value = "";

  const response = await fetch("/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ message: message })
  });

  const data = await response.json();
  chatBox.innerHTML += `<div class="bot">Bot: ${data.reply}</div>`;

  // ✅ ADD THIS BLOCK (RIGHT HERE)
  if (Math.random() < 0.3) {
    setTimeout(showMotivation, 800);
  }

  chatBox.scrollTop = chatBox.scrollHeight;
}
const startBtn = document.getElementById("startBtn");
const disclaimer = document.getElementById("calmDisclaimer");

// Hide if already started
if (localStorage.getItem("started") === "true") {
  startBtn.style.display = "none";
  disclaimer.style.display = "none";
}

// On click
startBtn.addEventListener("click", () => {
  localStorage.setItem("started", "true");

  startBtn.classList.add("fade-out");
  disclaimer.classList.add("fade-out");

  setTimeout(() => {
    startBtn.style.display = "none";
    disclaimer.style.display = "none";
  }, 500);
});
