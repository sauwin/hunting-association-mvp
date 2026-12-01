from django.contrib import admin

from .models import (
    ConsentRecord,
    FeeQuote,
    FeeRule,
    MemberProfile,
    MembershipStatusHistory,
    PaymentRecord,
    PaymentStatusHistory,
)
from .services import record_manual_payment


class ReadOnlyAuditAdmin(admin.ModelAdmin):
    """
    Audit rows are written by the application, never typed in by hand. Staff can read
    them; nobody can add or edit them here, and only a superuser may delete one
    (needed when an erasure request really requires deleting a whole member).
    """

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "member_number",
        "member_type",
        "status",
        "valid_until",
        "licence_valid_until",
        "insurance_valid_until",
    )
    list_filter = ("status", "member_type")
    search_fields = ("user__username", "user__email", "member_number", "phone")


@admin.register(FeeRule)
class FeeRuleAdmin(admin.ModelAdmin):
    list_display = (
        "version",
        "name",
        "base_fee_hunter",
        "base_fee_non_hunter",
        "insurance_addon_fee",
        "is_active",
        "is_placeholder",
    )
    list_filter = ("is_active", "is_placeholder")


@admin.register(FeeQuote)
class FeeQuoteAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "member",
        "rule_version_snapshot",
        "total_amount",
        "currency",
        "created_at",
    )
    readonly_fields = ("created_at",)


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "purpose", "consent_version", "accepted", "accepted_at")


@admin.register(MembershipStatusHistory)
class MembershipStatusHistoryAdmin(ReadOnlyAuditAdmin):
    list_display = ("member", "previous_status", "new_status", "changed_by", "changed_at")


@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = ("member", "amount", "currency", "status", "reference", "payment_date")
    list_filter = ("status",)

    def save_model(self, request, obj, form, change):
        # Keep the payment audit trail complete when staff use the Django admin
        # instead of the back office.
        if not change:
            record_manual_payment(obj, recorded_by=request.user)
            return
        previous_status = form.initial.get("status", "")
        super().save_model(request, obj, form, change)
        if "status" in form.changed_data:
            PaymentStatusHistory.objects.create(
                payment=obj,
                previous_status=previous_status,
                new_status=obj.status,
                changed_by=request.user,
                note="Changed in the Django admin.",
            )


@admin.register(PaymentStatusHistory)
class PaymentStatusHistoryAdmin(ReadOnlyAuditAdmin):
    list_display = ("payment", "previous_status", "new_status", "changed_by", "changed_at")
    list_filter = ("new_status",)