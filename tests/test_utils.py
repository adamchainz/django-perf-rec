from __future__ import annotations

import inspect
from unittest import mock

import pytest
from django.test import SimpleTestCase

from django_perf_rec.utils import TestDetails, current_test, sorted_names
from tests.utils import pretend_not_under_pytest


class CurrentTestTests(SimpleTestCase):
    def test_here(self):
        details = current_test()
        assert details.file_path == __file__
        assert details.class_name == "CurrentTestTests"
        assert details.test_name == "test_here"

    def test_twice_same(self):
        assert current_test() == current_test()

    def test_no_stack_inspection_under_pytest(self):
        with mock.patch.object(
            inspect,
            "currentframe",
            side_effect=AssertionError("should not inspect stack"),
        ):
            details = current_test()
        assert details.file_path == __file__
        assert details.class_name == "CurrentTestTests"
        assert details.test_name == "test_no_stack_inspection_under_pytest"

    def test_functional(self):
        def test_thats_functional() -> TestDetails:
            return current_test()

        with pretend_not_under_pytest():
            details = test_thats_functional()
        assert details.file_path == __file__
        assert details.class_name is None
        assert details.test_name == "test_thats_functional"

    def test_request_local(self):
        def test_with_request() -> TestDetails:
            request = object()  # noqa: F841
            return current_test()

        with pretend_not_under_pytest():
            details = test_with_request()
        assert details.file_path == __file__
        assert details.class_name is None
        assert details.test_name == "test_with_request"


def test_pytest_function_no_stack_inspection(monkeypatch):
    def fail_currentframe():
        raise AssertionError("should not inspect stack")

    monkeypatch.setattr(inspect, "currentframe", fail_currentframe)
    details = current_test()
    assert details.file_path == __file__
    assert details.class_name is None
    assert details.test_name == "test_pytest_function_no_stack_inspection"


@pytest.mark.parametrize("value", [1, 2])
def test_pytest_parametrized_without_request(monkeypatch, value):
    def fail_currentframe():
        raise AssertionError("should not inspect stack")

    monkeypatch.setattr(inspect, "currentframe", fail_currentframe)
    details = current_test()
    assert details.file_path == __file__
    assert details.class_name is None
    assert details.test_name == f"test_pytest_parametrized_without_request[{value}]"


class SortedNamesTests(SimpleTestCase):
    def test_empty(self):
        assert sorted_names([]) == []

    def test_just_default(self):
        assert sorted_names(["default"]) == ["default"]

    def test_just_something(self):
        assert sorted_names(["something"]) == ["something"]

    def test_does_sort(self):
        assert sorted_names(["b", "a"]) == ["a", "b"]

    def test_sort_keeps_default_first(self):
        assert sorted_names(["a", "default"]) == ["default", "a"]
