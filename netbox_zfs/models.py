# SPDX-License-Identifier: AGPL-3.0-or-later
"""ZFS topology model: pools, vdevs, vdev members (which reference netbox-fs partitions), and the
dataset/zvol namespace. Designed *intent* lives here; live pool health is reconciler output."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from django.db import models
from django.db.models import QuerySet
from django.urls import reverse
from netbox.models import NetBoxModel

from .choices import (
    DeviceLinkTypeChoices,
    VdevClassChoices,
    VdevRedundancyChoices,
    ZFSAclInheritChoices,
    ZFSAclModeChoices,
    ZFSAclTypeChoices,
    ZFSCacheChoices,
    ZFSCanmountChoices,
    ZFSCasesensitivityChoices,
    ZFSChecksumChoices,
    ZFSCompressionChoices,
    ZFSDedupChoices,
    ZFSDnodeSizeChoices,
    ZFSEncryptionChoices,
    ZFSHealthChoices,
    ZFSKeyformatChoices,
    ZFSLogbiasChoices,
    ZFSNormalizationChoices,
    ZFSOnOffChoices,
    ZFSRedundantMetadataChoices,
    ZFSScanStateChoices,
    ZFSSnapdirChoices,
    ZFSSyncChoices,
    ZFSVolModeChoices,
    ZFSXattrChoices,
)

# ZFS properties that inherit down the dataset hierarchy: a child whose field is
# NULL/blank takes the nearest ancestor's locally-set value (and a wholly-unset
# chain means the ZFS built-in default applies). Non-inheritable properties
# (quota, reservation, canmount, the create-time-immutables, encryption key
# material, mountpoint — whose path is rewritten per child) resolve to the local
# value only. Used by ``ZFSDataset.effective()``.
INHERITABLE_PROPERTIES = frozenset(
    {
        "atime",
        "relatime",
        "checksum",
        "compression",
        "copies",
        "dedup",
        "devices",
        "exec",
        "logbias",
        "nbmand",
        "primarycache",
        "secondarycache",
        "readonly",
        "recordsize",
        "redundant_metadata",
        "setuid",
        "sharenfs",
        "sharesmb",
        "snapdir",
        "sync",
        "xattr",
        "acltype",
        "aclinherit",
        "aclmode",
        "dnodesize",
        "special_small_blocks",
        "vscan",
        "volmode",
        "context",
        "fscontext",
        "defcontext",
        "rootcontext",
        "mlslabel",
        "snapshot_limit",
        "filesystem_limit",
    }
)


def reading_time(captured_at: Any) -> str:
    """``captured_at`` as a title shows it: to the minute, in the server's time zone."""
    return f"{captured_at.astimezone():%Y-%m-%d %H:%M}"


if TYPE_CHECKING:
    from datetime import datetime


