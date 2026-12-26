from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmailCode


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role']
    list_filter = ['role']
    fieldsets = UserAdmin.fieldsets + (
        ('Профиль', {'fields': ('role', 'phone', 'bio', 'avatar')}),
    )


admin.site.register(User, CustomUserAdmin)


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'purpose', 'created_at']
