from __future__ import annotations

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe
from price_tracker.infrastructure.browser.playwright_gateway import PlaywrightGateway


class _FakeNode:
    def __init__(self, click_errors: list[Exception] | None = None) -> None:
        self._click_errors = click_errors or []

    def click(self, timeout: int | None = None) -> None:
        if self._click_errors:
            raise self._click_errors.pop(0)

    def fill(self, value: str, timeout: int | None = None) -> None:
        return None


class _FakeLocator:
    def __init__(self, node: _FakeNode) -> None:
        self.first = node


class _FakePage:
    def __init__(self, click_errors: list[Exception] | None = None) -> None:
        self._node = _FakeNode(click_errors=click_errors)

    def goto(self, url: str, wait_until: str, timeout: int) -> None:
        return None

    def locator(self, selector: str) -> _FakeLocator:
        return _FakeLocator(self._node)

    def wait_for_load_state(self, state: str, timeout: int) -> None:
        return None

    def wait_for_timeout(self, timeout: int) -> None:
        return None


def test_replay_skips_optional_cookie_click_timeout(tmp_path) -> None:
    gateway = PlaywrightGateway(tmp_path)
    recipe = TrackingRecipe(
        product_id="p-1",
        start_url="https://example.com",
        price_selector=".price",
        steps=[
            RecordedStep(
                position=1,
                action="click",
                selector="#didomi-popup button.accept",
            )
        ],
    )
    page = _FakePage(click_errors=[PlaywrightTimeoutError("timeout")])

    gateway._replay(page, recipe)


def test_replay_raises_for_required_click_timeout(tmp_path) -> None:
    gateway = PlaywrightGateway(tmp_path)
    recipe = TrackingRecipe(
        product_id="p-1",
        start_url="https://example.com",
        price_selector=".price",
        steps=[RecordedStep(position=1, action="click", selector=".buy-now")],
    )
    page = _FakePage(
        click_errors=[
            PlaywrightTimeoutError("timeout"),
            PlaywrightTimeoutError("timeout"),
        ]
    )

    with pytest.raises(RuntimeError, match="Click impossible"):
        gateway._replay(page, recipe)


def test_replay_skips_optional_cookie_click_any_error(tmp_path) -> None:
    gateway = PlaywrightGateway(tmp_path)
    recipe = TrackingRecipe(
        product_id="p-1",
        start_url="https://example.com",
        price_selector=".price",
        steps=[
            RecordedStep(
                position=1,
                action="click",
                selector="#onetrust-accept-btn-handler",
            )
        ],
    )
    page = _FakePage(click_errors=[RuntimeError("node detached")])

    gateway._replay(page, recipe)


def test_replay_skips_fragile_nth_selector_click_timeout(tmp_path) -> None:
    gateway = PlaywrightGateway(tmp_path)
    recipe = TrackingRecipe(
        product_id="p-1",
        start_url="https://example.com",
        price_selector=".price",
        steps=[
            RecordedStep(
                position=1,
                action="click",
                selector=(
                    "div:nth-of-type(2) > div:nth-of-type(1) > "
                    "div:nth-of-type(2) > div:nth-of-type(1)"
                ),
            )
        ],
    )
    page = _FakePage(
        click_errors=[
            PlaywrightTimeoutError("timeout"),
            PlaywrightTimeoutError("timeout"),
        ]
    )

    gateway._replay(page, recipe)


def test_cleanup_recorded_steps_drops_optional_cookie_clicks(tmp_path) -> None:
    gateway = PlaywrightGateway(tmp_path)
    steps = [
        RecordedStep(position=1, action="navigate", url="https://example.com"),
        RecordedStep(
            position=2,
            action="click",
            selector="#didomi-popup button.accept",
        ),
        RecordedStep(
            position=3,
            action="click",
            selector=".buy-now",
        ),
    ]

    cleaned = gateway._cleanup_recorded_steps(steps)

    assert len(cleaned) == 2
    assert cleaned[0].position == 1
    assert cleaned[0].action == "navigate"
    assert cleaned[1].position == 2
    assert cleaned[1].selector == ".buy-now"