class ZFSPool(NetBoxModel):
    """A ZFS storage pool. ``pool_guid`` is the stable identity (it survives rename and export/
    import); ``name`` is only the current display name and can collide across hosts. ``host`` is
    nullable because an exported pool is imported on no host."""

    name: models.CharField[str] = models.CharField(max_length=255, help_text="Current pool name (zpool name).")
    pool_guid: models.CharField[str | None] = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        unique=True,
        help_text="Stable ZFS pool GUID (`zpool get guid`). Survives rename/export/import.",
    )
    host: models.ForeignKey[Any | None] = models.ForeignKey(
        "dcim.Device",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="zfs_pools",
        help_text="The device the pool is currently imported on (blank = exported / not imported).",
    )
    host_id: int | None
    ashift: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Pool sector-size exponent (e.g. 12 = 4 KiB)."
    )
    autotrim: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    autoexpand: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    comment: models.CharField[str] = models.CharField(max_length=255, blank=True)
    last_seen_state: models.JSONField[Any] = models.JSONField(
        default=dict,
        blank=True,
        help_text="Optional timestamped snapshot of reconciled health (ONLINE/DEGRADED/…). The "
        "designed topology is the source of truth; live state is reconciler output.",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "ZFS Pool"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfspool", args=[self.pk])

    def save(self, *args: Any, **kwargs: Any) -> None:
        # Empty GUID must be stored as NULL so multiple intent-first pools don't collide on "".
        if not self.pool_guid:
            self.pool_guid = None
        super().save(*args, **kwargs)


class ZFSVdev(NetBoxModel):
    """A vdev within a pool. ``vdev_class`` (its role) is independent of ``redundancy`` (its
    layout), so e.g. a mirrored SLOG is ``class=log, redundancy=mirror``."""

    pool: models.ForeignKey[ZFSPool] = models.ForeignKey(ZFSPool, on_delete=models.CASCADE, related_name="vdevs")
    pool_id: int
    vdev_class: models.CharField[str] = models.CharField(
        max_length=8, choices=VdevClassChoices, default=VdevClassChoices.DATA
    )
    redundancy: models.CharField[str] = models.CharField(
        max_length=8, choices=VdevRedundancyChoices, default=VdevRedundancyChoices.STRIPE
    )
    index: models.PositiveSmallIntegerField[int] = models.PositiveSmallIntegerField(
        default=0, help_text="Order of this vdev within its class in the pool."
    )
    draid_config: models.JSONField[Any] = models.JSONField(
        default=dict,
        blank=True,
        help_text="dRAID parameters (data, children, spares) when redundancy is draid*.",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["pool", "vdev_class", "index"]
        verbose_name = "ZFS Vdev"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["pool", "vdev_class", "index"],
                name="netbox_zfs_vdev_unique_pool_class_index",
            ),
        )

    def __str__(self) -> str:
        return f"{self.pool}: {self.vdev_class} {self.redundancy} #{self.index}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsvdev", args=[self.pk])

    def get_vdev_class_color(self) -> str | None:
        return VdevClassChoices.colors.get(self.vdev_class)


class ZFSVdevMember(NetBoxModel):
    """A member of a vdev: a reference to a netbox-fs partition. A partition may back members in
    more than one vdev — a hot-spare disk shared across several pools is the same partition listed
    in each pool's spare vdev — so this is a FK, uniqued per ``(vdev, partition)`` to forbid listing
    the same partition twice in one vdev. A drive's live partition and its hot-spare partition are
    still two separate members in two different (class) vdevs."""

    vdev: models.ForeignKey[ZFSVdev] = models.ForeignKey(ZFSVdev, on_delete=models.CASCADE, related_name="members")
    partition: models.ForeignKey[Any] = models.ForeignKey(
        "netbox_fs.Partition",
        on_delete=models.PROTECT,
        related_name="zfs_members",
        help_text="The partition backing this member (PROTECTed — can't be deleted while in use).",
    )
    device_link_type: models.CharField[str] = models.CharField(
        max_length=16, choices=DeviceLinkTypeChoices, default=DeviceLinkTypeChoices.BY_PARTUUID
    )
    whole_disk: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="ZFS was given the whole disk and created the partition itself."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["vdev", "partition"]
        verbose_name = "ZFS Vdev Member"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["vdev", "partition"], name="netbox_zfs_vdevmember_unique"),
        )

    def __str__(self) -> str:
        return f"{self.vdev} ← {self.partition}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsvdevmember", args=[self.pk])


