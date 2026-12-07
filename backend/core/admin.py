from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, BloodRequest, Pledge

@admin.register(User)
class BloodUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('BloodLink', {'fields': ('user_type', 'city', 'blood_group', 'last_donation', 'hospital_name', 'phone')}),)
    list_display = ('username', 'user_type', 'city', 'blood_group', 'last_donation')
admin.site.register(BloodRequest)
admin.site.register(Pledge)

from .models import BloodStock, BloodTransfer


class ReadOnlyInventoryAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(BloodStock)
class BloodStockAdmin(ReadOnlyInventoryAdmin):
    list_display = ('hospital', 'blood_group', 'component', 'units_on_hand', 'units_reserved', 'units_available')
    list_filter = ('blood_group', 'component')


@admin.register(BloodTransfer)
class BloodTransferAdmin(ReadOnlyInventoryAdmin):
    list_display = ('id', 'sender', 'receiver', 'blood_group', 'component', 'units', 'status')
    list_filter = ('status', 'blood_group', 'component')
