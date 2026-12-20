# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import Any

from dcim.models import Device
from django import forms
from netbox.forms import NetBoxModelFilterSetForm, NetBoxModelForm
from netbox_fs.models import Partition
from utilities.forms.fields import (
    DynamicModelChoiceField,
    DynamicModelMultipleChoiceField,
    TagFilterField,
)
from utilities.forms.rendering import FieldSet

from .choices import VdevClassChoices, VdevRedundancyChoices, ZFSHealthChoices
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


class ZFSPoolForm(NetBoxModelForm):
    host: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all(), required=False)

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("name", "pool_guid", "host", "comment", name="Pool"),
        FieldSet("ashift", "autotrim", "autoexpand", name="Properties"),
    )

    class Meta:
        model = ZFSPool
        fields: tuple[str, ...] = ("name", "pool_guid", "host", "ashift", "autotrim", "autoexpand", "comment", "tags")


class ZFSVdevForm(NetBoxModelForm):
    pool: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSPool.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("pool", "vdev_class", "redundancy", "index", "draid_config", name="Vdev"),
    )

    class Meta:
        model = ZFSVdev
        fields: tuple[str, ...] = ("pool", "vdev_class", "redundancy", "index", "draid_config", "tags")

    def clean_draid_config(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["draid_config"] or {}


class ZFSVdevMemberForm(NetBoxModelForm):
    vdev: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSVdev.objects.all())
    partition: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Partition.objects.all())

    fieldsets: tuple[FieldSet, ...] = (FieldSet("vdev", "partition", "device_link_type", "whole_disk", name="Member"),)

    class Meta:
        model = ZFSVdevMember
        fields: tuple[str, ...] = ("vdev", "partition", "device_link_type", "whole_disk", "tags")


class ZFSDatasetForm(NetBoxModelForm):
    pool: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSPool.objects.all())
    parent: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSDataset.objects.all(), required=False)

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("pool", "parent", "name", name="Dataset"),
        FieldSet(
            "recordsize",
            "compression",
            "checksum",
            "copies",
            "dedup",
            "sync",
            "logbias",
            "redundant_metadata",
            "dnodesize",
            "primarycache",
            "secondarycache",
            "volmode",
            name="Storage",
        ),
        FieldSet(
            "atime",
            "relatime",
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
            name="Behaviour",
        ),
        FieldSet("xattr", "acltype", "aclinherit", "aclmode", name="ACL / xattr"),
        FieldSet(
            "casesensitivity",
            "normalization",
            "utf8only",
            "version",
            name="Create-time (immutable)",
        ),
        FieldSet(
            "quota",
            "refquota",
            "reservation",
            "refreservation",
            "snapshot_limit",
            "filesystem_limit",
            "special_small_blocks",
            name="Space",
        ),
        FieldSet("sharenfs", "sharesmb", name="Sharing"),
        FieldSet(
            "encryption",
            "encryptionroot",
            "keyformat",
            "keylocation",
            "pbkdf2iters",
            name="Encryption",
        ),
        FieldSet("mlslabel", "context", "fscontext", "defcontext", "rootcontext", name="SELinux"),
        FieldSet("advanced", name="Advanced"),
    )

    class Meta:
        model = ZFSDataset
        fields: tuple[str, ...] = (
            "pool",
            "parent",
            "name",
            "recordsize",
            "compression",
            "checksum",
            "copies",
            "dedup",
            "sync",
            "logbias",
            "redundant_metadata",
            "dnodesize",
            "primarycache",
            "secondarycache",
            "volmode",
            "atime",
            "relatime",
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
            "advanced",
            "tags",
        )

    def clean_advanced(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["advanced"] or {}


class ZFSVolumeForm(NetBoxModelForm):
    pool: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSPool.objects.all())
    parent: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSDataset.objects.all(), required=False)

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("pool", "parent", "name", "volsize", "volblocksize", "volmode", "snapdev", name="Volume"),
        FieldSet(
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
            name="Storage",
        ),
        FieldSet("reservation", "refreservation", name="Space"),
        FieldSet(
            "encryption",
            "encryptionroot",
            "keyformat",
            "keylocation",
            "pbkdf2iters",
            name="Encryption",
        ),
        FieldSet("mlslabel", "context", "fscontext", "defcontext", "rootcontext", name="SELinux"),
        FieldSet("advanced", name="Advanced"),
    )

    class Meta:
        model = ZFSVolume
        fields: tuple[str, ...] = (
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
            "advanced",
            "tags",
        )

    def clean_advanced(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["advanced"] or {}


class ZFSPoolFilterForm(NetBoxModelFilterSetForm):
    model = ZFSPool
    host_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Host"
    )
    tag: TagFilterField = TagFilterField(ZFSPool)


