from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, numberplate

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'otp')
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('otp',)}),
    )

@admin.register(numberplate)
class NumberplateAdmin(admin.ModelAdmin):
    list_display = ('id', 'plate_text', 'user', 'name', 'cropped_image', 'created_at')
    list_filter = ('created_at', 'user')
    search_fields = ('plate_text', 'name', 'userid')
    readonly_fields = ('created_at',)

