import json

from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

from apps.character.models import Character
from .models import Conversation, Message
from .services.character_context import get_character_context
from .services.prompt_builder import build_prompt
from .services.ollama_client import OllamaClient


def get_request_data(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None

    if not isinstance(data, dict):
        return None

    return data


def get_character_conversation(character):
    """
    Повертає єдиний діалог персонажа.
    Якщо діалогу ще немає, створює його.
    """
    conversation = (
        Conversation.objects.filter(character=character).order_by("created_at").first()
    )

    if conversation is None:
        conversation = Conversation.objects.create(character=character)

    return conversation


@login_required
@require_GET
def get_conversation(request, character_id):
    character = get_object_or_404(
        Character,
        id=character_id,
        user=request.user,
    )

    conversation = get_character_conversation(character)

    messages = [
        {
            "id": message.id,
            "role": message.role,
            "content": message.content,
        }
        for message in conversation.messages.order_by("created_at")
    ]

    return JsonResponse(
        {
            "conversation_id": conversation.id,
            "messages": messages,
        }
    )


@login_required
@require_POST
def clear_conversation(request):
    data = get_request_data(request)

    if data is None:
        return JsonResponse(
            {"error": "Некоректний JSON."},
            status=400,
        )

    character_id = data.get("character_id")

    if not character_id:
        return JsonResponse(
            {"error": "Необхідно вказати персонажа."},
            status=400,
        )

    character = get_object_or_404(
        Character,
        id=character_id,
        user=request.user,
    )

    conversation = get_character_conversation(character)
    conversation.messages.all().delete()

    return JsonResponse({"success": True})


@login_required
@require_POST
def send_message(request):
    data = get_request_data(request)

    if data is None:
        return JsonResponse(
            {"error": "Некоректний JSON."},
            status=400,
        )

    character_id = data.get("character_id")
    user_text = data.get("message", "")

    if not isinstance(user_text, str):
        return JsonResponse(
            {"error": "Повідомлення повинно бути текстом."},
            status=400,
        )

    user_text = user_text.strip()

    if not character_id or not user_text:
        return JsonResponse(
            {"error": "Необхідно вказати персонажа та повідомлення."},
            status=400,
        )

    if len(user_text) > 10000:
        return JsonResponse(
            {"error": "Повідомлення занадто довге."},
            status=400,
        )

    character = get_object_or_404(
        Character,
        id=character_id,
        user=request.user,
    )

    conversation = get_character_conversation(character)

    user_message = Message.objects.create(
        conversation=conversation,
        role=Message.Role.USER,
        content=user_text,
    )

    conversation.save(update_fields=["updated_at"])

    try:
        character_context = get_character_context(character)

        history_records = list(
            conversation.messages.order_by("-created_at", "-id")[:20]
        )
        history_records.reverse()

        history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in history_records
        ]

        messages = build_prompt(character_context, history)

        client = OllamaClient()
        ai_response = client.generate_response(messages)

        assistant_message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content=ai_response,
        )

        conversation.save(update_fields=["updated_at"])

        return JsonResponse(
            {
                "conversation_id": conversation.id,
                "user_message": {
                    "id": user_message.id,
                    "content": user_message.content,
                },
                "assistant_message": {
                    "id": assistant_message.id,
                    "content": assistant_message.content,
                },
            }
        )

    except RuntimeError as error:
        return JsonResponse(
            {
                "error": str(error),
                "conversation_id": conversation.id,
                "user_message_id": user_message.id,
            },
            status=502,
        )
