"""Thresholds from the shared safety policy. Not a live client config."""

MAX_ATTEMPTS = 2
MAILBOX_FRESHNESS_SECONDS = 5 * 60
WINDOW_OPEN = (9, 0)
WINDOW_CLOSE = (17, 0)
FOLLOWUP_STEPS = ("day3", "day7")
CONSENT_OK = frozenset({"existing_enquiry", "existing_proposal"})
STOP_STATES = frozenset({
    "replied",
    "booked",
    "paid",
    "optout",
    "won",
    "lost",
    "closed",
    "dispute",
    "complaint",
    "paused",
    "booking_cancelled",
})

HOLDING = "Thanks for your message. This needs a person to review."
MODEL_LABEL = "MOCKED RESPONSE — not a live model."
LIVE_LABEL = "LIVE PROTOTYPE DRAFT — not sent. OpenAI text was checked against the approved sheet."
TEMPLATE_LABEL = (
    "TEMPLATE DRAFT — not sent. Filled from the approved template by the offline prototype. No model call."
)

# Customer-facing drafts must not claim a handoff that did not succeed.
FALSE_HANDOFF_PHRASES = (
    "passed to the team",
    "passed this to",
    "handed to the team",
    "handed this to",
    "already with the team",
    "our team will",
)
