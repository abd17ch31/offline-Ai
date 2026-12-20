
const chatMessages = document.getElementById("chat-messages");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat");
const chatHistory = document.getElementById("chat-history");

let conversation = [];
let currentConversationId = null;


// DISPLAY MESSAGE

function addMessage(role, content) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${role}-message`;

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = role === "user" ? "YOU" : "LOCAL AI";

    const text = document.createElement("div");
    text.className = "message-content";
    text.textContent = content;

    messageDiv.appendChild(label);
    messageDiv.appendChild(text);

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// SHOW WELCOME SCREEN

function showWelcome() {
    chatMessages.innerHTML = `
        <div class="welcome-screen" id="welcome-screen">
            <div class="ai-icon">✦</div>
            <h1>How can I help you?</h1>
            <p>Your personal AI assistant is ready.</p>
        </div>
    `;
}


// LOAD CHAT HISTORY

async function loadChatHistory() {
    try {
        const response = await fetch("/api/conversations");
        const chats = await response.json();

        chatHistory.innerHTML = "";

        chats.forEach(chat => {
            const item = document.createElement("button");
            item.className = "history-item";
            item.textContent = chat.title;
            item.dataset.id = chat.id;

            if (chat.id === currentConversationId) {
                item.classList.add("active");
            }

            item.addEventListener("click", () => {
                openConversation(chat.id);
            });

            chatHistory.appendChild(item);
        });

    } catch (error) {
        console.error("Could not load chat history:", error);
    }
}


// OPEN OLD CONVERSATION

async function openConversation(chatId) {
    try {
        const response = await fetch(`/api/conversations/${chatId}`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not open conversation");
        }

        currentConversationId = chatId;

        conversation = data.messages.map(message => ({
            role: message.role,
            content: message.content
        }));

        chatMessages.innerHTML = "";

        if (conversation.length === 0) {
            showWelcome();
        } else {
            conversation.forEach(message => {
                addMessage(message.role, message.content);
            });
        }

        loadChatHistory();

    } catch (error) {
        alert(error.message);
    }
}


// SEND MESSAGE

async function sendMessage() {
    const message = messageInput.value.trim();

    if (!message || sendButton.disabled) return;

    document.getElementById("welcome-screen")?.remove();

    addMessage("user", message);

    conversation.push({
        role: "user",
        content: message
    });

    messageInput.value = "";
    messageInput.style.height = "auto";
    sendButton.disabled = true;

    const loadingDiv = document.createElement("div");
    loadingDiv.className = "message assistant-message";
    loadingDiv.id = "loading-message";
    loadingDiv.textContent = "Thinking...";
    chatMessages.appendChild(loadingDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                messages: conversation,
                conversation_id: currentConversationId
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong");
        }

        currentConversationId = data.conversation_id;

        conversation.push({
            role: "assistant",
            content: data.reply
        });

        loadingDiv.remove();
        addMessage("assistant", data.reply);

        await loadChatHistory();

    } catch (error) {
        loadingDiv.remove();

        conversation.pop();

        addMessage(
            "assistant",
            "Error: " + error.message
        );

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
}


// NEW CHAT

newChatButton.addEventListener("click", () => {
    conversation = [];
    currentConversationId = null;

    showWelcome();
    loadChatHistory();
});


// SEND BUTTON

sendButton.addEventListener("click", sendMessage);


// ENTER TO SEND

messageInput.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});


// AUTO RESIZE TEXTAREA

messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";
    messageInput.style.height =
        Math.min(messageInput.scrollHeight, 150) + "px";
});


// INITIAL LOAD

loadChatHistory();
