from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

from price_tracker.application.dto import RecordedRecipeDraft
from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe
from price_tracker.infrastructure.browser.recorder_script import RECORDER_SCRIPT


class PlaywrightGateway:
    def __init__(self, runtime_dir: Path) -> None:
        self._runtime_dir = runtime_dir
        self._runtime_dir.mkdir(parents=True, exist_ok=True)

    def record_recipe(self, start_url: str) -> RecordedRecipeDraft:
        if not os.environ.get("DISPLAY") and not os.environ.get("XVFB_RUN"):
            raise RuntimeError(
                "Enregistrement du navigateur impossible en environnement headless. "
                "Utilisez la page Record Manual pour enregistrer manuellement."
            )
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
            browser = playwright.chromium.launch(headless=False)
            context = browser.new_context()
            context.expose_binding("ptRecord", on_record)
            context.add_init_script(RECORDER_SCRIPT)
            page = context.new_page()
            page.on(
                "framenavigated",
                lambda frame: self._record_navigation(frame, page, steps, state),
            )
            page.goto(start_url)
            page.wait_for_event("close", timeout=0)
            browser.close()

        if not price_selector:
            raise ValueError("Aucun sélecteur de prix n'a été capturé")
        return RecordedRecipeDraft(
            start_url=start_url,
            price_selector=price_selector,
            steps=steps,
        )

    def extract_price(self, recipe: TrackingRecipe) -> str:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            self._replay(page, recipe)
            page.wait_for_load_state("networkidle")
            locator = page.locator(recipe.price_selector).first
            content = locator.text_content(timeout=5000)
            browser.close()
        return (content or "").strip()

    def _replay(self, page, recipe: TrackingRecipe) -> None:
        for step in recipe.steps:
            if step.action == "navigate" and step.url:
                page.goto(step.url)
            if step.action == "click" and step.selector:
                page.locator(step.selector).first.click()
            if step.action == "fill" and step.selector and step.value is not None:
                page.locator(step.selector).first.fill(step.value)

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