class ZFSVdevFilterForm(NetBoxModelFilterSetForm):
    model = ZFSVdev
    pool_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSPool.objects.all(), required=False, label="Pool"
    )
    vdev_class: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=VdevClassChoices, required=False)
    redundancy: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=VdevRedundancyChoices, required=False)
    tag: TagFilterField = TagFilterField(ZFSVdev)


class ZFSVdevMemberFilterForm(NetBoxModelFilterSetForm):
    model = ZFSVdevMember
    vdev_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSVdev.objects.all(), required=False, label="Vdev"
    )
    partition_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Partition.objects.all(), required=False, label="Partition"
    )
    tag: TagFilterField = TagFilterField(ZFSVdevMember)


class ZFSDatasetFilterForm(NetBoxModelFilterSetForm):
    model = ZFSDataset
    pool_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSPool.objects.all(), required=False, label="Pool"
    )
    parent_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSDataset.objects.all(), required=False, label="Parent"
    )
    tag: TagFilterField = TagFilterField(ZFSDataset)


class ZFSVolumeFilterForm(NetBoxModelFilterSetForm):
    model = ZFSVolume
    pool_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSPool.objects.all(), required=False, label="Pool"
    )
    parent_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSDataset.objects.all(), required=False, label="Parent"
    )
    tag: TagFilterField = TagFilterField(ZFSVolume)


class ZFSPoolHealthForm(NetBoxModelForm):
    pool: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSPool.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet(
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
            name="Health",
        ),
    )

    class Meta:
        model = ZFSPoolHealth
        fields: tuple[str, ...] = (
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
        )


class ZFSPoolHealthFilterForm(NetBoxModelFilterSetForm):
    model = ZFSPoolHealth
    pool_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSPool.objects.all(), required=False, label="Pool"
    )
    health: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=ZFSHealthChoices, required=False)
    tag: TagFilterField = TagFilterField(ZFSPoolHealth)


class ZFSPoolHealthReadingForm(NetBoxModelForm):
    pool: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSPool.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet(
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
            name="Health",
        ),
    )

    class Meta:
        model = ZFSPoolHealthReading
        fields: tuple[str, ...] = (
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
        )


class ZFSPoolHealthReadingFilterForm(NetBoxModelFilterSetForm):
    model = ZFSPoolHealthReading
    pool_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSPool.objects.all(), required=False, label="Pool"
    )
    health: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=ZFSHealthChoices, required=False)
    tag: TagFilterField = TagFilterField(ZFSPoolHealthReading)


class ZFSVdevMemberHealthForm(NetBoxModelForm):
    member: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSVdevMember.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet(
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            name="Health",
        ),
    )

    class Meta:
        model = ZFSVdevMemberHealth
        fields: tuple[str, ...] = (
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            "tags",
        )


class ZFSVdevMemberHealthFilterForm(NetBoxModelFilterSetForm):
    model = ZFSVdevMemberHealth
    member_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSVdevMember.objects.all(), required=False, label="Vdev member"
    )
    state: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=ZFSHealthChoices, required=False)
    tag: TagFilterField = TagFilterField(ZFSVdevMemberHealth)


class ZFSVdevMemberHealthReadingForm(NetBoxModelForm):
    member: DynamicModelChoiceField = DynamicModelChoiceField(queryset=ZFSVdevMember.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet(
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            name="Health",
        ),
    )

    class Meta:
        model = ZFSVdevMemberHealthReading
        fields: tuple[str, ...] = (
            "member",
            "captured_at",
            "state",
            "read_errors",
            "write_errors",
            "checksum_errors",
            "slow_ios",
            "tags",
        )


class ZFSVdevMemberHealthReadingFilterForm(NetBoxModelFilterSetForm):
    model = ZFSVdevMemberHealthReading
    member_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=ZFSVdevMember.objects.all(), required=False, label="Vdev member"
    )
    state: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=ZFSHealthChoices, required=False)
    tag: TagFilterField = TagFilterField(ZFSVdevMemberHealthReading)