class ZFSDataset(NetBoxModel):
    """A ZFS filesystem dataset. Hierarchical via ``parent`` (ZFS ``destroy -r`` cascades)."""

    pool: models.ForeignKey[ZFSPool] = models.ForeignKey(ZFSPool, on_delete=models.CASCADE, related_name="datasets")
    parent: models.ForeignKey[Any | None] = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )
    name: models.CharField[str] = models.CharField(
        max_length=255, help_text="Full dataset path, e.g. tank/db/postgres."
    )
    recordsize: models.CharField[str] = models.CharField(max_length=16, blank=True, help_text="e.g. 128K, 16K.")
    compression: models.CharField[str] = models.CharField(max_length=16, choices=ZFSCompressionChoices, blank=True)
    atime: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    dedup: models.CharField[str] = models.CharField(max_length=8, choices=ZFSDedupChoices, blank=True)
    quota: models.CharField[str] = models.CharField(max_length=32, blank=True, help_text="e.g. 10G, none.")
    refquota: models.CharField[str] = models.CharField(max_length=32, blank=True)
    reservation: models.CharField[str] = models.CharField(max_length=32, blank=True)
    mountpoint: models.CharField[str] = models.CharField(max_length=255, blank=True)
    canmount: models.CharField[str] = models.CharField(max_length=8, choices=ZFSCanmountChoices, blank=True)
    encryption: models.CharField[str] = models.CharField(max_length=16, choices=ZFSEncryptionChoices, blank=True)
    encryptionroot: models.CharField[str] = models.CharField(max_length=255, blank=True)
    keyformat: models.CharField[str] = models.CharField(max_length=16, choices=ZFSKeyformatChoices, blank=True)
    keylocation: models.CharField[str] = models.CharField(max_length=255, blank=True)
    pbkdf2iters: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(
        null=True, blank=True, help_text="Passphrase PBKDF2 iteration count (encryption)."
    )
    # --- inheritable behaviour toggles (blank/NULL => inherited or default) ---
    relatime: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    exec: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    setuid: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    devices: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    readonly: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    nbmand: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    vscan: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    overlay: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    zoned: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    # --- enumerated tunables ---
    checksum: models.CharField[str] = models.CharField(max_length=10, choices=ZFSChecksumChoices, blank=True)
    xattr: models.CharField[str] = models.CharField(max_length=3, choices=ZFSXattrChoices, blank=True)
    acltype: models.CharField[str] = models.CharField(max_length=6, choices=ZFSAclTypeChoices, blank=True)
    aclinherit: models.CharField[str] = models.CharField(max_length=14, choices=ZFSAclInheritChoices, blank=True)
    aclmode: models.CharField[str] = models.CharField(max_length=11, choices=ZFSAclModeChoices, blank=True)
    sync: models.CharField[str] = models.CharField(max_length=8, choices=ZFSSyncChoices, blank=True)
    logbias: models.CharField[str] = models.CharField(max_length=10, choices=ZFSLogbiasChoices, blank=True)
    snapdir: models.CharField[str] = models.CharField(max_length=7, choices=ZFSSnapdirChoices, blank=True)
    primarycache: models.CharField[str] = models.CharField(max_length=8, choices=ZFSCacheChoices, blank=True)
    secondarycache: models.CharField[str] = models.CharField(max_length=8, choices=ZFSCacheChoices, blank=True)
    redundant_metadata: models.CharField[str] = models.CharField(
        max_length=4, choices=ZFSRedundantMetadataChoices, blank=True
    )
    dnodesize: models.CharField[str] = models.CharField(max_length=6, choices=ZFSDnodeSizeChoices, blank=True)
    volmode: models.CharField[str] = models.CharField(max_length=7, choices=ZFSVolModeChoices, blank=True)
    copies: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True, blank=True, choices=[(1, "1"), (2, "2"), (3, "3")]
    )
    # --- create-time immutables (not inherited) ---
    casesensitivity: models.CharField[str] = models.CharField(
        max_length=11, choices=ZFSCasesensitivityChoices, blank=True
    )
    normalization: models.CharField[str] = models.CharField(max_length=6, choices=ZFSNormalizationChoices, blank=True)
    utf8only: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    version: models.CharField[str] = models.CharField(max_length=8, blank=True, help_text="On-disk filesystem version.")
    # --- sharing ---
    sharenfs: models.CharField[str] = models.CharField(
        max_length=512, blank=True, help_text="NFS export ACL (or on/off)."
    )
    sharesmb: models.CharField[str] = models.CharField(max_length=512, blank=True, help_text="SMB share (or on/off).")
    # --- space limits (not inherited) ---
    refreservation: models.CharField[str] = models.CharField(max_length=32, blank=True)
    snapshot_limit: models.CharField[str] = models.CharField(max_length=16, blank=True)
    filesystem_limit: models.CharField[str] = models.CharField(max_length=16, blank=True)
    special_small_blocks: models.CharField[str] = models.CharField(max_length=16, blank=True)
    # --- SELinux contexts / MAC label ---
    mlslabel: models.CharField[str] = models.CharField(max_length=255, blank=True)
    context: models.CharField[str] = models.CharField(max_length=255, blank=True)
    fscontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    defcontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    rootcontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    advanced: models.JSONField[Any] = models.JSONField(
        default=dict,
        blank=True,
        help_text="Forward-compat catch-all for ZFS properties not yet modelled as fields.",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["pool", "name"]
        verbose_name = "ZFS Dataset"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["pool", "name"], name="netbox_zfs_dataset_unique_pool_name"),
        )

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsdataset", args=[self.pk])

    def effective(self, prop: str) -> Any:
        """Resolve a property's effective value the way ZFS does — at runtime, from the
        dataset hierarchy. A locally-set (non-blank/non-NULL) value wins; otherwise, for
        an inheritable property, walk ``parent`` to the nearest ancestor that sets it.
        Returns ``None`` when nothing is set up the chain, i.e. the ZFS built-in default
        applies. Non-inheritable properties return only this dataset's local value."""
        local = getattr(self, prop, None)
        if local not in (None, ""):
            return local
        if prop not in INHERITABLE_PROPERTIES:
            return None
        node, seen = self.parent, {self.pk}
        while node is not None and node.pk not in seen:
            seen.add(node.pk)
            val = getattr(node, prop, None)
            if val not in (None, ""):
                return val
            node = node.parent
        return None


