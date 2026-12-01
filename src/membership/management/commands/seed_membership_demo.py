"""
Synthetic demo data for the membership module.

Runs on every `docker compose up` when SEED_DEMO_DATA=True (see docker/entrypoint.sh),
so everything here is idempotent: existing rows are left exactly as they are.

1. The sample fee rule `2026-v1-sample` is created only if it is missing. Edits made
   later in the Django admin are therefore kept across container restarts.
2. Demo accounts (one secretariat user and four members in different lifecycle
   states) are created only when a demo password is supplied with --demo-password
   or the DEMO_ACCOUNT_PASSWORD environment variable. No password lives in the code.
"""

import os
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from membership.models import (
    ConsentRecord,
    FeeRule,
    MemberProfile,
    MembershipStatusHistory,
    PaymentRecord,
)
from membership.services import (
    DEFAULT_CONSENT_TEXT,
    DEFAULT_CONSENT_VERSION,
    change_payment_status,
    create_frozen_fee_quote,
    record_manual_payment,
    transition_member_status,
)

User = get_user_model()

SECRETARIAT_USERNAME = "secretariat.demo"

# username, first name, last name, member type, final status, days until membership ends
# (negative = already ended), final payment status. All people and addresses are invented.
DEMO_MEMBERS = [
    ("member.active", "Adam", "Aktivny", MemberProfile.MemberType.HUNTER,
     MemberProfile.Status.ACTIVE, 300, PaymentRecord.Status.PAID),
    ("member.expiring", "Eva", "Koncova", MemberProfile.MemberType.HUNTER,
     MemberProfile.Status.ACTIVE, 20, PaymentRecord.Status.PAID),
    ("member.applicant", "Igor", "Novy", MemberProfile.MemberType.NON_HUNTER,
     MemberProfile.Status.APPLICANT, None, PaymentRecord.Status.PENDING),
    ("member.expired", "Oto", "Stary", MemberProfile.MemberType.HUNTER,
     MemberProfile.Status.EXPIRED, -30, PaymentRecord.Status.OVERDUE),
]


class Command(BaseCommand):
    help = (
        "Seed the synthetic sample/placeholder fee rule and, when a demo password is "
        "given, synthetic demo accounts for the MVP demo. Safe to run repeatedly."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo-password",
            default=None,
            help=(
                "Password for the demo accounts. Defaults to the DEMO_ACCOUNT_PASSWORD "
                "environment variable; without it no accounts are created."
            ),
        )

    def handle(self, *args, **options):
        rule = self._seed_fee_rule()

        password = options["demo_password"] or os.environ.get("DEMO_ACCOUNT_PASSWORD", "")
        if not password:
            self.stdout.write("DEMO_ACCOUNT_PASSWORD is not set - skipping demo accounts.")
            return
        self._seed_demo_accounts(rule, password)

    def _seed_fee_rule(self) -> FeeRule:
        # get_or_create (not update_or_create): an existing rule is never overwritten,
        # so fee changes made in the admin survive a container restart.
        rule, created = FeeRule.objects.get_or_create(
            version="2026-v1-sample",
            defaults={
                "name": "2026 Standard Membership Fee Schedule (Sample)",
                "base_fee_hunter": Decimal("60.00"),
                "base_fee_non_hunter": Decimal("35.00"),
                "insurance_addon_fee": Decimal("25.00"),
                "reduced_discount_amount": Decimal("15.00"),
                "currency": "EUR",
                "is_active": True,
                "is_placeholder": True,
            },
        )
        if created:
            self.stdout.write(
                self.style.SUCCESS(f"Created sample fee rule: {rule.version} ({rule.currency})")
            )
        else:
            self.stdout.write(f"Sample fee rule {rule.version} already exists - left unchanged.")
        return rule

    def _seed_demo_accounts(self, rule: FeeRule, password: str) -> None:
        secretariat, created = User.objects.get_or_create(
            username=SECRETARIAT_USERNAME,
            defaults={
                "email": "secretariat.demo@example.test",
                "first_name": "Sona",
                "last_name": "Sekretarka",
                "role": User.Role.SECRETARIAT,
            },
        )
        if created:
            secretariat.set_password(password)
            secretariat.save(update_fields=["password"])
            self.stdout.write(self.style.SUCCESS(f"Created demo account: {SECRETARIAT_USERNAME}"))
        else:
            self.stdout.write(f"Demo account {SECRETARIAT_USERNAME} already exists - left unchanged.")

        today = timezone.localdate()
        for index, (username, first, last, member_type, status, days_left, payment_status) in enumerate(
            DEMO_MEMBERS, start=1
        ):
            if User.objects.filter(username=username).exists():
                self.stdout.write(f"Demo account {username} already exists - left unchanged.")
                continue

            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@example.test",
                    password=password,
                    first_name=first,
                    last_name=last,
                    role=User.Role.MEMBER,
                )
                profile = MemberProfile.objects.create(
                    user=user,
                    member_type=member_type,
                    phone=f"+42190000000{index}",
                    street_address=f"Demo street {index}",
                    city="Nitra",
                    postal_code="94901",
                    hunting_licence_number=(
                        f"SK-DEMO-{index:03d}" if member_type == MemberProfile.MemberType.HUNTER else ""
                    ),
                    licence_valid_until=(
                        today + timedelta(days=400) if member_type == MemberProfile.MemberType.HUNTER else None
                    ),
                    insurance_valid_until=today + timedelta(days=200),
                )
                # The same records a real application creates (see views.apply_membership).
                MembershipStatusHistory.objects.create(
                    member=profile,
                    previous_status="",
                    new_status=MemberProfile.Status.APPLICANT,
                    changed_by=user,
                    note="Demo application (seed_membership_demo).",
                )
                ConsentRecord.objects.create(
                    user=user,
                    consent_version=DEFAULT_CONSENT_VERSION,
                    consent_text_snapshot=DEFAULT_CONSENT_TEXT,
                )
                quote = create_frozen_fee_quote(
                    member=profile,
                    include_insurance=member_type == MemberProfile.MemberType.HUNTER,
                    fee_rule=rule,
                )

                if status != MemberProfile.Status.APPLICANT:
                    # Expired members were active first, so their history reads
                    # applicant -> active -> expired, like a real member's.
                    valid_until = today + timedelta(days=days_left)
                    transition_member_status(
                        member=profile,
                        new_status=MemberProfile.Status.ACTIVE,
                        changed_by=secretariat,
                        valid_from=valid_until - timedelta(days=365),
                        valid_until=valid_until,
                        note="Approved (demo data).",
                    )
                    if status != MemberProfile.Status.ACTIVE:
                        transition_member_status(
                            member=profile,
                            new_status=status,
                            changed_by=secretariat,
                            note="Membership period ended (demo data).",
                        )

                payment = record_manual_payment(
                    PaymentRecord(
                        member=profile,
                        quote=quote,
                        status=PaymentRecord.Status.PENDING,
                        amount=quote.total_amount,
                        currency=quote.currency,
                        reference=f"DEMO-{index:04d}",
                    ),
                    recorded_by=secretariat,
                )
                if payment_status != PaymentRecord.Status.PENDING:
                    change_payment_status(payment, payment_status, changed_by=secretariat)

            self.stdout.write(
                self.style.SUCCESS(f"Created demo account: {username} ({profile.get_status_display()})")
            )
