"""One way to name a thing that some component owns, whoever is asking.

    abigail:mind-3f9a21c4/memory/u-3bdbe56ed4cbe34f@2
    jethro:mind-3f9a21c4/task/task-0f31c2a97d5e
    scl:jethro/requirement/requirement-stable-task-identity
    ed/passage/John.15.4

``authority[:instance]/kind/identifier[@revision]``

- **authority**: the component or semantic domain that decides what the thing
  is and which revisions it has had. It is not an address or a product version.
- **instance**: the mind, workspace or model it belongs to, where the same
  identifier could mean different things in two of them.
- **kind** and **identifier**: the authority's own, kept exactly.
- **revision**: one immutable revision. Without it, the thing as such is meant,
  and not "the latest". Revisions are opaque: only the authority knows their order.

Where a thing can be fetched is not part of its name. A host that needs that
keeps its own map from authority and instance to a place. A reference gives no
permission, holds no copy, and does not claim that the thing exists.

``data/reference-v1.json`` holds the grammar and examples that any
implementation, in any language, must agree with.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
from importlib.resources import files
from typing import Any

REFERENCE_CONTRACT = "keturah.reference.v1"

_NAME = re.compile(r"[a-z][a-z0-9._-]{0,39}")
_INSTANCE = re.compile(r"[A-Za-z0-9._-]{1,100}")
_LIMITS = {"identifier": 500, "revision": 200}
_FORM = re.compile(r"([^:/]+)(?::([^:/]+))?/([^/]+)/([^@]+)(?:@([^@]+))?", re.DOTALL)
_COLON = re.compile(r"([^:/]+):([^:/]+):(.+)", re.DOTALL)
_SCL = re.compile(r"([a-z0-9][a-z0-9.-]*)::([a-z][a-z0-9-]*)")
_ESCAPE = re.compile(r"%([0-9A-F]{2})")
_FIELDS = ("authority", "instance", "kind", "identifier", "revision")


class InvalidReference(ValueError):
    """Not a reference, or not one that can be written in the form asked for."""


@dataclass(frozen=True)
class Reference:
    """One thing at its authority, and optionally one revision of it."""

    authority: str
    kind: str
    identifier: str
    revision: str | None = None
    instance: str | None = None

    def __post_init__(self) -> None:
        for name in ("authority", "kind"):
            if not isinstance(getattr(self, name), str) or not _NAME.fullmatch(getattr(self, name)):
                raise InvalidReference(f"a reference's {name} is a lower-case name of at most 40 characters")
        if self.instance is not None and (
            not isinstance(self.instance, str) or not _INSTANCE.fullmatch(self.instance)
        ):
            raise InvalidReference("an instance has 1-100 letters, digits, '.', '_' and '-'")
        if type(self.revision) is int:
            object.__setattr__(self, "revision", str(self.revision))
        for name, limit in _LIMITS.items():
            value = getattr(self, name)
            if value is None and name == "revision":
                continue
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise InvalidReference(f"a reference's {name} has 1-{limit} characters")
            try:
                value.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise InvalidReference(f"a reference's {name} is not valid text") from exc

    # --- reading -----------------------------------------------------------

    @classmethod
    def parse(cls, text: str) -> "Reference":
        """Read the canonical text. Each reference has exactly one, so equal things have equal text."""
        found = _FORM.fullmatch(text) if isinstance(text, str) else None
        if found is None:
            raise InvalidReference(
                f"not a reference: {str(text)[:80]!r}; write authority:instance/kind/identifier@revision"
            )
        authority, instance, kind, identifier, revision = found.groups()
        ref = cls(authority, kind, _decoded(identifier), revision and _decoded(revision), instance)
        if str(ref) != text:
            raise InvalidReference(f"not in canonical form: {text[:80]!r}; it is written {ref}")
        return ref

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Reference":
        held = dict(value)
        if held.pop("contract", REFERENCE_CONTRACT) != REFERENCE_CONTRACT:
            raise InvalidReference(f"this is not a {REFERENCE_CONTRACT} reference")
        if set(held) - set(_FIELDS) or not {"authority", "kind", "identifier"} <= set(held):
            raise InvalidReference(f"a reference has the fields {', '.join(_FIELDS)}")
        return cls(**held)

    @classmethod
    def of(cls, value: "Reference | str | dict[str, Any]") -> "Reference":
        """A reference, its canonical text or its JSON form. Earlier forms are converted by name, never guessed."""
        if isinstance(value, Reference):
            return value
        return cls.from_dict(value) if isinstance(value, dict) else cls.parse(value)

    # --- writing -----------------------------------------------------------

    def __str__(self) -> str:
        where = f"{self.authority}:{self.instance}" if self.instance is not None else self.authority
        revision = "" if self.revision is None else f"@{_encoded(self.revision)}"
        return f"{where}/{self.kind}/{_encoded(self.identifier)}{revision}"

    def to_dict(self) -> dict[str, Any]:
        return {"contract": REFERENCE_CONTRACT, **{name: getattr(self, name) for name in _FIELDS}}

    # --- identity ----------------------------------------------------------

    @property
    def entity(self) -> "Reference":
        """The thing itself, whatever its revision."""
        return replace(self, revision=None)

    def at(self, revision: str | int | None) -> "Reference":
        return replace(self, revision=None if revision is None else str(revision))

    def within(self, instance: str) -> "Reference":
        """State which instance is meant, where that was left out. It never changes a stated one."""
        if self.instance not in {None, instance}:
            raise InvalidReference(f"{self} already belongs to {self.instance}")
        return replace(self, instance=instance)

    def same_entity(self, other: "Reference") -> bool | None:
        """Whether both name one thing. ``None`` when only one says which instance it means.

        Then they may be the same or not, and only someone who knows where the
        incomplete one was written can say. Treating it as either would hide that.
        """
        if (self.authority, self.kind, self.identifier) != (other.authority, other.kind, other.identifier):
            return False
        if self.instance == other.instance:
            return True
        return None if self.instance is None or other.instance is None else False

    # --- earlier forms -----------------------------------------------------

    @classmethod
    def from_colon(cls, text: str, *, instance: str | None = None) -> "Reference":
        """Jethro 0.4's ``owner:kind:identifier@revision``. It has no instance, so the caller states one if known."""
        found = _COLON.fullmatch(text) if isinstance(text, str) else None
        if found is None:
            raise InvalidReference(f"not an owner:kind:identifier reference: {str(text)[:80]!r}")
        owner, kind, rest = found.groups()
        identifier, at, revision = rest.rpartition("@")
        if not at:
            identifier, revision = rest, None
        return cls(owner, kind, identifier.replace("%40", "@").replace("%25", "%"), revision, instance)

    def to_colon(self) -> str:
        if self.instance is not None:
            raise InvalidReference(f"{self} names an instance, which owner:kind:identifier cannot say")
        text = f"{self.authority}:{self.kind}:{self.identifier.replace('%', '%25').replace('@', '%40')}"
        if self.revision is not None:
            text += f"@{self.revision}"
        if Reference.from_colon(text) != self:
            raise InvalidReference(f"{self} cannot be written as owner:kind:identifier")
        return text

    @classmethod
    def from_scl(cls, text: str, kind: str, *, revision: str | int | None = None) -> "Reference":
        """SCL's ``model::record``. SCL holds the record's kind, so the caller gives it."""
        found = _SCL.fullmatch(text) if isinstance(text, str) else None
        if found is None:
            raise InvalidReference(f"not a model::record identifier: {str(text)[:80]!r}")
        return cls("scl", kind, found[2], None if revision is None else str(revision), found[1])

    def to_scl(self) -> str:
        text = f"{self.instance}::{self.identifier}"
        if self.authority != "scl" or not _SCL.fullmatch(text):
            raise InvalidReference(f"{self} is not a record in an SCL model")
        return text

    @classmethod
    def from_triple(cls, value: Any, *, authority: str, instance: str | None = None) -> "Reference":
        """A ``[kind, key, revision]`` from Tirzah's consumer contract, owned by whoever keeps records there."""
        if not isinstance(value, (list, tuple)) or len(value) != 3 or type(value[2]) is not int:
            raise InvalidReference("a Tirzah record reference is [kind, key, revision]")
        return cls(authority, value[0], value[1], str(value[2]), instance)

    def to_triple(self) -> list[Any]:
        if self.revision is None or str(int(self.revision) if self.revision.isdecimal() else "") != self.revision:
            raise InvalidReference(f"{self} has no counted revision")
        return [self.kind, self.identifier, int(self.revision)]


def reference_contract() -> dict[str, Any]:
    """The published grammar with examples to test an implementation against."""
    return json.loads(files("keturah").joinpath("data/reference-v1.json").read_text(encoding="utf-8"))


def _encoded(value: str) -> str:
    """Percent-encode only what would end or break the text: ``%``, ``@``, spaces and control characters."""
    return "".join(
        "".join(f"%{byte:02X}" for byte in letter.encode("utf-8"))
        if letter in "%@" or letter.isspace() or ord(letter) < 32 or 127 <= ord(letter) < 160 else letter
        for letter in value
    )


def _decoded(text: str) -> str:
    raw, at = bytearray(), 0
    for found in _ESCAPE.finditer(text):
        raw += text[at:found.start()].encode("utf-8", "surrogatepass")
        raw.append(int(found[1], 16))
        at = found.end()
    raw += text[at:].encode("utf-8", "surrogatepass")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InvalidReference(f"not valid text: {text[:80]!r}") from exc
