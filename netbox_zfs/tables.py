# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import django_tables2 as tables
from netbox.tables import NetBoxTable, columns

from .models import (
    ZFSDataset,
    ZFSPool,
    ZFSPoolHealth,
    ZFSPoolHealthReading,
    ZFSVdev,
    ZFSVdevMember,
    ZFSVdevMemberHealth,
    ZFSVdevMemberHealthReading,
    ZFSVolume,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from django.db.models import Model


class ZFSPoolTable(NetBoxTable):
    name: Any = tables.Column(linkify=True)
    host: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfspool_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSPool
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "pool_guid",
            "host",
            "ashift",
            "autotrim",
            "autoexpand",
            "comment",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "host", "pool_guid", "ashift")


class ZFSVdevTable(NetBoxTable):
    pool: tables.Column = tables.Column(linkify=True)
    vdev_class: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsvdev_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSVdev
        fields: Sequence[str] = (
            "pk",
            "id",
            "pool",
            "vdev_class",
            "redundancy",
            "index",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "pool", "vdev_class", "redundancy", "index")


class ZFSVdevMemberTable(NetBoxTable):
    vdev: tables.Column = tables.Column(linkify=True)
    partition: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsvdevmember_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSVdevMember
        fields: Sequence[str] = (
            "pk",
            "id",
            "vdev",
            "partition",
            "device_link_type",
            "whole_disk",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "vdev", "partition", "device_link_type", "whole_disk")


class ZFSDatasetTable(NetBoxTable):
    name: Any = tables.Column(linkify=True)
    pool: tables.Column = tables.Column(linkify=True)
    parent: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsdataset_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSDataset
        fields: Sequence[str] = (
            "pk",
            "id",
            "pool",
            "parent",
            "name",
            "recordsize",
            "compression",
            "checksum",
            "copies",
            "atime",
            "relatime",
            "dedup",
            "sync",
            "logbias",
            "redundant_metadata",
            "dnodesize",
            "primarycache",
            "secondarycache",
            "volmode",
            "exec",
            "setuid",
            "devices",
            "readonly",
            "canmount",
            "mountpoint",
            "snapdir",
            "overlay",
            "nbmand",
            "vscan",
            "zoned",
            "xattr",
            "acltype",
            "aclinherit",
            "aclmode",
            "casesensitivity",
            "normalization",
            "utf8only",
            "version",
            "quota",
            "refquota",
            "reservation",
            "refreservation",
            "snapshot_limit",
            "filesystem_limit",
            "special_small_blocks",
            "sharenfs",
            "sharesmb",
            "encryption",
            "encryptionroot",
            "keyformat",
            "keylocation",
            "pbkdf2iters",
            "mlslabel",
            "context",
            "fscontext",
            "defcontext",
            "rootcontext",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "pool", "compression", "mountpoint", "quota", "sharenfs")


class ZFSVolumeTable(NetBoxTable):
    name: Any = tables.Column(linkify=True)
    pool: tables.Column = tables.Column(linkify=True)
    parent: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsvolume_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSVolume
        fields: Sequence[str] = (
            "pk",
            "id",
            "pool",
            "parent",
            "name",
            "volsize",
            "volblocksize",
            "volmode",
            "snapdev",
            "compression",
            "checksum",
            "copies",
            "dedup",
            "sync",
            "logbias",
            "redundant_metadata",
            "primarycache",
            "secondarycache",
            "readonly",
            "reservation",
            "refreservation",
            "encryption",
            "encryptionroot",
            "keyformat",
            "keylocation",
            "pbkdf2iters",
            "mlslabel",
            "context",
            "fscontext",
            "defcontext",
            "rootcontext",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "pool", "volsize", "volblocksize", "compression")


class ZFSPoolHealthTable(NetBoxTable):
    pool: tables.Column = tables.Column(linkify=True)
    captured_at: tables.DateTimeColumn = tables.DateTimeColumn(linkify=True)
    health: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    scrub_state: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfspoolhealth_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSPoolHealth
        fields: Sequence[str] = (
            "pk",
            "id",
            "pool",
            "captured_at",
            "health",
            "size_bytes",
            "allocated_bytes",
            "free_bytes",
            "fragmentation_percent",
            "capacity_percent",
            "data_errors",
            "scrub_state",
            "scrub_end",
            "scrub_errors",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "pool",
            "captured_at",
            "health",
            "capacity_percent",
            "fragmentation_percent",
            "data_errors",
            "scrub_state",
            "scrub_end",
            "scrub_errors",
        )


class ZFSPoolHealthReadingTable(NetBoxTable):
    pool: tables.Column = tables.Column(linkify=True)
    captured_at: tables.DateTimeColumn = tables.DateTimeColumn(linkify=True)
    health: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    scrub_state: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfspoolhealthreading_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSPoolHealthReading
        fields: Sequence[str] = (
            "pk",
            "id",
            "pool",
            "captured_at",
            "health",
            "size_bytes",
            "allocated_bytes",
            "free_bytes",
            "fragmentation_percent",
            "capacity_percent",
            "data_errors",
            "scrub_state",
            "scrub_end",
            "scrub_errors",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "pool",
            "captured_at",
            "health",
            "capacity_percent",
            "fragmentation_percent",
            "data_errors",
            "scrub_state",
            "scrub_end",
            "scrub_errors",
        )


class ZFSVdevMemberHealthTable(NetBoxTable):
    member: tables.Column = tables.Column(linkify=True)
    captured_at: tables.DateTimeColumn = tables.DateTimeColumn(linkify=True)
    state: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsvdevmemberhealth_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSVdevMemberHealth
        fields: Sequence[str] = (
            "pk",
            "id",
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
        )


class ZFSVdevMemberHealthReadingTable(NetBoxTable):
    member: tables.Column = tables.Column(linkify=True)
    captured_at: tables.DateTimeColumn = tables.DateTimeColumn(linkify=True)
    state: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_zfs:zfsvdevmemberhealthreading_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ZFSVdevMemberHealthReading
        fields: Sequence[str] = (
            "pk",
            "id",
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
        )
