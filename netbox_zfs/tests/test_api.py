# SPDX-License-Identifier: AGPL-3.0-or-later
"""REST API CRUD tests against a real DB + real API client (no mocks). Members exercise the
cross-plugin FK to netbox_fs.Partition."""

from __future__ import annotations

from typing import Any, ClassVar

from dcim.models import Manufacturer
from django.db.models import Model
from netbox_fs.models import Disk, Partition
from netbox_inventory.models import Asset, InventoryItemType
from utilities.testing import APIViewTestCases

from netbox_zfs.models import ZFSDataset, ZFSPool, ZFSVdev, ZFSVdevMember, ZFSVolume


class PluginAPI:
    """Plugin API views live under the `plugins-api:` namespace. A plain mixin, not a TestCase,
    so the runner never collects it as a model-less test class."""

    view_namespace = "plugins-api:netbox_zfs"


class ZFSPoolAPITest(
    PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ZFSPool
    brief_fields: ClassVar[Any] = ["display", "id", "name", "pool_guid", "url"]
    bulk_update_data: ClassVar[Any] = {"comment": "bulk"}

    @classmethod
    def setUpTestData(cls) -> None:
        ZFSPool.objects.bulk_create([ZFSPool(name="p1"), ZFSPool(name="p2"), ZFSPool(name="p3")])
        cls.create_data = [
            {"name": "new1"},
            {"name": "new2", "ashift": 12},
            {"name": "new3", "autotrim": "on"},
        ]


class ZFSVdevAPITest(
    PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ZFSVdev
    brief_fields: ClassVar[Any] = ["display", "id", "pool", "redundancy", "url", "vdev_class"]
    bulk_update_data: ClassVar[Any] = {"redundancy": "mirror"}

    @classmethod
    def setUpTestData(cls) -> None:
        pool = ZFSPool.objects.create(name="tank")
        ZFSVdev.objects.bulk_create(
            [
                ZFSVdev(pool=pool, vdev_class="data", index=0, redundancy="raidz2"),
                ZFSVdev(pool=pool, vdev_class="data", index=1, redundancy="raidz2"),
                ZFSVdev(pool=pool, vdev_class="data", index=2, redundancy="raidz2"),
            ]
        )
        cls.create_data = [
            {"pool": pool.pk, "vdev_class": "log", "redundancy": "mirror", "index": 0},
            {"pool": pool.pk, "vdev_class": "cache", "redundancy": "stripe", "index": 0},
            {"pool": pool.pk, "vdev_class": "spare", "redundancy": "stripe", "index": 0},
        ]


class ZFSVdevMemberAPITest(
    PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ZFSVdevMember
    brief_fields: ClassVar[Any] = ["display", "id", "partition", "url", "vdev"]
    bulk_update_data: ClassVar[Any] = {"whole_disk": True}

    @classmethod
    def setUpTestData(cls) -> None:
        mfr = Manufacturer.objects.create(name="ACME", slug="acme")
        iit = InventoryItemType.objects.create(manufacturer=mfr, model="DM1", slug="dm1")
        asset = Asset.objects.create(inventoryitem_type=iit, serial="VM", status="stored")
        disk = Disk.objects.create(asset=asset, total_sectors=10_000_000)
        parts = [
            Partition.objects.create(
                disk=disk,
                number=i + 1,
                start_sector=2048 + i * 100_000,
                end_sector=2048 + i * 100_000 + 50_000,
                usage="zfs_member",
            )
            for i in range(6)
        ]
        pool = ZFSPool.objects.create(name="tank")
        vdev = ZFSVdev.objects.create(pool=pool, vdev_class="data", index=0, redundancy="raidz2")
        ZFSVdevMember.objects.bulk_create(
            [
                ZFSVdevMember(vdev=vdev, partition=parts[0]),
                ZFSVdevMember(vdev=vdev, partition=parts[1]),
                ZFSVdevMember(vdev=vdev, partition=parts[2]),
            ]
        )
        cls.create_data = [
            {"vdev": vdev.pk, "partition": parts[3].pk},
            {"vdev": vdev.pk, "partition": parts[4].pk, "whole_disk": True},
            {"vdev": vdev.pk, "partition": parts[5].pk, "device_link_type": "by-id"},
        ]


class ZFSDatasetAPITest(
    PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ZFSDataset
    brief_fields: ClassVar[Any] = ["display", "id", "name", "url"]
    bulk_update_data: ClassVar[Any] = {"compression": "lz4"}

    @classmethod
    def setUpTestData(cls) -> None:
        pool = ZFSPool.objects.create(name="tank")
        ZFSDataset.objects.bulk_create(
            [
                ZFSDataset(pool=pool, name="tank/a"),
                ZFSDataset(pool=pool, name="tank/b"),
                ZFSDataset(pool=pool, name="tank/c"),
            ]
        )
        cls.create_data = [
            {"pool": pool.pk, "name": "tank/d"},
            {"pool": pool.pk, "name": "tank/e", "compression": "zstd", "recordsize": "16K"},
            {
                "pool": pool.pk,
                "name": "tank/f",
                "mountpoint": "/tank/f",
                "checksum": "blake3",
                "copies": 2,
                "sync": "disabled",
                "xattr": "sa",
                "acltype": "posix",
                "sharenfs": "rw=192.168.5.130/31",
                "special_small_blocks": "32K",
                "pbkdf2iters": 350000,
            },
        ]


class ZFSVolumeAPITest(
    PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ZFSVolume
    brief_fields: ClassVar[Any] = ["display", "id", "name", "url", "volsize"]
    bulk_update_data: ClassVar[Any] = {"compression": "zstd"}

    @classmethod
    def setUpTestData(cls) -> None:
        pool = ZFSPool.objects.create(name="tank")
        ZFSVolume.objects.bulk_create(
            [
                ZFSVolume(pool=pool, name="tank/v1", volsize="10G"),
                ZFSVolume(pool=pool, name="tank/v2", volsize="20G"),
                ZFSVolume(pool=pool, name="tank/v3", volsize="30G"),
            ]
        )
        cls.create_data = [
            {"pool": pool.pk, "name": "tank/v4", "volsize": "5G"},
            {"pool": pool.pk, "name": "tank/v5", "volsize": "6G", "volblocksize": "16K"},
            {
                "pool": pool.pk,
                "name": "tank/v6",
                "volsize": "7G",
                "compression": "lz4",
                "volmode": "dev",
                "snapdev": "visible",
                "checksum": "sha256",
                "copies": 3,
                "sync": "always",
                "refreservation": "7G",
            },
        ]