class ZFSVolume(NetBoxModel):
    """A ZFS volume (zvol) — a block device. ``volsize`` is required (it defines the device);
    ``volblocksize`` is fixed at creation. Zvols are leaves; ``parent`` only places them in the
    namespace."""

    pool: models.ForeignKey[ZFSPool] = models.ForeignKey(ZFSPool, on_delete=models.CASCADE, related_name="volumes")
    parent: models.ForeignKey[ZFSDataset | None] = models.ForeignKey(
        ZFSDataset,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="volumes",
        help_text="Parent dataset for namespace placement (optional).",
    )
    name: models.CharField[str] = models.CharField(max_length=255, help_text="Full zvol path, e.g. tank/vm/disk-0.")
    volsize: models.CharField[str] = models.CharField(
        max_length=32, help_text="Volume size, e.g. 10G — defines the block device size."
    )
    volblocksize: models.CharField[str] = models.CharField(
        max_length=16, blank=True, help_text="Block size set at creation, e.g. 8K, 16K."
    )
    volmode: models.CharField[str] = models.CharField(max_length=7, choices=ZFSVolModeChoices, blank=True)
    snapdev: models.CharField[str] = models.CharField(
        max_length=7,
        choices=ZFSSnapdirChoices,
        blank=True,
        help_text="Visibility of zvol snapshot device nodes (hidden/visible).",
    )
    compression: models.CharField[str] = models.CharField(max_length=16, choices=ZFSCompressionChoices, blank=True)
    dedup: models.CharField[str] = models.CharField(max_length=8, choices=ZFSDedupChoices, blank=True)
    checksum: models.CharField[str] = models.CharField(max_length=10, choices=ZFSChecksumChoices, blank=True)
    copies: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True, blank=True, choices=[(1, "1"), (2, "2"), (3, "3")]
    )
    readonly: models.CharField[str] = models.CharField(max_length=3, choices=ZFSOnOffChoices, blank=True)
    sync: models.CharField[str] = models.CharField(max_length=8, choices=ZFSSyncChoices, blank=True)
    logbias: models.CharField[str] = models.CharField(max_length=10, choices=ZFSLogbiasChoices, blank=True)
    primarycache: models.CharField[str] = models.CharField(max_length=8, choices=ZFSCacheChoices, blank=True)
    secondarycache: models.CharField[str] = models.CharField(max_length=8, choices=ZFSCacheChoices, blank=True)
    redundant_metadata: models.CharField[str] = models.CharField(
        max_length=4, choices=ZFSRedundantMetadataChoices, blank=True
    )
    reservation: models.CharField[str] = models.CharField(max_length=32, blank=True)
    refreservation: models.CharField[str] = models.CharField(max_length=32, blank=True)
    encryption: models.CharField[str] = models.CharField(max_length=16, choices=ZFSEncryptionChoices, blank=True)
    encryptionroot: models.CharField[str] = models.CharField(max_length=255, blank=True)
    keyformat: models.CharField[str] = models.CharField(max_length=16, choices=ZFSKeyformatChoices, blank=True)
    keylocation: models.CharField[str] = models.CharField(max_length=255, blank=True)
    pbkdf2iters: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    mlslabel: models.CharField[str] = models.CharField(max_length=255, blank=True)
    context: models.CharField[str] = models.CharField(max_length=255, blank=True)
    fscontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    defcontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    rootcontext: models.CharField[str] = models.CharField(max_length=255, blank=True)
    advanced: models.JSONField[Any] = models.JSONField(
        default=dict,
        blank=True,
        help_text="Forward-compat catch-all for ZFS properties not yet modelled as fields.",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["pool", "name"]
        verbose_name = "ZFS Volume (zvol)"
        verbose_name_plural = "ZFS Volumes (zvols)"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["pool", "name"], name="netbox_zfs_volume_unique_pool_name"),
        )

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsvolume", args=[self.pk])


