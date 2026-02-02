from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    
    def get_readonly_fields(self, request, obj=None):
        """Prevent users from modifying their own role"""
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj and obj.user == request.user:
            readonly_fields.append('role')
        return readonly_fields


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)


class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'created_at', 'updated_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_readonly_fields(self, request, obj=None):
        """Prevent users from modifying their own role"""
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj and obj.user == request.user:
            readonly_fields.append('role')
        return readonly_fields
    
    def has_delete_permission(self, request, obj=None):
        """Prevent users from deleting their own profile"""
        if obj and obj.user == request.user:
            return False
        return super().has_delete_permission(request, obj)


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
