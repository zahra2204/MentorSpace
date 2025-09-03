from django.contrib import admin
from .models import Mentee, Mentor, Profile, Msg, Conversation, Reply, UserInfo, Meeting
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm
from .models import User


class ConversationAdmin(admin.ModelAdmin):
    search_fields = ("conversation",)

    list_display = (
        "sender", "receipient", "sent_at", "conversation", "reply", "replied_at",)

    list_display_links = ("conversation",)

    list_per_page = 10


class MsgAdmin(admin.ModelAdmin):
    search_fields = ("msg_content",)

    list_filter = ("is_approved",)

    list_display = ("sender", "receipient", "sent_at", "msg_content", "comment", "comment_at", "is_approved",
                    "date_approved")

    list_editable = ("is_approved",)

    list_display_links = ("msg_content",)

    list_per_page = 10


class MentorAdmin(admin.ModelAdmin):
    search_fields = ("interests",)


class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_mentor", "is_mentee",)

    list_display_links = ("username", "email", "is_mentor", "is_mentee",)

    list_filter = ("username", "is_mentor", "is_mentee",)

    search_fields = ("username",)

    list_per_page = 10


admin.site.register(Reply)

admin.site.register(UserInfo)

admin.site.register(Mentee)

admin.site.register(Mentor, MentorAdmin)

#admin.site.register(User, UserAdmin)

admin.site.register(Profile)

admin.site.register(Msg, MsgAdmin)

admin.site.register(Conversation)

from django.contrib import admin
from .models import Mentor, Mentee, Meeting

from django.contrib import admin
from .models import Mentor, Mentee
from .models import MentorAdmin, MenteeAdmin, Meeting


@admin.register(MentorAdmin)
class MentoAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialization', 'availability_start', 'availability_end']
    search_fields = ['user__username', 'user__first_name']
    list_filter = ['specialization']


@admin.register(MenteeAdmin)
class MenteeAdmin(admin.ModelAdmin):
    list_display = ['user']
    search_fields = ['user__username', 'user__first_name']


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ['mentor_name', 'mentee_name', 'appointment_date', 'time_slot', 'created_at']
    search_fields = [
        'mentor__user__username', 'mentee__user__username',
        'mentor__user__first_name', 'mentee__user__first_name'
    ]
    list_filter = ['appointment_date', 'mentor__user__username']
    ordering = ['-appointment_date', '-time_slot']

    def mentor_name(self, obj):
        return obj.mentor.user.get_full_name() or obj.mentor.user.username

    mentor_name.short_description = 'Mentor'

    def mentee_name(self, obj):
        return obj.mentee.user.get_full_name() or obj.mentee.user.username

    mentee_name.short_description = 'Mentee'


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = '__all__'
        exclude = ('password',)


class CustomUserAdmin(UserAdmin):
    form = CustomUserCreationForm


admin.site.register(User, CustomUserAdmin)

admin.site.unregister(Group)
