from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Skill

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('email', 'name', 'surname', 'is_staff')
    ordering = ('email',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('name', 'surname', 'avatar', 'phone', 'github_url', 'about', 'skills')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'surname', 'password1', 'password2'),
        }),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(Skill)