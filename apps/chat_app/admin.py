from django.contrib import admin

from .models import Message, ConversationParticipant, Conversation


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    pass


@admin.register(ConversationParticipant)
class ConversationParticipantAdmin(admin.ModelAdmin):
    pass


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    pass
