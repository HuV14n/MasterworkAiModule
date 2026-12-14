import json
from unittest.mock import Mock, patch

import requests

from django.contrib.auth.models import User
from django.http import Http404
from django.test import TestCase, RequestFactory

from apps.character.models import (
    Character,
    Race,
    CharacterClass,
    Ability,
    Spell,
    CustomAbility,
    InventoryItem,
    CharacterCharacteristics,
    Personalisation,
    Alignment,
)

from .models import Conversation, Message
from . import views
from .services.character_context import get_character_context
from .services.prompt_builder import build_prompt
from .services.ollama_client import OllamaClient

# ==========================================================
# 1. Тестування формування контексту персонажа
# ==========================================================

class CharacterContextTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword",
        )

        self.race = Race.objects.create(name="Ельф")
        self.character_class = CharacterClass.objects.create(name="Маг")

        self.character = Character.objects.create(
            user=self.user,
            name="Еларіон",
            lvl=5,
            race=self.race,
            characterClass=self.character_class,
        )

    def test_basic_character_information(self):
        """Перевірка формування основної інформації персонажа."""

        context = get_character_context(self.character)

        self.assertIn("Ім'я: Еларіон", context)
        self.assertIn("Рівень: 5", context)
        self.assertIn("Раса: Ельф", context)
        self.assertIn("Клас: Маг", context)

    def test_character_characteristics(self):
        """Перевірка додавання характеристик персонажа."""

        stats = self.character.characteristics
        stats.strengthValue = 15
        stats.dexterityValue = 14
        stats.constitutionValue = 12
        stats.intelligenceValue = 18
        stats.wisdomValue = 13
        stats.charismaValue = 10
        stats.save()

        context = get_character_context(self.character)

        self.assertIn("Характеристики:", context)
        self.assertIn("Сила: 15", context)
        self.assertIn("Спритність: 14", context)
        self.assertIn("Інтелект: 18", context)

    def test_personality_information(self):
        """Перевірка додавання особистих характеристик."""

        personality = self.character.Personalization
        personality.background = "Мандрівник"
        personality.ideals = "Знання та мудрість"
        personality.traits = "Спокійний та уважний"
        personality.weaknesses = "Надмірна цікавість"
        personality.save()

        context = get_character_context(self.character)

        self.assertIn("Особистість та передісторія:", context)
        self.assertIn("Передісторія: Мандрівник", context)
        self.assertIn("Ідеали: Знання та мудрість", context)
        self.assertIn("Риси характеру: Спокійний та уважний", context)

    def test_race_and_class_abilities(self):
        """Перевірка додавання здібностей раси та класу."""

        race_ability = Ability.objects.create(
            name="Темний зір",
            description="Здатність бачити в темряві.",
        )

        class_ability = Ability.objects.create(
            name="Магічне відновлення",
            description="Відновлення магічних ресурсів.",
        )

        self.race.abilities.add(race_ability)
        self.character_class.abilities.add(class_ability)

        context = get_character_context(self.character)

        self.assertIn("Здібності раси:", context)
        self.assertIn("Темний зір", context)

        self.assertIn("Здібності класу:", context)
        self.assertIn("Магічне відновлення", context)

    def test_custom_abilities(self):
        """Перевірка додавання власних здібностей персонажа."""

        CustomAbility.objects.create(
            character=self.character,
            name="Вогняний дотик",
            description="Створює невеликий потік полум'я.",
        )

        context = get_character_context(self.character)

        self.assertIn("Власні здібності:", context)
        self.assertIn("Вогняний дотик", context)

    def test_spells(self):
        """Перевірка додавання відомих заклинань."""

        spell = Spell.objects.create(
            name="Вогняна куля",
            spellLevel=3,
            castingTime="1 дія",
            range="150 футів",
            duration="Миттєво",
            components="В, С, М",
            description="Створює вибух вогню.",
        )

        self.character.spells.add(spell)

        context = get_character_context(self.character)

        self.assertIn("Відомі заклинання:", context)
        self.assertIn("Вогняна куля (рівень 3)", context)

    def test_inventory(self):
        """Перевірка додавання предметів інвентарю."""

        InventoryItem.objects.create(
            character=self.character,
            name="Зілля лікування",
            quantity=2,
        )

        context = get_character_context(self.character)

        self.assertIn("Інвентар:", context)
        self.assertIn("Зілля лікування — кількість: 2", context)

    def test_missing_optional_data(self):
        """Перевірка роботи за відсутності додаткових даних."""

        self.character.characteristics.delete()
        self.character.Personalization.delete()

        self.character.refresh_from_db()

        context = get_character_context(self.character)

        self.assertIn("Ім'я: Еларіон", context)
        self.assertNotIn("Характеристики:", context)
        self.assertNotIn("Особистість та передісторія:", context)


# ==========================================================
# 2. Тестування побудови запиту до мовної моделі
# ==========================================================


