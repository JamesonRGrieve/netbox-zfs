# SPDX-License-Identifier: AGPL-3.0-or-later
"""FilterSet tests against a real DB (no mocks): explicit `<fk>_id` filters scope correctly."""

from __future__ import annotations

from typing import Any

from dcim.models import Manufacturer
from django.db.models import QuerySet
from django.test import TestCase
from netbox_fs.models import Disk, Partition
from netbox_inventory.models import Asset, InventoryItemType
from utilities.testing import create_test_device

from netbox_zfs.choices import VdevClassChoices, VdevRedundancyChoices
from netbox_zfs.filtersets import (
    ZFSDatasetFilterSet,
    ZFSPoolFilterSet,
    ZFSPoolHealthFilterSet,
    ZFSPoolHealthReadingFilterSet,
    ZFSVdevFilterSet,
    ZFSVdevMemberFilterSet,
    ZFSVdevMemberHealthFilterSet,
    ZFSVdevMemberHealthReadingFilterSet,
    ZFSVolumeFilterSet,
)
from netbox_zfs.models import (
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
from netbox_zfs.tests.test_health import GUID, T1, topology


def _inv_type() -> InventoryItemType:
    mfr = Manufacturer.objects.create(name="ACME", slug="acme")
    return InventoryItemType.objects.create(manufacturer=mfr, model="DM1", slug="dm1")


class ZFSPoolFilterSetTest(TestCase):
    host: Any
    queryset: QuerySet[ZFSPool] = ZFSPool.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.host = create_test_device("h1")
        ZFSPool.objects.create(name="tank", host=cls.host, comment="primary")
        ZFSPool.objects.create(name="backup")

    def test_host_id(self) -> None:
        self.assertEqual(ZFSPoolFilterSet({"host_id": [self.host.pk]}, self.queryset).qs.count(), 1)

    def test_search(self) -> None:
        self.assertEqual(ZFSPoolFilterSet({"q": "tank"}, self.queryset).qs.count(), 1)
        self.assertEqual(ZFSPoolFilterSet({"q": "primary"}, self.queryset).qs.count(), 1)


class ZFSVdevFilterSetTest(TestCase):
    pool: ZFSPool
    pool2: ZFSPool
    queryset: QuerySet[ZFSVdev] = ZFSVdev.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.pool = ZFSPool.objects.create(name="tank")
        cls.pool2 = ZFSPool.objects.create(name="backup")
        ZFSVdev.objects.create(
            pool=cls.pool, vdev_class=VdevClassChoices.DATA, index=0, redundancy=VdevRedundancyChoices.RAIDZ2
        )
        ZFSVdev.objects.create(
            pool=cls.pool, vdev_class=VdevClassChoices.LOG, index=0, redundancy=VdevRedundancyChoices.MIRROR
        )
        ZFSVdev.objects.create(pool=cls.pool2, vdev_class=VdevClassChoices.DATA, index=0)

    def test_pool_id(self) -> None:
        self.assertEqual(ZFSVdevFilterSet({"pool_id": [self.pool.pk]}, self.queryset).qs.count(), 2)

    def test_vdev_class(self) -> None:
        self.assertEqual(ZFSVdevFilterSet({"vdev_class": [VdevClassChoices.LOG]}, self.queryset).qs.count(), 1)

    def test_redundancy(self) -> None:
        self.assertEqual(ZFSVdevFilterSet({"redundancy": [VdevRedundancyChoices.MIRROR]}, self.queryset).qs.count(), 1)

    def test_search_matches_pool_name(self) -> None:
        self.assertEqual(ZFSVdevFilterSet({"q": "tank"}, self.queryset).qs.count(), 2)
        self.assertEqual(ZFSVdevFilterSet({"q": "backup"}, self.queryset).qs.count(), 1)
        self.assertEqual(ZFSVdevFilterSet({"q": "absent"}, self.queryset).qs.count(), 0)


class ZFSVdevMemberFilterSetTest(TestCase):
    parts: list[Partition]
    vdev: ZFSVdev
    vdev2: ZFSVdev
    queryset: QuerySet[ZFSVdevMember] = ZFSVdevMember.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        iit = _inv_type()
        asset = Asset.objects.create(inventoryitem_type=iit, serial="MF", status="stored")
        disk = Disk.objects.create(asset=asset, total_sectors=10_000_000)
        cls.parts = [
            Partition.objects.create(
                disk=disk,
                number=i + 1,
                start_sector=2048 + i * 100_000,
                end_sector=2048 + i * 100_000 + 50_000,
                usage="zfs_member",
            )
            for i in range(3)
        ]
        pool = ZFSPool.objects.create(name="tank")
        cls.vdev = ZFSVdev.objects.create(pool=pool, vdev_class="data", index=0)
        cls.vdev2 = ZFSVdev.objects.create(pool=pool, vdev_class="spare", index=0)
        ZFSVdevMember.objects.create(vdev=cls.vdev, partition=cls.parts[0])
        ZFSVdevMember.objects.create(vdev=cls.vdev, partition=cls.parts[1])
        ZFSVdevMember.objects.create(vdev=cls.vdev2, partition=cls.parts[2])

    def test_vdev_id(self) -> None:
        self.assertEqual(ZFSVdevMemberFilterSet({"vdev_id": [self.vdev.pk]}, self.queryset).qs.count(), 2)

    def test_partition_id(self) -> None:
        self.assertEqual(ZFSVdevMemberFilterSet({"partition_id": [self.parts[2].pk]}, self.queryset).qs.count(), 1)

    def test_search_matches_pool_name(self) -> None:
        self.assertEqual(ZFSVdevMemberFilterSet({"q": "tank"}, self.queryset).qs.count(), 3)
        self.assertEqual(ZFSVdevMemberFilterSet({"q": "absent"}, self.queryset).qs.count(), 0)


class ZFSDatasetFilterSetTest(TestCase):
    pool: ZFSPool
    queryset: QuerySet[ZFSDataset] = ZFSDataset.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.pool = ZFSPool.objects.create(name="tank")
        pool2 = ZFSPool.objects.create(name="backup")
        ZFSDataset.objects.create(
            pool=cls.pool,
            name="tank/db",
            mountpoint="/db",
            checksum="blake3",
            sharenfs="rw=192.168.5.130/31",
        )
        ZFSDataset.objects.create(pool=cls.pool, name="tank/vm")
        ZFSDataset.objects.create(pool=pool2, name="backup/snap")

    def test_pool_id(self) -> None:
        self.assertEqual(ZFSDatasetFilterSet({"pool_id": [self.pool.pk]}, self.queryset).qs.count(), 2)

    def test_search(self) -> None:
        self.assertEqual(ZFSDatasetFilterSet({"q": "tank/db"}, self.queryset).qs.count(), 1)
        self.assertEqual(ZFSDatasetFilterSet({"q": "/db"}, self.queryset).qs.count(), 1)

    def test_search_matches_sharenfs(self) -> None:
        self.assertEqual(ZFSDatasetFilterSet({"q": "192.168.5.130"}, self.queryset).qs.count(), 1)

    def test_checksum_filter(self) -> None:
        self.assertEqual(ZFSDatasetFilterSet({"checksum": "blake3"}, self.queryset).qs.count(), 1)


class ZFSVolumeFilterSetTest(TestCase):
    pool: ZFSPool
    queryset: QuerySet[ZFSVolume] = ZFSVolume.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.pool = ZFSPool.objects.create(name="tank")
        pool2 = ZFSPool.objects.create(name="backup")
        ZFSVolume.objects.create(pool=cls.pool, name="tank/vm/disk0", volsize="10G", volmode="dev", checksum="sha256")
        ZFSVolume.objects.create(pool=pool2, name="backup/vm/disk0", volsize="10G")

    def test_pool_id(self) -> None:
        self.assertEqual(ZFSVolumeFilterSet({"pool_id": [self.pool.pk]}, self.queryset).qs.count(), 1)

    def test_search(self) -> None:
        self.assertEqual(ZFSVolumeFilterSet({"q": "tank/vm"}, self.queryset).qs.count(), 1)

    def test_volmode_filter(self) -> None:
        self.assertEqual(ZFSVolumeFilterSet({"volmode": "dev"}, self.queryset).qs.count(), 1)


class HealthFilterSetSearchTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        pool, members = topology()
        other, other_members = topology(serials=["OTHER-1"], guid="2", name="other")
        for p in (pool, other):
            ZFSPoolHealth.objects.create(pool=p, health="ONLINE", captured_at=T1)
        for m in (*members, *other_members):
            ZFSVdevMemberHealth.objects.create(member=m, state="ONLINE", captured_at=T1)

    def test_pool_health_search_by_name_and_guid(self) -> None:
        qs = ZFSPoolHealth.objects.all()
        self.assertEqual(ZFSPoolHealthFilterSet({"q": "pool_3tb"}, qs).qs.count(), 1)
        self.assertEqual(ZFSPoolHealthFilterSet({"q": GUID}, qs).qs.count(), 1)
        self.assertEqual(ZFSPoolHealthFilterSet({"q": "absent"}, qs).qs.count(), 0)

    def test_pool_health_reading_search_by_name_and_guid(self) -> None:
        qs = ZFSPoolHealthReading.objects.all()
        self.assertEqual(ZFSPoolHealthReadingFilterSet({"q": "other"}, qs).qs.count(), 1)
        self.assertEqual(ZFSPoolHealthReadingFilterSet({"q": GUID}, qs).qs.count(), 1)
        self.assertEqual(ZFSPoolHealthReadingFilterSet({"q": "absent"}, qs).qs.count(), 0)

    def test_member_health_search_by_pool_name_and_serial(self) -> None:
        qs = ZFSVdevMemberHealth.objects.all()
        self.assertEqual(ZFSVdevMemberHealthFilterSet({"q": "pool_3tb"}, qs).qs.count(), 2)
        self.assertEqual(ZFSVdevMemberHealthFilterSet({"q": "SER-1"}, qs).qs.count(), 1)
        self.assertEqual(ZFSVdevMemberHealthFilterSet({"q": "absent"}, qs).qs.count(), 0)

    def test_member_health_reading_search_by_pool_name_and_serial(self) -> None:
        qs = ZFSVdevMemberHealthReading.objects.all()
        self.assertEqual(ZFSVdevMemberHealthReadingFilterSet({"q": "other"}, qs).qs.count(), 1)
        self.assertEqual(ZFSVdevMemberHealthReadingFilterSet({"q": "OTHER-1"}, qs).qs.count(), 1)
        self.assertEqual(ZFSVdevMemberHealthReadingFilterSet({"q": "absent"}, qs).qs.count(), 0)
