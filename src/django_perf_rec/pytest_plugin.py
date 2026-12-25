from __future__ import annotations

from collections.abc import Generator
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pytest

in_pytest = False
current_item: pytest.Item | None = None


def pytest_configure() -> None:
    global in_pytest
    in_pytest = True


try:
    import pytest as _pytest
except ImportError:
    pass
else:

    @_pytest.hookimpl(wrapper=True)
    def pytest_runtest_protocol(
        item: pytest.Item,
    ) -> Generator[None, Any, Any]:
        global current_item
        previous_item = current_item
        current_item = item
        try:
            return (yield)
        finally:
            current_item = previous_item
