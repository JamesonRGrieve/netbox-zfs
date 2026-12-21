# SPDX-License-Identifier: AGPL-3.0-or-later
"""Global search: NetBox's search box finds these records by name first, then by their other text."""

from __future__ import annotations

from netbox.search import SearchIndex

from .models import ZFSDataset, ZFSPool, ZFSVolume


class ZFSDatasetIndex(SearchIndex):
    model = ZFSDataset
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class ZFSPoolIndex(SearchIndex):
    model = ZFSPool
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("pool_guid", 150), ("comment", 5000))
    display_attrs: tuple[str, ...] = ()


class ZFSVolumeIndex(SearchIndex):
    model = ZFSVolume
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


indexes: tuple[type[SearchIndex], ...] = (
    ZFSDatasetIndex,
    ZFSPoolIndex,
    ZFSVolumeIndex,
)