# ---------------------------------------------------------------------------
# Observed health: what `zpool status` / `zpool list` last reported, beside the designed topology
# above. Each pool and vdev member has one latest snapshot (overwritten in place); every save with
# a capture time also records that reading in its history.
# ---------------------------------------------------------------------------


class _HealthBase(NetBoxModel):
    METRIC_FIELDS = ()

    class Meta:
        abstract = True

    def metrics(self) -> dict[str, Any]:
        return {f: getattr(self, f) for f in self.METRIC_FIELDS}


class PoolHealthMetrics(_HealthBase):
    health: models.CharField[str] = models.CharField(max_length=16, choices=ZFSHealthChoices, blank=True)
    size_bytes: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    allocated_bytes: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    free_bytes: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    fragmentation_percent: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True, blank=True
    )
    capacity_percent: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True, blank=True
    )
    data_errors: models.BigIntegerField[int | None] = models.BigIntegerField(
        null=True, blank=True, help_text="Files with permanent errors (`zpool status` error count)."
    )
    scrub_state: models.CharField[str] = models.CharField(max_length=16, choices=ZFSScanStateChoices, blank=True)
    scrub_end: models.DateTimeField[datetime | None] = models.DateTimeField(
        null=True, blank=True, help_text="When the last scrub ended."
    )
    scrub_errors: models.BigIntegerField[int | None] = models.BigIntegerField(
        null=True, blank=True, help_text="Errors the last scrub found."
    )

    METRIC_FIELDS = (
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
    )

    class Meta(_HealthBase.Meta):
        abstract = True

    def get_health_color(self) -> str | None:
        return ZFSHealthChoices.colors.get(self.health)


class MemberHealthMetrics(_HealthBase):
    state: models.CharField[str] = models.CharField(max_length=16, choices=ZFSHealthChoices, blank=True)
    read_errors: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    write_errors: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    checksum_errors: models.BigIntegerField[int | None] = models.BigIntegerField(null=True, blank=True)
    slow_ios: models.BigIntegerField[int | None] = models.BigIntegerField(
        null=True, blank=True, help_text="I/Os slower than zio_slow_io_ms."
    )

    METRIC_FIELDS = ("state", "read_errors", "write_errors", "checksum_errors", "slow_ios")

    class Meta(_HealthBase.Meta):
        abstract = True

    def get_state_color(self) -> str | None:
        return ZFSHealthChoices.colors.get(self.state)


