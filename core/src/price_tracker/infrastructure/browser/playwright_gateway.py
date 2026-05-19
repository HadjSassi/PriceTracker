from __future__ import annotations

from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from price_tracker.application.dto import RecordedRecipeDraft
from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe
from price_tracker.infrastructure.browser.recorder_script import RECORDER_SCRIPT


class PlaywrightGateway:
    def __init__(
        self,
        runtime_dir: Path,
        navigation_timeout_ms: int = 120000,
        action_timeout_ms: int = 30000,
        load_state_timeout_ms: int = 15000,
    ) -> None:
        self._runtime_dir = runtime_dir
        self._runtime_dir.mkdir(parents=True, exist_ok=True)
        self._navigation_timeout_ms = navigation_timeout_ms
        self._action_timeout_ms = action_timeout_ms
        self._load_state_timeout_ms = load_state_timeout_ms

    def record_recipe(self, start_url: str) -> RecordedRecipeDraft:
        steps = [RecordedStep(position=1, action="navigate", url=start_url)]
        price_selector: str | None = None
        state = {"last_url": start_url}

        def on_record(_, payload: dict[str, str | None]) -> None:
            nonlocal price_selector
            if payload["action"] == "mark_price":
                price_selector = payload.get("selector")
                return
            step = self._to_step(len(steps) + 1, payload)
            if step and not self._is_duplicate(steps, step):
                steps.append(step)

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=False,
                args=["--disable-dev-shm-usage", "--disable-gpu", "--no-sandbox"],
            )
            context = browser.new_context()
            context.set_default_timeout(self._action_timeout_ms)
            context.set_default_navigation_timeout(self._navigation_timeout_ms)
            context.expose_binding("ptRecord", on_record)
            context.add_init_script(RECORDER_SCRIPT)
            page = context.new_page()
            page.on(
                "framenavigated",
                lambda frame: self._record_navigation(frame, page, steps, state),
            )
            try:
                page.goto(
                    start_url,
                    wait_until="domcontentloaded",
                    timeout=self._navigation_timeout_ms,
                )
            except PlaywrightTimeoutError:
                # On garde le navigateur ouvert pour laisser l'utilisateur continuer
                # manuellement meme si la page initiale est lente.
                pass
            page.wait_for_event("close", timeout=0)
            browser.close()

        if not price_selector:
            raise ValueError("Aucun sélecteur de prix n'a été capturé")
        steps = self._cleanup_recorded_steps(steps)
        return RecordedRecipeDraft(
            start_url=start_url,
            price_selector=price_selector,
            steps=steps,
        )

    def extract_price(self, recipe: TrackingRecipe) -> str:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True,
                args=["--disable-dev-shm-usage", "--disable-gpu", "--no-sandbox"],
            )
            page = browser.new_page()
            page.set_default_timeout(self._action_timeout_ms)
            page.set_default_navigation_timeout(self._navigation_timeout_ms)
            self._replay(page, recipe)
            page.wait_for_load_state(
                "domcontentloaded",
                timeout=self._load_state_timeout_ms,
            )
            locator = page.locator(recipe.price_selector).first
            try:
                content = locator.text_content(timeout=self._action_timeout_ms)
            except PlaywrightTimeoutError as exc:
                raise RuntimeError(
                    "Impossible de lire le prix: le selecteur "
                    f"{recipe.price_selector!r} n'a pas ete trouve en "
                    f"{self._action_timeout_ms}ms."
                ) from exc
            browser.close()
        return (content or "").strip()

    def _replay(self, page, recipe: TrackingRecipe) -> None:
        for step in recipe.steps:
            if step.action == "navigate" and step.url:
                try:
                    page.goto(
                        step.url,
                        wait_until="domcontentloaded",
                        timeout=self._navigation_timeout_ms,
                    )
                except PlaywrightTimeoutError as exc:
                    raise RuntimeError(
                        f"Navigation timeout ({self._navigation_timeout_ms}ms) "
                        f"sur {step.url}."
                    ) from exc
            if step.action == "click" and step.selector:
                is_optional = self._is_optional_click_step(step)
                timeout_ms = 3000 if is_optional else self._action_timeout_ms
                try:
                    self._click_with_retry(page, step.selector, timeout_ms)
                except Exception as exc:
                    if is_optional or self._is_fragile_click_step(step):
                        self._stabilize_page(page)
                        continue
                    raise RuntimeError(
                        f"Click impossible sur le selecteur {step.selector!r}. "
                        f"Timeout configure: {timeout_ms}ms."
                    ) from exc
                self._stabilize_page(page)
            if step.action == "fill" and step.selector and step.value is not None:
                try:
                    page.locator(step.selector).first.fill(
                        step.value,
                        timeout=self._action_timeout_ms,
                    )
                except PlaywrightTimeoutError as exc:
                    raise RuntimeError(
                        f"Fill timeout ({self._action_timeout_ms}ms) sur le selecteur "
                        f"{step.selector!r}."
                    ) from exc
                self._stabilize_page(page)

    def _is_optional_click_step(self, step: RecordedStep) -> bool:
        if step.action != "click" or not step.selector:
            return False
        selector = step.selector.lower()
        optional_keywords = (
            "cookie",
            "consent",
            "didomi",
            "gdpr",
            "onetrust",
            "trustarc",
            "privacy",
            "cmp",
        )
        return any(keyword in selector for keyword in optional_keywords)

    def _cleanup_recorded_steps(self, steps: list[RecordedStep]) -> list[RecordedStep]:
        cleaned: list[RecordedStep] = []
        for step in steps:
            if self._is_optional_click_step(step):
                continue
            if cleaned and self._is_duplicate(cleaned, step):
                continue
            cleaned.append(
                RecordedStep(
                    position=len(cleaned) + 1,
                    action=step.action,
                    selector=step.selector,
                    value=step.value,
                    url=step.url,
                )
            )
        return cleaned

    def _is_fragile_click_step(self, step: RecordedStep) -> bool:
        if step.action != "click" or not step.selector:
            return False
        selector = step.selector.lower()
        # Les selecteurs structurels sont instables apres refresh/re-render du DOM.
        if "nth-of-type" in selector:
            return True
        return selector.count(">") >= 5 and not any(
            token in selector for token in ("#", ".", "[", "text=")
        )

    def _click_with_retry(self, page, selector: str, timeout_ms: int) -> None:
        attempts = 2
        last_error: Exception | None = None
        for _ in range(attempts):
            try:
                page.locator(selector).first.click(timeout=timeout_ms)
                return
            except Exception as exc:
                last_error = exc
                try:
                    page.wait_for_load_state(
                        "domcontentloaded",
                        timeout=min(self._load_state_timeout_ms, 5000),
                    )
                except PlaywrightTimeoutError:
                    continue
        if last_error is not None:
            raise last_error

    def _stabilize_page(self, page) -> None:
        try:
            page.wait_for_load_state(
                "domcontentloaded",
                timeout=min(self._load_state_timeout_ms, 5000),
            )
        except PlaywrightTimeoutError:
            pass
        try:
            page.wait_for_timeout(750)
        except Exception:
            pass

    def _record_navigation(
        self,
        frame,
        page,
        steps: list[RecordedStep],
        state: dict[str, str],
    ) -> None:
        current_url = state["last_url"]
        if frame != page.main_frame or frame.url in {"about:blank", current_url}:
            return
        steps.append(
            RecordedStep(
                position=len(steps) + 1,
                action="navigate",
                url=frame.url,
            )
        )
        state["last_url"] = frame.url

    def _to_step(
        self,
        position: int,
        payload: dict[str, str | None],
    ) -> RecordedStep | None:
        action = payload.get("action")
        if action not in {"click", "fill"}:
            return None
        return RecordedStep(
            position=position,
            action=action,
            selector=payload.get("selector"),
            value=payload.get("value"),
        )

    def _is_duplicate(self, steps: list[RecordedStep], step: RecordedStep) -> bool:
        if not steps:
            return False
        previous = steps[-1]
        return (
            previous.action == step.action
            and previous.selector == step.selector
            and previous.value == step.value
            and previous.url == step.url
        )


