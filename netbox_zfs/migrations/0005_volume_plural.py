# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import migrations

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [("netbox_zfs", "0004_health"),]

    operations: list[Operation] = [
        migrations.AlterModelOptions(
            name="zfsvolume",
            options={
                "ordering": ["pool", "name"],
                "verbose_name": "ZFS Volume (zvol)",
                "verbose_name_plural": "ZFS Volumes (zvols)",
            },
        ),
    ]
