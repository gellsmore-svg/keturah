"""One name for a thing, whoever owns it and whoever asks."""

from __future__ import annotations

import re
import random

import pytest

from keturah import InvalidReference, Reference, reference_contract

CONTRACT = reference_contract()
FIELDS = ("authority", "instance", "kind", "identifier", "revision")


@pytest.mark.parametrize("case", CONTRACT["valid"], ids=lambda case: case["text"])
def test_the_published_examples_are_read_and_written_back(case):
    ref = Reference.parse(case["text"])
    assert {name: getattr(ref, name) for name in FIELDS} == {name: case[name] for name in FIELDS}
    assert str(ref) == case["text"]
    assert Reference.of(ref.to_dict()) == Reference.of(case["text"]) == ref


@pytest.mark.parametrize("case", CONTRACT["invalid"], ids=lambda case: case["why"])
def test_the_published_faults_are_refused(case):
    with pytest.raises(InvalidReference):
        Reference.parse(case["text"])


@pytest.mark.parametrize("case", CONTRACT["conversions"], ids=lambda case: case["text"])
def test_an_earlier_form_converts_and_goes_back(case):
    value, instance = case["value"], case.get("instance")
    if case["from"] == "colon":
        ref = Reference.from_colon(value, instance=instance)
        if instance is None:
            assert ref.to_colon() == value
        else:
            with pytest.raises(InvalidReference):  # the colon form cannot say which mind
                ref.to_colon()
    elif case["from"] == "scl":
        ref = Reference.from_scl(value, case["kind"])
        assert ref.to_scl() == value
    else:
        ref = Reference.from_triple(value, authority=case["authority"], instance=instance)
        assert ref.to_triple() == value
    assert str(ref) == case["text"]


def test_what_abigail_already_writes_is_canonical():
    """The form Abigail M3.7 publishes, by its own pattern. Its references need no conversion."""
    form = re.compile(r"(?P<service>[a-z][a-z0-9-]*)(?::(?P<instance>[A-Za-z0-9_-]+))?/(?P<kind>[a-z][a-z-]*)/"
                      r"(?P<id>[^\s@]+)(?:@(?P<revision>[A-Za-z0-9]+))?")
    for text in ("abigail:mind-3f9a21c4/memory/u-3bdbe56ed4cbe34f@2", "jethro:mind-3f9a21c4/task/task-0f31c2a97d5e",
                 "mahalath:mind-3f9a21c4/meaning/abide@1", "ed/passage/John.15.4",
                 "abigail:mind-3f9a21c4/question/agenda:cbo:17"):
        ref, theirs = Reference.parse(text), form.fullmatch(text)
        assert (ref.authority, ref.instance, ref.kind, ref.identifier, ref.revision) == theirs.group(
            "service", "instance", "kind", "id", "revision")
        assert str(ref) == text


def test_one_identifier_in_two_minds_is_two_things():
    here = Reference.parse("abigail:mind-a/memory/u-1@2")
    assert here.same_entity(here.at(5)) is True
    assert here.same_entity(Reference.parse("abigail:mind-b/memory/u-1@2")) is False
    assert here.same_entity(Reference.parse("abigail:mind-a/question/u-1")) is False


def test_an_unstated_mind_is_not_taken_for_this_one():
    here, unstated = Reference.parse("abigail:mind-a/memory/u-1"), Reference.parse("abigail/memory/u-1")
    assert here.same_entity(unstated) is None and unstated.same_entity(here) is None
    assert unstated.same_entity(unstated.at(1)) is True
    assert unstated.within("mind-a") == here
    with pytest.raises(InvalidReference):
        here.within("mind-b")


def test_any_text_survives_a_round_trip():
    chance, letters = random.Random(7), "aZ9:/@%. \t\n\u00a0é漢🙂-_?#&=+\\\""
    for _ in range(3000):
        value = "".join(chance.choice(letters) for _ in range(chance.randint(1, 12)))
        revision = "".join(chance.choice(letters) for _ in range(chance.randint(1, 6)))
        if not value.strip() or not revision.strip():
            continue
        ref = Reference("tirzah", "source", value, revision, chance.choice([None, "m.1"]))
        assert Reference.parse(str(ref)) == ref
        assert not re.search(r"\s", str(ref))


def test_a_reference_says_neither_place_nor_permission():
    assert set(Reference.parse("ed/passage/John.15.4").to_dict()) == {"contract", *FIELDS}
    with pytest.raises(InvalidReference):
        Reference.from_dict({"authority": "ed", "kind": "passage", "identifier": "x", "url": "http://localhost"})
    with pytest.raises(InvalidReference):
        Reference.from_dict({"contract": "keturah.reference.v2", "authority": "ed", "kind": "passage", "identifier": "x"})
