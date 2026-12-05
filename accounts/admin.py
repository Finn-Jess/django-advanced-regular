from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import OperatorProfile, OperatorUser


class OperatorProfileInline(admin.StackedInline):
    model = OperatorProfile
    can_delete = False


@admin.register(OperatorUser)
class OperatorUserAdmin(UserAdmin):
    inlines = (OperatorProfileInline,)
    list_display = ('username', 'email', 'badge_number', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'groups')
    fieldsets = UserAdmin.fieldsets + (
        ('AeroGrid Credentials', {'fields': ('badge_number', 'role')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('AeroGrid Credentials', {'fields': ('email', 'badge_number', 'role')}),
    )