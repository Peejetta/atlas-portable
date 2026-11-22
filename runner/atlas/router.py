"""Reserve spend before sending, then settle each provider attempt."""

from collections.abc import Mapping, Sequence
from uuid import uuid4

from .clock import Clock
from .config import Models
from .limits import BudgetGuard, worst_case_micro
from .money import MICRO_PER_USD
from .transport import ChatRequest, ChatResponse, EmptyModelAnswer, PreSendError, ProviderError, Transport, UnknownOutcome, safe_generation_id


class Router:
    def __init__(
        self, config: Models, guard: BudgetGuard, transport: Transport, clock: Clock,
        *, timeout_s: float = 30,
    ):
        self.config = config
        self.guard = guard
        self.transport = transport
        self.clock = clock
        self.timeout_s = timeout_s

    def call(
        self, run_id: str, step_id: str, tier: str,
        messages: Sequence[Mapping[str, str]], max_out: int,
    ) -> ChatResponse:
        try:
            return self._call_tier(run_id, step_id, tier, messages, max_out, retry=True)
        except (PreSendError, ProviderError, EmptyModelAnswer) as exc:
            if isinstance(exc, EmptyModelAnswer):
                definite = True
            elif isinstance(exc, ProviderError):
                definite = exc.definite
            else:
                definite = not exc.generation_id
            fallback = self.config.fallbacks.get(tier)
            tiers = list(self.config.tiers)
            next_index = tiers.index(tier) + 1
            higher = tiers[next_index:next_index + 1]
            if not (
                definite and fallback is not None and higher == [fallback]
                and self.guard.can_fallback(run_id)
                and self.guard.tier_allowed(run_id, fallback)
                and not self.config.tiers[fallback].manual_only
                and max_out <= self.config.tiers[fallback].max_out
            ):
                raise
        return self._call_tier(run_id, step_id, fallback, messages, max_out, retry=False)

    def _call_tier(
        self, run_id: str, step_id: str, tier: str,
        messages: Sequence[Mapping[str, str]], max_out: int, *, retry: bool,
    ) -> ChatResponse:
        entry = self.config.tiers.get(tier)
        request_id = uuid4().hex
        if type(max_out) is not int or max_out < 1:
            raise ValueError("max_out must be a positive integer")
        if entry is not None and max_out > entry.max_out:
            raise ValueError("max_out exceeds tier cap")
        model = entry.model if entry is not None and not entry.manual_only else ""
        valid_price = entry is not None and all(
            type(price) is int and price >= 0
            for price in (entry.price_in_micro, entry.price_out_micro)
        )
        if not valid_price:
            model = ""
        estimate = 0
        if model and entry is not None:
            chars = sum(len(message["content"]) for message in messages)
            estimate = worst_case_micro(chars, entry.price_in_micro, entry.price_out_micro, max_out)
        reasoning = entry.reasoning.as_payload() if entry is not None else None
        request = ChatRequest(model, messages, max_out, request_id, self.timeout_s, reasoning)
        for attempt in range(2 if retry else 1):
            # Preserve the M1 unique ledger constraint while recording the reused wire ID.
            call_id = self.guard.reserve(
                run_id, step_id, tier, model, estimate,
                uuid4().hex if attempt else request_id,
                retry_request_id=request_id if attempt else None, clock=self.clock,
            )
            try:
                response = self.transport.chat(request)
                self._settle(call_id, entry, response)
            except EmptyModelAnswer as exc:
                self._settle(call_id, entry, exc.as_response())
                raise
            except PreSendError as exc:
                if exc.generation_id:
                    self.guard.mark_uncertain(call_id, exc.generation_id, clock=self.clock)
                    raise
                self.guard.release(call_id)
                if not retry or attempt:
                    raise
            except ProviderError as exc:
                if exc.definite:
                    self.guard.release(call_id)
                else:
                    self.guard.mark_uncertain(call_id, exc.generation_id, clock=self.clock)
                raise
            except UnknownOutcome as exc:
                self.guard.mark_uncertain(call_id, safe_generation_id(exc.generation_id), clock=self.clock)
                raise
            except BaseException:
                self.guard.mark_uncertain(call_id, clock=self.clock)
                raise
            else:
                return response
        raise AssertionError("provider attempt did not settle")

    def _settle(self, call_id: int, entry, response: ChatResponse) -> None:
        actual = response.cost_micro
        if actual is None:
            assert entry is not None
            numerator = (
                response.prompt_tokens * entry.price_in_micro
                + response.completion_tokens * entry.price_out_micro
            )
            actual = (numerator + MICRO_PER_USD - 1) // MICRO_PER_USD
        self.guard.consume(
            call_id, actual, usage=(
                response.prompt_tokens, response.completion_tokens,
                safe_generation_id(response.generation_id),
            ),
        )
