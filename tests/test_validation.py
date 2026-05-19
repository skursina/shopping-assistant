import pytest

from llm import validate_input, ValidationError


def test_empty_input():
    with pytest.raises(ValidationError):
        validate_input("")


def test_long_input():
    with pytest.raises(ValidationError):
        validate_input("a" * 301)


def test_valid_input():
    validate_input("Паста")