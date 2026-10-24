from __future__ import annotations

import numpy as np

from ..politics import geography

COMMUNITIES = ("savarna", "avarna", "dalit", "christian", "muslim")  # schema dim c
POLITICS_NAME = {"dalit": "bonded"}  # politics and society engines' name
ECON_COMMUNITIES = ("Hindu", "Christian", "Muslim")
N_SLOTS = 80
DIVISIONS = ("travancore", "cochin", "malabar", "canara", "islands")  # schema dim o

_REVERSE_POLITICS = {v: k for k, v in POLITICS_NAME.items()}


def to_politics(name: str) -> str:
    """'dalit' -> 'bonded'; others unchanged; ValueError if not in COMMUNITIES."""
    if name not in COMMUNITIES:
        raise ValueError(f"Unknown schema community: '{name}'")
    return POLITICS_NAME.get(name, name)


def from_politics(name: str) -> str:
    """'bonded' -> 'dalit'; others unchanged; ValueError if unknown."""
    if name in _REVERSE_POLITICS:
        return _REVERSE_POLITICS[name]
    if name in COMMUNITIES:
        return name
    raise ValueError(f"Unknown politics community: '{name}'")


def to_econ3(x: np.ndarray, axis: int) -> np.ndarray:
    """Sum the c axis (size 5) into (Hindu, Christian, Muslim): Hindu = savarna + avarna + dalit.
    ValueError if x.shape[axis] != 5.
    """
    x = np.asarray(x)
    if axis < -x.ndim or axis >= x.ndim or x.shape[axis] != 5:
        raise ValueError(f"Expected axis of size 5, got shape {x.shape} with axis {axis}")
    axis = axis % x.ndim
    hindu = np.sum(np.take(x, indices=[0, 1, 2], axis=axis), axis=axis, keepdims=True)
    christian = np.take(x, indices=[3], axis=axis)
    muslim = np.take(x, indices=[4], axis=axis)
    return np.concatenate([hindu, christian, muslim], axis=axis)


def age_groups(x: np.ndarray, axis: int) -> np.ndarray:
    """Sum single years (axis size 101) into 21 groups: 0-4, 5-9, ..., 95-99, 100+.
    ValueError if size != 101.
    """
    x = np.asarray(x)
    if axis < -x.ndim or axis >= x.ndim or x.shape[axis] != 101:
        raise ValueError(f"Expected axis of size 101, got shape {x.shape} with axis {axis}")
    axis = axis % x.ndim
    groups = [
        np.sum(np.take(x, indices=range(i * 5, (i + 1) * 5), axis=axis), axis=axis, keepdims=True)
        for i in range(20)
    ]
    last = np.take(x, indices=[100], axis=axis)
    return np.concatenate(groups + [last], axis=axis)


def taluk_slots(year: int) -> dict[int, int]:
    """taluk_id -> slot. Slots 0..75 are the rows of politics/geography.load_base() in file order
    (stable for every year). Taluk ids added by approved changes in geography.at(year)
    (taluk_new, taluk_split parts, taluk_merge, territory_add) take the next free slots 76..79 in
    change-log order. ValueError if more than N_SLOTS are needed.
    A taluk removed or merged away keeps its slot (inactive).
    """
    base = geography.load_base()
    slots: dict[object, int] = {}
    for idx, tid in enumerate(base["taluk_id"]):
        slots[tid] = idx

    next_slot = len(slots)
    changes = sorted(geography.load_changes(), key=lambda c: c.get("year", 0))
    for ch in changes:
        if ch.get("year", 0) > year or not ch.get("approved", False):
            continue
        op = ch.get("op")
        new_ids = []
        if op == "taluk_new":
            new_ids.append(ch["taluk_id"])
        elif op == "taluk_split":
            for part in ch.get("into", []):
                new_ids.append(part["taluk_id"])
        elif op == "taluk_merge":
            new_ids.append(ch["taluk_id"])
        elif op == "territory_add":
            new_ids.append(ch["taluk_id"])

        for tid in new_ids:
            if tid not in slots:
                if next_slot >= N_SLOTS:
                    raise ValueError(f"More than {N_SLOTS} taluk slots needed")
                slots[tid] = next_slot
                next_slot += 1

    return slots


def active_slots(year: int) -> np.ndarray:
    """bool array (N_SLOTS,): True where the slot's taluk_id is in geography.at(year).taluks."""
    m = geography.at(year)
    active_tids = set(m.taluks["taluk_id"])
    slots = taluk_slots(year)
    active = np.zeros(N_SLOTS, dtype=bool)
    for tid, slot in slots.items():
        if tid in active_tids:
            active[slot] = True
    return active


def slot_division(year: int) -> np.ndarray:
    """int array (N_SLOTS,): index into schema dim o's labels of each active slot's division
    (geography.at(year)), -1 for inactive slots.
    """
    m = geography.at(year)
    slots = taluk_slots(year)
    div_by_tid = dict(zip(m.taluks["taluk_id"], m.taluks["division"]))
    result = np.full(N_SLOTS, -1, dtype=int)
    for tid, slot in slots.items():
        if tid in div_by_tid:
            div = str(div_by_tid[tid]).strip().lower()
            if div in DIVISIONS:
                result[slot] = DIVISIONS.index(div)
    return result


def taluks_to_divisions(x: np.ndarray, year: int, axis: int = 0) -> np.ndarray:
    """Sum the slot axis (size N_SLOTS) into the 5 divisions of dim o using slot_division(year);
    inactive slots are ignored. Result has size 5 on that axis.
    """
    x = np.asarray(x)
    if axis < -x.ndim or axis >= x.ndim or x.shape[axis] != N_SLOTS:
        raise ValueError(f"Expected axis of size {N_SLOTS}, got shape {x.shape} with axis {axis}")
    axis = axis % x.ndim
    s_div = slot_division(year)
    parts = []
    for d in range(len(DIVISIONS)):
        slots_for_d = np.where(s_div == d)[0]
        if len(slots_for_d) > 0:
            part = np.sum(np.take(x, indices=slots_for_d, axis=axis), axis=axis, keepdims=True)
        else:
            shape = list(x.shape)
            shape[axis] = 1
            part = np.zeros(shape, dtype=x.dtype)
        parts.append(part)
    return np.concatenate(parts, axis=axis)


def spread_classes(k9: np.ndarray, axis: int = -1) -> np.ndarray:
    """Activity shares (size 9 on axis) -> the politics engine's 6 classes: the shares of unemployed,
    student and not_in_lf are spread over the first six in proportion to the first six's shares (A-SC2);
    if the first six sum to 0, spread equally. Result sums to the input's sum along the axis.
    """
    k9 = np.asarray(k9)
    if axis < -k9.ndim or axis >= k9.ndim or k9.shape[axis] != 9:
        raise ValueError(f"Expected axis of size 9, got shape {k9.shape} with axis {axis}")
    axis = axis % k9.ndim
    first6 = np.take(k9, indices=range(6), axis=axis)
    rem3 = np.take(k9, indices=range(6, 9), axis=axis)
    s_first6 = np.sum(first6, axis=axis, keepdims=True)
    s_rem = np.sum(rem3, axis=axis, keepdims=True)

    safe_denom = np.where(s_first6 > 0, s_first6, 1.0)
    proportional = first6 * (1.0 + s_rem / safe_denom)
    shape_with_6 = list(s_rem.shape)
    shape_with_6[axis] = 6
    equal = np.broadcast_to(s_rem / 6.0, shape_with_6)

    return np.where(s_first6 > 0, proportional, equal)
