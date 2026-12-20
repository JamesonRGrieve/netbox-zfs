# SPDX-License-Identifier: AGPL-3.0-or-later
"""A cleared JSON box on an edit form is stored as an empty object, never as null (no mocks)."""

from __future__ import annotations

from django.test import TestCase

from netbox_zfs.forms import ZFSDatasetForm, ZFSVdevForm, ZFSVolumeForm


class ClearedJSONBoxTest(TestCase):
    def test_null_becomes_an_empty_object_and_values_are_kept(self) -> None:
        for form_class, field in (
            (ZFSDatasetForm, "advanced"),
            (ZFSVdevForm, "draid_config"),
            (ZFSVolumeForm, "advanced"),
        ):
            with self.subTest(form=form_class.__name__):
                form = form_class()
                for submitted, stored in ((None, {}), ({"a": 1}, {"a": 1})):
                    form.cleaned_data = {field: submitted}
                    self.assertEqual(getattr(form, f"clean_{field}")(), stored)
