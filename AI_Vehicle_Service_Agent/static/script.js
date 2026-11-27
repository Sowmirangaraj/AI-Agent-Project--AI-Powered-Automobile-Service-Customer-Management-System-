
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const chatMessages = document.getElementById("chat-messages");
const typingIndicator = document.getElementById("typing-indicator");
const sendButton = document.getElementById("send-button");


// Scroll chat to latest message
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Add a message to the chat window
function addMessage(role, message) {

    const welcome = chatMessages.querySelector(".welcome-message");

    if (welcome) {
        welcome.remove();
    }

    const row = document.createElement("div");
    row.className = `message-row ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    const heading = document.createElement("strong");

    heading.textContent =
        role === "user" ? "You" : "AI Assistant";

    const paragraph = document.createElement("p");

    // Use textContent to safely display customer and AI messages.
    paragraph.textContent = message;

    bubble.appendChild(heading);
    bubble.appendChild(paragraph);

    row.appendChild(bubble);

    chatMessages.appendChild(row);

    scrollToBottom();
}


// Send customer message to Flask
async function sendMessage(message) {

    message = message.trim();

    if (!message) {
        return;
    }

    addMessage("user", message);

    messageInput.value = "";

    sendButton.disabled = true;
    typingIndicator.hidden = false;

    try {

        const response = await fetch("/assistant", {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-Requested-With": "XMLHttpRequest"
            },

            body: JSON.stringify({
                message: message
            })

        });

        if (!response.ok) {
            throw new Error("Server request failed.");
        }

        const data = await response.json();

        addMessage(
            "assistant",
            data.answer || "Sorry, no response was received."
        );

    } catch (error) {

        console.error("Chat error:", error);

        addMessage(
            "assistant",
            "Unable to connect to the server. Please try again."
        );

    } finally {

        typingIndicator.hidden = true;
        sendButton.disabled = false;
        messageInput.focus();

    }
}


// Handle chat form
chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    const message = messageInput.value;

    sendMessage(message);

});


// Handle suggested questions
document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function() {

        const message = this.dataset.message;

        sendMessage(message);

    });

});


// Show latest conversation when page loads
window.addEventListener("load", function() {

    scrollToBottom();

    messageInput.focus();

});
