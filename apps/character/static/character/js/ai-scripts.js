const aiButton = document.getElementById("aiAssistantButton");
const aiWindow = document.getElementById("aiAssistantWindow");
const closeAiButton = document.getElementById("closeAiAssistant");

const selection = document.getElementById("characterSelection");
const chat = document.getElementById("aiChat");

const windowTitle = document.getElementById("aiWindowTitle");
const messagesContainer = document.getElementById("aiChatMessages");
const messageInput = document.getElementById("aiMessageInput");

const sendButton = document.getElementById("sendAiMessage");
const backButton = document.getElementById("backToCharacters");
const clearButton = document.getElementById("clearAiHistory");

const csrfToken = document.querySelector(
  "#csrfForm [name=csrfmiddlewaretoken]",
).value;

let selectedCharacterId = null;
let selectedCharacterName = "";
let conversationId = null;
let isSending = false;

// Відкриття та закриття вікна
aiButton.addEventListener("click", () => {
  aiWindow.classList.toggle("active");
});

closeAiButton.addEventListener("click", () => {
  aiWindow.classList.remove("active");
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    aiWindow.classList.remove("active");
  }
});

// Додавання повідомлення до чату
function addMessage(content, role) {
  const message = document.createElement("div");
  message.classList.add("ai-message", role);

  message.textContent = content;
  messagesContainer.appendChild(message);

  messagesContainer.scrollTop = messagesContainer.scrollHeight;

  return message;
}

// Завантаження історії діалогу
async function loadConversation(characterId) {
  messagesContainer.innerHTML = "";
  conversationId = null;

  try {
    const response = await fetch(`/ai/conversation/${characterId}/`);

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Не вдалося завантажити діалог.");
    }

    conversationId = data.conversation_id;

    data.messages.forEach((message) => {
      const role = message.role === "user" ? "user" : "assistant";
      addMessage(message.content, role);
    });
  } catch (error) {
    addMessage(error.message, "error");
  }
}

// Вибір персонажа
document.querySelectorAll(".ai-character-option").forEach((button) => {
  button.addEventListener("click", async () => {
    selectedCharacterId = button.dataset.characterId;
    selectedCharacterName = button.dataset.characterName;

    selection.style.display = "none";
    chat.style.display = "flex";

    windowTitle.textContent = selectedCharacterName;

    await loadConversation(selectedCharacterId);

    messageInput.focus();
  });
});

// Повернення до вибору персонажа
backButton.addEventListener("click", () => {
  chat.style.display = "none";
  selection.style.display = "block";

  windowTitle.textContent = "AI-помічник";

  selectedCharacterId = null;
  selectedCharacterName = "";
  conversationId = null;

  messagesContainer.innerHTML = "";
});

// Надсилання повідомлення
async function sendMessage() {
  const message = messageInput.value.trim();

  if (!message || !selectedCharacterId || isSending) {
    return;
  }

  isSending = true;
  sendButton.disabled = true;

  messageInput.value = "";

  addMessage(message, "user");

  const loadingMessage = addMessage(
    "Персонаж формує відповідь...",
    "assistant",
  );

  try {
    const response = await fetch("/ai/send-message/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      body: JSON.stringify({
        character_id: selectedCharacterId,
        conversation_id: conversationId,
        message: message,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Не вдалося отримати відповідь.");
    }

    conversationId = data.conversation_id;

    loadingMessage.textContent = data.assistant_message.content;
  } catch (error) {
    loadingMessage.textContent = error.message;
    loadingMessage.classList.add("error");
  } finally {
    isSending = false;
    sendButton.disabled = false;
    messageInput.focus();
  }
}

sendButton.addEventListener("click", sendMessage);

// Надсилання повідомлення клавішею Enter
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

// Очищення історії
clearButton.addEventListener("click", async () => {
  if (!selectedCharacterId || isSending) {
    return;
  }

  if (!confirm("Видалити всю історію спілкування з цим персонажем?")) {
    return;
  }

  try {
    const response = await fetch("/ai/clear-conversation/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      body: JSON.stringify({
        character_id: selectedCharacterId,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Не вдалося очистити історію.");
    }

    messagesContainer.innerHTML = "";
  } catch (error) {
    alert(error.message);
  }
});
