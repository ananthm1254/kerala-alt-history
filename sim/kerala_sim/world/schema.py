from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import yaml

from .. import paths
from .errors import SchemaError
from kerala_sim import yamlcache

SCHEMA_PATH = paths.SIM / "params" / "schema.yaml"
KINDS = ("array", "blob")


@dataclass(frozen=True)
class Dim:
    name: str
    size: int
    labels: tuple | None


@dataclass(frozen=True)
class Field:
    path: str
    kind: str  # "array" | "blob"
    dims: tuple  # dim names; () for blobs
    unit: str
    owner: str
    lag: int
    canon_anchor: bool
    description: str


class Schema:
    def __init__(
        self,
        dims: dict[str, Dim],
        fields: dict[str, Field],
        conversions: dict[tuple[str, str], float],
    ):
        self.dims = dims
        self.fields = fields
        self.conversions = conversions

    @classmethod
    def load(cls, path: Path | None = None) -> Schema:
        """Read the YAML (default SCHEMA_PATH) and validate it. Raise SchemaError if:
        - a field's kind is not in KINDS;
        - an array field has an unknown dim, or a blob field has dims;
        - a field's owner is not the first part of its path;
        - a dim's labels are given and their count is not its size.
        """
        p = Path(path or SCHEMA_PATH)
        data = yamlcache.load(p) or {}

        raw_dims = data.get("dims", {})
        dims: dict[str, Dim] = {}
        for name, ddata in raw_dims.items():
            size = int(ddata["size"])
            raw_labels = ddata.get("labels")
            if raw_labels is not None:
                labels = tuple(raw_labels)
                if len(labels) != size:
                    raise SchemaError(
                        f"Dim '{name}' has size {size} but {len(labels)} labels"
                    )
            else:
                labels = None
            dims[name] = Dim(name=name, size=size, labels=labels)

        raw_fields = data.get("fields", {})
        fields: dict[str, Field] = {}
        for path_key, fdata in raw_fields.items():
            kind = fdata.get("kind")
            if kind not in KINDS:
                raise SchemaError(f"Field '{path_key}' kind '{kind}' not in {KINDS}")
            f_dims = tuple(fdata.get("dims") or ())
            if kind == "array":
                for d in f_dims:
                    if d not in dims:
                        raise SchemaError(
                            f"Array field '{path_key}' has unknown dim '{d}'"
                        )
            elif kind == "blob":
                if f_dims:
                    raise SchemaError(f"Blob field '{path_key}' has dims: {f_dims}")

            owner = fdata.get("owner", "")
            first_part = path_key.split(".")[0]
            if owner != first_part:
                raise SchemaError(
                    f"Field '{path_key}' owner '{owner}' is not first part of path '{first_part}'"
                )

            fields[path_key] = Field(
                path=path_key,
                kind=kind,
                dims=f_dims,
                unit=str(fdata.get("unit", "")),
                owner=owner,
                lag=int(fdata.get("lag", 0)),
                canon_anchor=bool(fdata.get("canon_anchor", False)),
                description=str(fdata.get("description", "")),
            )

        raw_conversions = data.get("units", {}).get("conversions", []) or []
        conversions: dict[tuple[str, str], float] = {}
        for c in raw_conversions:
            conversions[(c["from"], c["to"])] = float(c["factor"])

        return cls(dims=dims, fields=fields, conversions=conversions)

    def field(self, path: str) -> Field:
        if path not in self.fields:
            raise SchemaError(f"Path '{path}' not registered in schema")
        return self.fields[path]

    def has(self, path: str) -> bool:
        return path in self.fields

    def shape(self, path: str) -> tuple[int, ...]:
        f = self.field(path)
        if f.kind != "array":
            raise SchemaError(f"Field '{path}' is not an array (kind: {f.kind})")
        return tuple(self.dims[d].size for d in f.dims)

    def zeros(self, path: str) -> np.ndarray:
        return np.zeros(self.shape(path), dtype=np.float64)

    def labels(self, dim: str) -> tuple | None:
        if dim not in self.dims:
            raise SchemaError(f"Unknown dim '{dim}'")
        return self.dims[dim].labels

    def validate_value(self, path: str, value) -> None:
        """Array field: value must be an np.ndarray, dtype float64, shape == shape(path); else SchemaError naming the
        path, expected and actual. Blob field: no check."""
        f = self.field(path)
        if f.kind == "blob":
            return
        if not isinstance(value, np.ndarray):
            raise SchemaError(
                f"Field '{path}': expected np.ndarray, got {type(value).__name__}"
            )
        if value.dtype != np.float64:
            raise SchemaError(
                f"Field '{path}': expected dtype float64, got {value.dtype}"
            )
        exp_shape = self.shape(path)
        if value.shape != exp_shape:
            raise SchemaError(
                f"Field '{path}': expected shape {exp_shape}, got {value.shape}"
            )

    def array_paths(self) -> list[str]:
        return [p for p, f in self.fields.items() if f.kind == "array"]

    def check_engines(self, engines) -> list[str]:
        """Return a list of problem strings (empty when fine):
        - '<engine>: write path <p> not in schema' for each unregistered write path;
        - '<p>: schema owner <o> but written by <engine>' when the owners disagree.
        Fields whose owner is not among the engines (e.g. schema_demo) are not problems."""
        problems = []
        for eng in engines:
            eng_key = getattr(eng, "key", "")
            for p in getattr(eng, "writes", ()):
                if not self.has(p):
                    problems.append(f"{eng_key}: write path {p} not in schema")
                else:
                    o = self.field(p).owner
                    if o != eng_key:
                        problems.append(f"{p}: schema owner {o} but written by {eng_key}")
        return problems

    def convert(self, value, from_unit: str, to_unit: str):
        if from_unit == to_unit:
            return value
        pair = (from_unit, to_unit)
        if pair not in self.conversions:
            raise SchemaError(
                f"No conversion registered from '{from_unit}' to '{to_unit}'"
            )
        return value * self.conversions[pair]


_CACHE: dict[Path, Schema] = {}


def load(path: Path | None = None) -> Schema:
    """Module-level cache keyed by the resolved path."""
    p = Path(path or SCHEMA_PATH).resolve()
    if p not in _CACHE:
        _CACHE[p] = Schema.load(p)
    return _CACHE[p]
