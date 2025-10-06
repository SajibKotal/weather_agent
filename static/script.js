


const chatInput = document.querySelector('.chat-input textarea');
const sendChatBtn = document.querySelector('.chat-input button');
const chatbox = document.querySelector(".chatbox");
const chatWidget = document.getElementById("chatWidget");
const openChatBtn = document.getElementById("openChatBtn");

let userMessage;

const createChatLi = (message, className) => {
    const chatLi = document.createElement("li");
    chatLi.classList.add("chat", className);
    chatLi.innerHTML = `<p>${message}</p>`;
    return chatLi;
};

const generateResponse = (incomingChatLi) => {
    const messageElement = incomingChatLi.querySelector("p");

    fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        message: userMessage
        
    })
    })
    .then(res => res.json())
    .then(data => {
    messageElement.textContent = data.response;
    })
    .catch(() => {
    messageElement.classList.add("error");
    messageElement.textContent = "Oops! Something went wrong.";
    })
    .finally(() => chatbox.scrollTo(0, chatbox.scrollHeight));
};

const handleChat = () => {
    userMessage = chatInput.value.trim();
    if (!userMessage) return;

    chatbox.appendChild(createChatLi(userMessage, "chat-outgoing"));
    chatbox.scrollTo(0, chatbox.scrollHeight);
    chatInput.value = "";

    setTimeout(() => {
    const incomingChatLi = createChatLi("Thinking...", "chat-incoming");
    chatbox.appendChild(incomingChatLi);
    chatbox.scrollTo(0, chatbox.scrollHeight);
    generateResponse(incomingChatLi);
    }, 200);
};

sendChatBtn.addEventListener("click", handleChat);
// Enter to send, Shift+Enter for newline
chatInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
        if (!e.shiftKey) {
            e.preventDefault(); // prevent newline
            handleChat();       // send message
        }
        // Shift+Enter → allow newline
    }
});

function cancel() {
    chatWidget.style.display = "none";
    openChatBtn.style.display = "block";
}

function openChat() {
    chatWidget.style.display = "flex";
    openChatBtn.style.display = "none";
    // 👇 Add initial assistant message
    const welcomeMsg = "I am a weather assistant. I can provide you with weather information for various cities. Just let me know the city you're interested in.";
    const welcomeLi = createChatLi(welcomeMsg, "chat-incoming");

    // Clear old messages if you want fresh start
    chatbox.innerHTML = "";

    chatbox.appendChild(welcomeLi);
    chatbox.scrollTo(0, chatbox.scrollHeight);
}