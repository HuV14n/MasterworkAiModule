let activePopup = null;
let previousFocus = null;
let previousBodyOverflow = "";

function openPopup(popupId) {
  const popup = document.getElementById(popupId);

  if (!popup) return;

  // Закриваємо попереднє вікно, якщо воно відкрите
  if (activePopup && activePopup !== popup) {
    closePopup();
  }

  previousFocus = document.activeElement;
  previousBodyOverflow = document.body.style.overflow;

  activePopup = popup;

  popup.style.display = "flex";
  popup.setAttribute("aria-hidden", "false");

  document.body.style.overflow = "hidden";

  // Переміщуємо фокус на кнопку закриття
  const closeButton = popup.querySelector(".popup-close");

  if (closeButton) {
    closeButton.focus();
  }
}

function closePopup() {
  if (!activePopup) return;

  activePopup.style.display = "none";
  activePopup.setAttribute("aria-hidden", "true");

  activePopup = null;

  document.body.style.overflow = previousBodyOverflow;

  // Повертаємо фокус на елемент, який відкрив вікно
  if (previousFocus && previousFocus.focus) {
    previousFocus.focus();
  }
}

// Обробка кліків та клавіатури
document.addEventListener("DOMContentLoaded", function () {
  // Закриття кліком на затемнену область
  document.querySelectorAll(".popup").forEach(function (popup) {
    popup.addEventListener("click", function (event) {
      if (event.target === popup) {
        closePopup();
      }
    });
  });

  // Кнопки закриття
  document.querySelectorAll(".popup-close").forEach(function (button) {
    button.addEventListener("click", closePopup);
  });

  document.addEventListener("keydown", function (event) {
    if (!activePopup) return;

    // Escape — закрити вікно
    if (event.key === "Escape") {
      event.preventDefault();
      closePopup();
    }

    // Ctrl + Enter або Cmd + Enter — відправити форму
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      event.preventDefault();

      const form = activePopup.querySelector("form");

      if (form) {
        form.requestSubmit();
      }
    }
  });
});
