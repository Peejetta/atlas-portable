"""Resolve uncertain charges using provider generation records."""

from .clock import Clock
from .limits import BudgetGuard
from .transport import ProviderError, Transport, UnknownOutcome


def reconcile_uncertain(guard: BudgetGuard, transport: Transport, clock: Clock) -> None:
    lookup = getattr(transport, "lookup_by_client_request_id", None)
    for call in guard.uncertain_calls():
        generation_id = call["provider_generation_id"]
        try:
            if generation_id:
                stats = transport.generation_stats(generation_id)
            elif callable(lookup):
                stats = lookup(call["client_request_id"])
            else:
                continue
        except (ProviderError, UnknownOutcome):
            continue
        if stats is None:
            guard.reconcile(call["id"], None, now=clock.now(), skip_settled=True)
        else:
            guard.reconcile(
                call["id"], stats.cost_micro, now=clock.now(), skip_settled=True,
                usage=(stats.prompt_tokens, stats.completion_tokens, stats.generation_id),
            )
