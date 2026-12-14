from django.urls import path
from . import views

urlpatterns = [
    path(
        "conversation/<int:character_id>/",
        views.get_conversation,
        name="get_conversation",
    ),
    path(
        "clear-conversation/",
        views.clear_conversation,
        name="clear_conversation",
    ),
    path(
        "send-message/",
        views.send_message,
        name="send_message",
    ),
]