class PromptBuilderTests(TestCase):

    def test_system_prompt_contains_character_context(self):
        """Перевірка додавання профілю персонажа до системного запиту."""

        character_context = "Ім'я: Еларіон\nРаса: Ельф"

        messages = build_prompt(character_context, [])

        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn(character_context, messages[0]["content"])

    def test_system_prompt_contains_language_rules(self):
        """Перевірка наявності правил спілкування українською мовою."""

        messages = build_prompt("Профіль персонажа", [])

        system_prompt = messages[0]["content"]

        self.assertIn("Завжди спілкуйся українською мовою", system_prompt)
        self.assertIn("Не змішуй українську мову з російською", system_prompt)
        self.assertIn("Не виходь із ролі персонажа", system_prompt)

    def test_dialogue_history_is_added(self):
        """Перевірка додавання історії діалогу."""

        history = [
            {
                "role": "user",
                "content": "Хто ти?",
            },
            {
                "role": "assistant",
                "content": "Я мандрівний маг.",
            },
        ]

        messages = build_prompt("Профіль персонажа", history)

        self.assertEqual(len(messages), 3)
        self.assertEqual(messages[1], history[0])
        self.assertEqual(messages[2], history[1])

    def test_empty_history(self):
        """Перевірка формування запиту без історії діалогу."""

        messages = build_prompt("Профіль персонажа", [])

        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["role"], "system")


# ==========================================================
# 3. Тестування взаємодії з Ollama
# ==========================================================


class OllamaClientTests(TestCase):

    def setUp(self):
        self.client = OllamaClient()

        self.messages = [
            {
                "role": "system",
                "content": "Ти — віртуальний персонаж.",
            },
            {
                "role": "user",
                "content": "Представся.",
            },
        ]

    @patch("requests.post")
    def test_successful_response(self, mock_post):
        """Перевірка успішного отримання відповіді від Ollama."""

        mock_response = Mock()
        mock_response.json.return_value = {"message": {"content": "Я мандрівний маг."}}

        mock_post.return_value = mock_response

        result = self.client.generate_response(self.messages)

        self.assertEqual(result, "Я мандрівний маг.")

        mock_post.assert_called_once()

        self.assertEqual(
            mock_post.call_args.kwargs["json"]["model"],
            "gemma3:4b",
        )

        self.assertFalse(mock_post.call_args.kwargs["json"]["stream"])

    @patch("requests.post")
    def test_connection_error(self, mock_post):
        """Перевірка обробки помилки підключення."""

        mock_post.side_effect = requests.exceptions.ConnectionError

        with self.assertRaisesRegex(RuntimeError, "Не вдалося підключитися"):
            self.client.generate_response(self.messages)

    @patch("requests.post")
    def test_timeout_error(self, mock_post):
        """Перевірка обробки перевищення часу очікування."""

        mock_post.side_effect = requests.exceptions.Timeout

        with self.assertRaisesRegex(RuntimeError, "Час очікування"):
            self.client.generate_response(self.messages)

    @patch("requests.post")
    def test_http_error(self, mock_post):
        """Перевірка обробки HTTP-помилки."""

        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "500 Server Error"
        )

        mock_post.return_value = mock_response

        with self.assertRaisesRegex(RuntimeError, "Помилка Ollama API"):
            self.client.generate_response(self.messages)

    @patch("requests.post")
    def test_invalid_response(self, mock_post):
        """Перевірка обробки некоректної відповіді Ollama."""

        mock_response = Mock()
        mock_response.json.return_value = {}

        mock_post.return_value = mock_response

        with self.assertRaisesRegex(RuntimeError, "некоректну відповідь"):
            self.client.generate_response(self.messages)


# ==========================================================
# 4. Тестування серверних представлень
# ==========================================================


class ConversationViewsTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.user = User.objects.create_user(
            username="viewuser",
            password="testpassword",
        )

        self.character = Character.objects.create(
            user=self.user,
            name="Маркус",
        )

    def make_request(self, method, path, data=None):
        """Створення запиту з авторизованим користувачем."""

        if method == "GET":
            request = self.factory.get(path)
        else:
            request = self.factory.post(
                path,
                data=json.dumps(data),
                content_type="application/json",
            )

        request.user = self.user

        return request

    def test_get_conversation_creates_new_conversation(self):
        """Перевірка створення діалогу, якщо він ще не існує."""

        request = self.make_request(
            "GET",
            "/conversation/",
        )

        response = views.get_conversation(
            request,
            self.character.id,
        )

        result = json.loads(response.content)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Conversation.objects.count(), 1)
        self.assertEqual(result["messages"], [])

    def test_get_conversation_returns_message_history(self):
        """Перевірка отримання історії повідомлень."""

        conversation = Conversation.objects.create(
            character=self.character,
        )

        Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content="Привіт!",
        )

        Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content="Вітаю, мандрівнику!",
        )

        request = self.make_request(
            "GET",
            "/conversation/",
        )

        response = views.get_conversation(
            request,
            self.character.id,
        )

        result = json.loads(response.content)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(result["messages"]), 2)
        self.assertEqual(result["messages"][0]["content"], "Привіт!")
        self.assertEqual(
            result["messages"][1]["content"],
            "Вітаю, мандрівнику!",
        )

    def test_get_conversation_denies_another_users_character(self):
        """Перевірка заборони доступу до чужого персонажа."""

        another_user = User.objects.create_user(
            username="anotheruser",
            password="testpassword",
        )

        another_character = Character.objects.create(
            user=another_user,
            name="Чужий персонаж",
        )

        request = self.make_request(
            "GET",
            "/conversation/",
        )

        with self.assertRaises(Http404):
            views.get_conversation(
                request,
                another_character.id,
            )

    def test_clear_conversation(self):
        """Перевірка очищення історії діалогу."""

        conversation = Conversation.objects.create(
            character=self.character,
        )

        Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content="Привіт!",
        )

        request = self.make_request(
            "POST",
            "/clear-conversation/",
            {
                "character_id": self.character.id,
            },
        )

        response = views.clear_conversation(request)

        result = json.loads(response.content)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(result["success"])
        self.assertEqual(conversation.messages.count(), 0)

        # Сам діалог повинен залишитися в базі даних.
        self.assertTrue(Conversation.objects.filter(id=conversation.id).exists())

    def test_clear_conversation_invalid_json(self):
        """Перевірка обробки некоректного JSON."""

        request = self.factory.post(
            "/clear-conversation/",
            data="{invalid json}",
            content_type="application/json",
        )
        request.user = self.user

        response = views.clear_conversation(request)

        self.assertEqual(response.status_code, 400)

    def test_clear_conversation_without_character_id(self):
        """Перевірка відсутності ідентифікатора персонажа."""

        request = self.make_request(
            "POST",
            "/clear-conversation/",
            {},
        )

        response = views.clear_conversation(request)

        self.assertEqual(response.status_code, 400)

    @patch.object(views, "get_character_context")
    @patch.object(views, "build_prompt")
    @patch.object(views, "OllamaClient")
    def test_send_message_success(
        self,
        mock_client_class,
        mock_build_prompt,
        mock_get_context,
    ):
        """Перевірка успішного надсилання повідомлення та отримання відповіді."""

        mock_get_context.return_value = "Профіль персонажа"
        mock_build_prompt.return_value = [
            {"role": "system", "content": "Тестовий запит"}
        ]

        mock_client = mock_client_class.return_value
        mock_client.generate_response.return_value = "Вітаю, мандрівнику!"

        request = self.make_request(
            "POST",
            "/send-message/",
            {
                "character_id": self.character.id,
                "message": "Привіт!",
            },
        )

        response = views.send_message(request)

        result = json.loads(response.content)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            result["user_message"]["content"],
            "Привіт!",
        )

        self.assertEqual(
            result["assistant_message"]["content"],
            "Вітаю, мандрівнику!",
        )

        self.assertEqual(Message.objects.count(), 2)

        mock_get_context.assert_called_once_with(self.character)
        mock_build_prompt.assert_called_once()
        mock_client.generate_response.assert_called_once()

    @patch.object(views, "get_character_context")
    @patch.object(views, "OllamaClient")
    def test_send_message_ollama_error(
        self,
        mock_client_class,
        mock_get_context,
    ):
        """Перевірка обробки помилки під час звернення до Ollama."""

        mock_get_context.return_value = "Профіль персонажа"

        mock_client = mock_client_class.return_value
        mock_client.generate_response.side_effect = RuntimeError(
            "Не вдалося підключитися до Ollama."
        )

        request = self.make_request(
            "POST",
            "/send-message/",
            {
                "character_id": self.character.id,
                "message": "Привіт!",
            },
        )

        response = views.send_message(request)

        result = json.loads(response.content)

        self.assertEqual(response.status_code, 502)
        self.assertIn("error", result)

        # Повідомлення користувача зберігається,
        # навіть якщо мовна модель не відповіла.
        self.assertEqual(Message.objects.count(), 1)

    def test_send_message_empty_text(self):
        """Перевірка відхилення порожнього повідомлення."""

        request = self.make_request(
            "POST",
            "/send-message/",
            {
                "character_id": self.character.id,
                "message": "   ",
            },
        )

        response = views.send_message(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Message.objects.count(), 0)

    def test_send_message_invalid_message_type(self):
        """Перевірка відхилення повідомлення неправильного типу."""

        request = self.make_request(
            "POST",
            "/send-message/",
            {
                "character_id": self.character.id,
                "message": 123,
            },
        )

        response = views.send_message(request)

        self.assertEqual(response.status_code, 400)

    def test_send_message_too_long(self):
        """Перевірка обмеження довжини повідомлення."""

        request = self.make_request(
            "POST",
            "/send-message/",
            {
                "character_id": self.character.id,
                "message": "А" * 10001,
            },
        )

        response = views.send_message(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Message.objects.count(), 0)

    def test_send_message_invalid_json(self):
        """Перевірка обробки некоректного JSON."""

        request = self.factory.post(
            "/send-message/",
            data="{invalid json}",
            content_type="application/json",
        )
        request.user = self.user

        response = views.send_message(request)

        self.assertEqual(response.status_code, 400)
