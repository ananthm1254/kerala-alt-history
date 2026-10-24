"""Errors raised by the World core."""


class WorldError(Exception):
    """Base class."""


class OwnershipError(WorldError):
    """An engine wrote a path it does not own, or two engines claim the same path."""


class ShadowLeak(WorldError):
    """A non-shadow engine read a path owned by an engine running in shadow mode."""


class OrderError(WorldError):
    """The engines' read/write graph has a cycle."""


class ModeError(WorldError):
    """Bad mode, or import mode without a canon source."""


class SchemaError(WorldError):
    """A path is not registered, or a value does not match its registered shape or unit."""


class ParamError(WorldError):
    """A param path is unknown, or a change would rewrite its history."""


class PostError(WorldError):
    """A ledger post has missing fields or an undeclared kind."""


class InvariantError(WorldError):
    """A world or ledger invariant check failed."""


class EventError(WorldError):
    """An event has an unknown kind or missing required size keys."""

