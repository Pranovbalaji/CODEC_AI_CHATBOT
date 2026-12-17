document.addEventListener("DOMContentLoaded", () => {

    const chatForm = document.getElementById("chatForm");
    const messageInput = document.getElementById("messageInput");
    const sendButton = document.getElementById("sendButton");

    const messagesContainer =
        document.getElementById("messagesContainer");

    const welcomeCard =
        document.getElementById("welcomeCard");

    const clearChatButton =
        document.getElementById("clearChatButton");

    const characterCount =
        document.getElementById("characterCount");

    let isSending = false;

    function scrollToBottom() {
        const chatContent = document.getElementById("chatContent");

        chatContent.scrollTop = chatContent.scrollHeight;
    }

    function hideWelcome() {
        const welcome = document.getElementById("welcomeCard");

        if (welcome) {
            welcome.remove();
        }
    }

    function showWelcome() {
        if (!document.getElementById("welcomeCard")) {
            messagesContainer.appendChild(
                welcomeCard.cloneNode(true)
            );

            const newCard =
                document.getElementById("welcomeCard");

            if (newCard) {
                newCard.removeAttribute("id");
            }
        }
    }

    function appendMessage(role, content, meta = null) {

        hideWelcome();

        const row = document.createElement("div");

        row.className = `message-row ${role}`;

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";
        avatar.textContent = role === "user" ? "YOU" : "AI";

        const body = document.createElement("div");

        body.className = "message-body";

        const bubble = document.createElement("div");

        bubble.className = "message-bubble";

        // textContent prevents HTML injection from messages.
        bubble.textContent = content;

        body.appendChild(bubble);

        if (meta) {

            const metadata = document.createElement("div");

            metadata.className = "message-meta";
            metadata.textContent = meta;

            body.appendChild(metadata);
        }

        row.appendChild(avatar);
        row.appendChild(body);

        messagesContainer.appendChild(row);

        scrollToBottom();
    }

    function showTyping() {

        hideWelcome();

        const row = document.createElement("div");

        row.className = "message-row assistant";
        row.id = "typingIndicator";

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";
        avatar.textContent = "AI";

        const body = document.createElement("div");

        body.className = "message-body";

        const bubble = document.createElement("div");

        bubble.className = "message-bubble";

        const indicator = document.createElement("div");

        indicator.className = "typing-indicator";

        for (let i = 0; i < 3; i++) {
            indicator.appendChild(document.createElement("span"));
        }

        bubble.appendChild(indicator);
        body.appendChild(bubble);

        row.appendChild(avatar);
        row.appendChild(body);

        messagesContainer.appendChild(row);

        scrollToBottom();
    }

    function removeTyping() {

        const indicator =
            document.getElementById("typingIndicator");

        if (indicator) {
            indicator.remove();
        }
    }

    function showError(message) {

        const error = document.createElement("div");

        error.className = "error-message";
        error.textContent = message;

        messagesContainer.appendChild(error);

        scrollToBottom();
    }

    async function sendMessage(message) {

        if (isSending || !message.trim()) {
            return;
        }

        isSending = true;

        sendButton.disabled = true;
        messageInput.disabled = true;

        appendMessage("user", message);

        messageInput.value = "";
        updateCharacterCount();
        adjustTextarea();

        showTyping();

        try {

            const response = await fetch("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message
                })

            });

            const data = await response.json();

            removeTyping();

            if (!response.ok || !data.success) {
                throw new Error(
                    data.error || "Unable to process your message."
                );
            }

            const score =
                Number(data.confidence).toFixed(2);

            const metadata =
                `Intent: ${data.intent} · Match score: ${score}`;

            appendMessage(
                "assistant",
                data.reply,
                metadata
            );

        } catch (error) {

            removeTyping();

            showError(
                error.message || "Something went wrong. Please try again."
            );

        } finally {

            isSending = false;

            sendButton.disabled = false;
            messageInput.disabled = false;

            messageInput.focus();
        }
    }

    async function loadHistory() {

        try {

            const response = await fetch("/api/history");

            if (!response.ok) {
                throw new Error("Could not load chat history.");
            }

            const data = await response.json();

            if (!data.success) {
                throw new Error("Could not retrieve conversation history.");
            }

            if (data.messages.length === 0) {
                return;
            }

            hideWelcome();

            data.messages.forEach(message => {

                let metadata = null;

                if (message.role === "assistant" && message.intent) {

                    const score =
                        message.confidence !== null
                            ? Number(message.confidence).toFixed(2)
                            : "N/A";

                    metadata =
                        `Intent: ${message.intent} · Match score: ${score}`;
                }

                appendMessage(
                    message.role,
                    message.content,
                    metadata
                );

            });

        } catch (error) {

            showError("Unable to load previous conversations.");

        }
    }

    async function clearHistory() {

        if (isSending) {
            return;
        }

        const confirmed = window.confirm(
            "Are you sure you want to clear this conversation?"
        );

        if (!confirmed) {
            return;
        }

        clearChatButton.disabled = true;

        try {

            const response = await fetch("/api/history", {
                method: "DELETE"
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error("Unable to clear conversation.");
            }

            messagesContainer.replaceChildren();

            const newWelcome = welcomeCard.cloneNode(true);

            messagesContainer.appendChild(newWelcome);

            messageInput.value = "";
            updateCharacterCount();
            adjustTextarea();

        } catch (error) {

            window.alert(error.message);

        } finally {

            clearChatButton.disabled = false;
        }
    }

    function updateCharacterCount() {

        characterCount.textContent =
            `${messageInput.value.length} / 1000`;
    }

    function adjustTextarea() {

        messageInput.style.height = "auto";

        messageInput.style.height =
            Math.min(messageInput.scrollHeight, 120) + "px";
    }

    chatForm.addEventListener("submit", event => {

        event.preventDefault();

        sendMessage(messageInput.value.trim());

    });

    messageInput.addEventListener("input", () => {

        updateCharacterCount();
        adjustTextarea();

    });

    messageInput.addEventListener("keydown", event => {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();

            chatForm.requestSubmit();
        }

    });

    clearChatButton.addEventListener(
        "click",
        clearHistory
    );

    messagesContainer.addEventListener("click", event => {

        const suggestion =
            event.target.closest(".suggestion-button");

        if (suggestion) {

            const message = suggestion.dataset.message;

            if (message) {
                sendMessage(message);
            }
        }

    });

    loadHistory();

    messageInput.focus();

    updateCharacterCount();

});