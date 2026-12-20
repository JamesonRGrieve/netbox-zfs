# SPDX-License-Identifier: AGPL-3.0-or-later
"""Backfill management-command tests against a real DB (no mocks): cross-plugin synthesis of
Disk/Partition (netbox-fs) + Pool/Vdev/Member (netbox-zfs) from legacy Asset custom fields."""

from __future__ import annotations

from io import StringIO
from typing import Any

from dcim.models import Manufacturer
from django.core.management import call_command
from django.test import TestCase
from extras.models import CustomField
from netbox_fs.models import Disk, Partition
from netbox_inventory.models import Asset, InventoryItemType

from netbox_zfs.models import ZFSPool, ZFSVdev, ZFSVdevMember


class BackfillZFSCommandTest(TestCase):
    a1: Any
    a2: Any
    a_spare: Any
    a_none: Any

    @classmethod
    def setUpTestData(cls) -> None:
        mfr = Manufacturer.objects.create(name="ACME", slug="acme")
        iit = InventoryItemType.objects.create(manufacturer=mfr, model="DM1", slug="dm1")
        cls.a1 = Asset.objects.create(
            inventoryitem_type=iit,
            serial="Z-1",
            status="stored",
            custom_field_data={"zpool": "tank", "vdev": "raidz2-0", "vdev_role": "data", "drive_capacity_gb": 1000},
        )
        cls.a2 = Asset.objects.create(
            inventoryitem_type=iit,
            serial="Z-2",
            status="stored",
            custom_field_data={"zpool": "tank", "vdev": "raidz2-0", "vdev_role": "data", "drive_capacity_gb": 1000},
        )
        cls.a_spare = Asset.objects.create(
            inventoryitem_type=iit,
            serial="Z-S",
            status="stored",
            custom_field_data={"zpool": "tank", "vdev": "", "vdev_role": "spare", "drive_capacity_gb": 1000},
        )
        cls.a_none = Asset.objects.create(
            inventoryitem_type=iit, serial="Z-N", status="stored", custom_field_data={"drive_model": "x"}
        )

    def _run(self, *args: str) -> str:
        out = StringIO()
        call_command("backfill_zfs_from_inventory", *args, stdout=out, stderr=StringIO())
        return out.getvalue()

    def test_dry_run_writes_nothing(self) -> None:
        self._run("--dry-run")
        self.assertEqual(ZFSPool.objects.count(), 0)
        self.assertEqual(Disk.objects.count(), 0)

    def test_backfill_creates_topology(self) -> None:
        self._run()
        self.assertEqual(ZFSPool.objects.filter(name="tank").count(), 1)
        self.assertEqual(ZFSVdev.objects.count(), 2)  # one data vdev (raidz2-0) + one spare vdev
        self.assertEqual(Disk.objects.count(), 3)
        self.assertEqual(Partition.objects.filter(usage="zfs_member").count(), 3)
        self.assertEqual(ZFSVdevMember.objects.count(), 3)
        self.assertEqual(ZFSVdev.objects.get(vdev_class="data").redundancy, "raidz2")
        self.assertEqual(Disk.objects.get(asset=self.a1).total_sectors, 1000 * 1_000_000_000 // 512)

    def test_skips_assets_without_zpool(self) -> None:
        self._run()
        self.assertFalse(Disk.objects.filter(asset=self.a_none).exists())

    def test_idempotent(self) -> None:
        self._run()
        self._run()
        self.assertEqual(ZFSPool.objects.count(), 1)
        self.assertEqual(ZFSVdev.objects.count(), 2)
        self.assertEqual(ZFSVdevMember.objects.count(), 3)
        self.assertEqual(Partition.objects.count(), 3)

    def test_deprecate_fields(self) -> None:
        CustomField.objects.create(name="zpool", type="text")
        CustomField.objects.create(name="vdev", type="text")
        CustomField.objects.create(name="vdev_role", type="text")
        self._run("--deprecate-fields")
        self.assertEqual(CustomField.objects.filter(name__in=["zpool", "vdev", "vdev_role"]).count(), 0)

    def test_dry_run_deprecate_keeps_the_legacy_fields(self) -> None:
        for name in ("zpool", "vdev", "vdev_role"):
            CustomField.objects.create(name=name, type="text")
        out = self._run("--dry-run", "--deprecate-fields")
        self.assertIn("[dry-run] would delete 3 legacy ZFS CustomField definitions.", out)
        self.assertEqual(CustomField.objects.filter(name__in=["zpool", "vdev", "vdev_role"]).count(), 3)

    def test_asset_without_capacity_gets_placeholder_geometry(self) -> None:
        asset = Asset.objects.create(
            inventoryitem_type=self.a1.inventoryitem_type,
            serial="Z-X",
            status="stored",
            custom_field_data={"zpool": "tank", "vdev": "raidz2-0", "vdev_role": "data"},
        )
        self._run()
        self.assertEqual(Disk.objects.get(asset=asset).total_sectors, 1)
        self.assertEqual(ZFSVdevMember.objects.filter(vdev__vdev_class="data").count(), 3)

    def test_already_partitioned_disk_is_skipped_with_a_warning(self) -> None:
        disk = Disk.objects.create(asset=self.a1, total_sectors=10_000_000)
        Partition.objects.create(disk=disk, number=1, start_sector=2048, end_sector=9_000_000, usage="filesystem")
        err = StringIO()
        call_command("backfill_zfs_from_inventory", stdout=StringIO(), stderr=err)
        self.assertIn(f"WARN {self.a1}: disk already partitioned; skipping member synthesis.", err.getvalue())
        self.assertFalse(ZFSVdevMember.objects.filter(partition__disk=disk).exists())
        self.assertEqual(ZFSVdevMember.objects.count(), 2)
