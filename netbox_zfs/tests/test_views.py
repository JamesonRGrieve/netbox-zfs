# SPDX-License-Identifier: AGPL-3.0-or-later
"""UI view tests (list, add, detail, edit, delete) against real DB rows (no mocks)."""

from __future__ import annotations

from importlib import import_module
from typing import Any

from netbox_zfs.models import ZFSDataset, ZFSPoolHealth, ZFSVdevMemberHealth, ZFSVolume

_OBJECTS = "objects"


def _mgr(model: type) -> Any:
    return getattr(model, _OBJECTS)


_django_test: Any = import_module("django.test")
_django_urls: Any = import_module("django.urls")
_TestCase: Any = _django_test.TestCase
_reverse: Any = _django_urls.reverse


class ZFSViewsTest(_TestCase):
    user: Any
    objects: dict[str, Any]

    @classmethod
    def setUpTestData(cls) -> None:
        users_mod: Any = import_module("users.models")
        cls.user = users_mod.User.objects.create_superuser("zfs-viewer", "viewer@example.com", "pass")
        health: Any = import_module("netbox_zfs.tests.test_health")
        pool, (member, _) = health.topology()
        pool_health = _mgr(ZFSPoolHealth).create(
            pool=pool, health="ONLINE", capacity_percent=93, captured_at=health.T1
        )
        member_health = _mgr(ZFSVdevMemberHealth).create(
            member=member, state="ONLINE", checksum_errors=3, captured_at=health.T1
        )
        cls.objects = {
            "zfspool": pool,
            "zfsvdev": member.vdev,
            "zfsvdevmember": member,
            "zfsdataset": _mgr(ZFSDataset).create(pool=pool, name="data"),
            "zfsvolume": _mgr(ZFSVolume).create(pool=pool, name="vol", volsize=1073741824),
            "zfspoolhealth": pool_health,
            "zfspoolhealthreading": pool_health.readings.get(),
            "zfsvdevmemberhealth": member_health,
            "zfsvdevmemberhealthreading": member_health.readings.get(),
        }

    def test_health_pages_count_their_readings(self) -> None:
        for name in ("zfspoolhealth", "zfsvdevmemberhealth"):
            with self.subTest(model=name):
                resp = self.client.get(self.objects[name].get_absolute_url())
                self.assertEqual(resp.context["readings_count"], 1)

    def setUp(self) -> None:
        self.client.force_login(self.user)

    def test_all_crud_views_render(self) -> None:
        for name, obj in self.objects.items():
            for route, kwargs in (
                (f"plugins:netbox_zfs:{name}_list", {}),
                (f"plugins:netbox_zfs:{name}_add", {}),
                (f"plugins:netbox_zfs:{name}", {"pk": obj.pk}),
                (f"plugins:netbox_zfs:{name}_edit", {"pk": obj.pk}),
                (f"plugins:netbox_zfs:{name}_delete", {"pk": obj.pk}),
            ):
                with self.subTest(route=route):
                    resp = self.client.get(_reverse(route, kwargs=kwargs))
                    expected = (200, 302) if route.endswith("_delete") else (200,)
                    self.assertIn(resp.status_code, expected)