class ZFSPoolHealth(PoolHealthMetrics):
    """A pool's latest observed health."""

    pool_id: int
    pool: models.OneToOneField[ZFSPool] = models.OneToOneField(ZFSPool, on_delete=models.CASCADE, related_name="health")
    captured_at: models.DateTimeField[datetime | None] = models.DateTimeField(
        null=True, blank=True, help_text="When `zpool status` was read."
    )

    class Meta(PoolHealthMetrics.Meta):
        ordering: ClassVar[list[str]] = ["pool"]
        verbose_name = "ZFS Pool Health"
        verbose_name_plural = "ZFS Pool Health"

    def __str__(self) -> str:
        return f"Health: {self.pool}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfspoolhealth", args=[self.pk])

    def save(self, *args: Any, **kwargs: Any) -> None:
        super().save(*args, **kwargs)
        if self.captured_at is not None:
            ZFSPoolHealthReading.objects.update_or_create(
                pool_id=self.pool_id, captured_at=self.captured_at, defaults=self.metrics()
            )

    @property
    def readings(self) -> QuerySet[ZFSPoolHealthReading]:
        return ZFSPoolHealthReading.objects.filter(pool_id=self.pool_id).order_by("-captured_at")


class ZFSPoolHealthReading(PoolHealthMetrics):
    """One observed reading of a pool's health: the history behind ``ZFSPoolHealth``."""

    pool: models.ForeignKey[ZFSPool] = models.ForeignKey(
        ZFSPool, on_delete=models.CASCADE, related_name="health_readings"
    )
    captured_at: models.DateTimeField[datetime] = models.DateTimeField()

    class Meta(PoolHealthMetrics.Meta):
        ordering: ClassVar[list[str]] = ["pool", "-captured_at"]
        verbose_name = "ZFS Pool Health Reading"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["pool", "captured_at"], name="netbox_zfs_poolhealthreading_unique"),
        )

    def __str__(self) -> str:
        return f"Health: {self.pool} @ {reading_time(self.captured_at)}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfspoolhealthreading", args=[self.pk])


class ZFSVdevMemberHealth(MemberHealthMetrics):
    """A vdev member's latest observed state and error counters."""

    member_id: int
    member: models.OneToOneField[ZFSVdevMember] = models.OneToOneField(
        ZFSVdevMember, on_delete=models.CASCADE, related_name="health"
    )
    captured_at: models.DateTimeField[datetime | None] = models.DateTimeField(
        null=True, blank=True, help_text="When `zpool status` was read."
    )

    class Meta(MemberHealthMetrics.Meta):
        ordering: ClassVar[list[str]] = ["member"]
        verbose_name = "ZFS Vdev Member Health"
        verbose_name_plural = "ZFS Vdev Member Health"

    def __str__(self) -> str:
        return f"Health: {self.member}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsvdevmemberhealth", args=[self.pk])

    def save(self, *args: Any, **kwargs: Any) -> None:
        super().save(*args, **kwargs)
        if self.captured_at is not None:
            ZFSVdevMemberHealthReading.objects.update_or_create(
                member_id=self.member_id, captured_at=self.captured_at, defaults=self.metrics()
            )

    @property
    def readings(self) -> QuerySet[ZFSVdevMemberHealthReading]:
        return ZFSVdevMemberHealthReading.objects.filter(member_id=self.member_id).order_by("-captured_at")


class ZFSVdevMemberHealthReading(MemberHealthMetrics):
    """One observed reading of a vdev member: the history behind ``ZFSVdevMemberHealth``."""

    member: models.ForeignKey[ZFSVdevMember] = models.ForeignKey(
        ZFSVdevMember, on_delete=models.CASCADE, related_name="health_readings"
    )
    captured_at: models.DateTimeField[datetime] = models.DateTimeField()

    class Meta(MemberHealthMetrics.Meta):
        ordering: ClassVar[list[str]] = ["member", "-captured_at"]
        verbose_name = "ZFS Vdev Member Health Reading"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["member", "captured_at"], name="netbox_zfs_memberhealthreading_unique"),
        )

    def __str__(self) -> str:
        return f"Health: {self.member} @ {reading_time(self.captured_at)}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_zfs:zfsvdevmemberhealthreading", args=[self.pk])
