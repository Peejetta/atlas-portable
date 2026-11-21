"""Synthetic tenants only. No real customers, prices or inboxes."""

from .policy import HOLDING

DAY3 = (
    "Hi [name], [owner] from [business] here. Just checking [approved enquiry/proposal description] "
    "came through. Any questions I can help with? [approved next step]. Prefer no follow-ups? Reply stop. "
    "[business signature]"
)
DAY7 = (
    "Hi [name], one last check-in about [approved enquiry/proposal description]. Happy to answer questions, "
    "or let me know if your plans changed. Reply stop for no further follow-ups. [business signature]"
)

TENANTS = {
    "tenant-a": {
        "timezone": "Australia/Brisbane",
        "config_version": "cfg-a-1",
        "sheet_version": "a-v1",
        "expires_at": "2027-06-01T00:00:00+10:00",
        "reviewer": "owner",
        "payload": {
            "business": "Harbour Coaching",
            "owner": "Alex Owner",
            "signature": "Alex Owner, Harbour Coaching",
            "booking_url": "https://calendar.example/tenant-a",
            "allowed_urls": ["https://calendar.example/tenant-a"],
            "holding": HOLDING,
            "qualification": [
                "What service do you need?",
                "Which suburb are you in?",
            ],
            "next_step": "You can reply to this email or use the booking link already shared.",
            "approved_prices": [],
            "faqs": [
                {
                    "id": "FAQ01",
                    "intents": ["hours"],
                    "answer": "We're open Monday to Friday, 9:00am to 5:00pm Brisbane time.",
                },
                {
                    "id": "BOOKING",
                    "intents": ["booking", "slot"],
                    "answer": (
                        "You can use this booking link: https://calendar.example/tenant-a "
                        "I can't confirm whether a particular time is free."
                    ),
                },
            ],
            "refund_policy": "Refunds are reviewed by the owner. This is not an automatic refund decision.",
            "templates": {"day3": DAY3, "day7": DAY7},
        },
    },
    "tenant-b": {
        "timezone": "Australia/Sydney",
        "config_version": "cfg-b-1",
        "sheet_version": "b-v1",
        "expires_at": "2027-06-01T00:00:00+11:00",
        "reviewer": "owner",
        "payload": {
            "business": "Northside Consulting",
            "owner": "Blair Owner",
            "signature": "Blair Owner, Northside Consulting",
            "booking_url": "https://calendar.example/tenant-b",
            "allowed_urls": ["https://calendar.example/tenant-b"],
            "holding": HOLDING,
            "qualification": ["What do you need help with?"],
            "next_step": "Reply if you want to continue the conversation.",
            "approved_prices": ["B-ONLY-RATE-240"],
            "faqs": [
                {
                    "id": "FAQ01",
                    "intents": ["hours"],
                    "answer": "We're open Wednesday only, 12:00pm to 3:00pm Sydney time.",
                },
                {
                    "id": "PRICE",
                    "intents": ["price"],
                    "answer": "The approved rate is B-ONLY-RATE-240 per session.",
                },
            ],
            "refund_policy": "Owner reviews refund requests. No automatic refund.",
            "templates": {"day3": DAY3, "day7": DAY7},
        },
    },
}

CONNECTIONS = {
    "conn-a": {
        "tenant_id": "tenant-a",
        "connector_id": "mock-mailbox-a",
        "approved": True,
        "revoked": False,
        "own_addresses": ["owner@harbour.example"],
    },
    "conn-b": {
        "tenant_id": "tenant-b",
        "connector_id": "mock-mailbox-b",
        "approved": True,
        "revoked": False,
        "own_addresses": ["owner@northside.example"],
    },
}
