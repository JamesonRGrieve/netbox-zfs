# SPDX-License-Identifier: AGPL-3.0-or-later
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = (("netbox_zfs", "0004_health"),)

    operations = (
        migrations.AlterModelOptions(
            name="zfsvolume",
            options={
                "ordering": ["pool", "name"],
                "verbose_name": "ZFS Volume (zvol)",
                "verbose_name_plural": "ZFS Volumes (zvols)",
            },
        ),
    )
