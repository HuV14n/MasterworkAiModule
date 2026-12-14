from django.db import models


class Conversation(models.Model):
    character = models.ForeignKey(
        "character.Character",
        on_delete=models.CASCADE,
        related_name="ai_conversations",
        verbose_name="Персонаж",
    )
    title = models.CharField(
        max_length=200, blank=True, default="Новий діалог", verbose_name="Назва діалогу"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата оновлення")

    class Meta:
        verbose_name = "Діалог"
        verbose_name_plural = "Діалоги"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} — {self.character.name}"


class Message(models.Model):

    class Role(models.TextChoices):
        USER = "user", "Користувач"
        ASSISTANT = "assistant", "AI-персонаж"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="Діалог",
    )
    role = models.CharField(
        max_length=10, choices=Role.choices, verbose_name="Автор повідомлення"
    )
    content = models.TextField(verbose_name="Текст повідомлення")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")

    class Meta:
        verbose_name = "Повідомлення"
        verbose_name_plural = "Повідомлення"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.get_role_display()}: {self.content[:50]}"
