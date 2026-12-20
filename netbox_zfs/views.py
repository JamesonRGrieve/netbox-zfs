# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from netbox.views import generic

from . import filtersets, forms, models, tables

if TYPE_CHECKING:
    from django.http import HttpRequest
    from utilities.querysets import RestrictedQuerySet


class ZFSPoolView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSPool, models.ZFSPool] = models.ZFSPool.objects.all()


class ZFSPoolListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSPool, models.ZFSPool] = models.ZFSPool.objects.all()
    table = tables.ZFSPoolTable
    filterset = filtersets.ZFSPoolFilterSet
    filterset_form = forms.ZFSPoolFilterForm


class ZFSPoolEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSPool, models.ZFSPool] = models.ZFSPool.objects.all()
    form = forms.ZFSPoolForm


class ZFSPoolDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPool, models.ZFSPool] = models.ZFSPool.objects.all()


class ZFSPoolBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPool, models.ZFSPool] = models.ZFSPool.objects.all()
    table = tables.ZFSPoolTable


class ZFSVdevView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSVdev, models.ZFSVdev] = models.ZFSVdev.objects.all()


class ZFSVdevListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSVdev, models.ZFSVdev] = models.ZFSVdev.objects.all()
    table = tables.ZFSVdevTable
    filterset = filtersets.ZFSVdevFilterSet
    filterset_form = forms.ZFSVdevFilterForm


class ZFSVdevEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSVdev, models.ZFSVdev] = models.ZFSVdev.objects.all()
    form = forms.ZFSVdevForm


class ZFSVdevDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdev, models.ZFSVdev] = models.ZFSVdev.objects.all()


class ZFSVdevBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdev, models.ZFSVdev] = models.ZFSVdev.objects.all()
    table = tables.ZFSVdevTable


class ZFSVdevMemberView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSVdevMember, models.ZFSVdevMember] = models.ZFSVdevMember.objects.all()


class ZFSVdevMemberListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSVdevMember, models.ZFSVdevMember] = models.ZFSVdevMember.objects.all()
    table = tables.ZFSVdevMemberTable
    filterset = filtersets.ZFSVdevMemberFilterSet
    filterset_form = forms.ZFSVdevMemberFilterForm


class ZFSVdevMemberEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSVdevMember, models.ZFSVdevMember] = models.ZFSVdevMember.objects.all()
    form = forms.ZFSVdevMemberForm


class ZFSVdevMemberDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMember, models.ZFSVdevMember] = models.ZFSVdevMember.objects.all()


class ZFSVdevMemberBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMember, models.ZFSVdevMember] = models.ZFSVdevMember.objects.all()
    table = tables.ZFSVdevMemberTable


class ZFSDatasetView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSDataset, models.ZFSDataset] = models.ZFSDataset.objects.all()


class ZFSDatasetListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSDataset, models.ZFSDataset] = models.ZFSDataset.objects.all()
    table = tables.ZFSDatasetTable
    filterset = filtersets.ZFSDatasetFilterSet
    filterset_form = forms.ZFSDatasetFilterForm


class ZFSDatasetEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSDataset, models.ZFSDataset] = models.ZFSDataset.objects.all()
    form = forms.ZFSDatasetForm


class ZFSDatasetDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSDataset, models.ZFSDataset] = models.ZFSDataset.objects.all()


class ZFSDatasetBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSDataset, models.ZFSDataset] = models.ZFSDataset.objects.all()
    table = tables.ZFSDatasetTable


class ZFSVolumeView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSVolume, models.ZFSVolume] = models.ZFSVolume.objects.all()


class ZFSVolumeListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSVolume, models.ZFSVolume] = models.ZFSVolume.objects.all()
    table = tables.ZFSVolumeTable
    filterset = filtersets.ZFSVolumeFilterSet
    filterset_form = forms.ZFSVolumeFilterForm


class ZFSVolumeEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSVolume, models.ZFSVolume] = models.ZFSVolume.objects.all()
    form = forms.ZFSVolumeForm


class ZFSVolumeDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVolume, models.ZFSVolume] = models.ZFSVolume.objects.all()


class ZFSVolumeBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVolume, models.ZFSVolume] = models.ZFSVolume.objects.all()
    table = tables.ZFSVolumeTable


# Readings shown on a health page; the full history is the filtered readings list.
HISTORY_ROWS = 25


class ZFSPoolHealthView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealth, models.ZFSPoolHealth] = models.ZFSPoolHealth.objects.all()

    def get_extra_context(self, request: HttpRequest, instance: models.ZFSPoolHealth) -> dict[str, Any]:
        del request
        readings = tables.ZFSPoolHealthReadingTable(instance.readings[:HISTORY_ROWS], orderable=False)
        readings.columns.hide("pool")
        return {"readings_table": readings, "readings_count": instance.readings.count()}


class ZFSPoolHealthListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealth, models.ZFSPoolHealth] = models.ZFSPoolHealth.objects.all()
    table = tables.ZFSPoolHealthTable
    filterset = filtersets.ZFSPoolHealthFilterSet
    filterset_form = forms.ZFSPoolHealthFilterForm


class ZFSPoolHealthEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealth, models.ZFSPoolHealth] = models.ZFSPoolHealth.objects.all()
    form = forms.ZFSPoolHealthForm


class ZFSPoolHealthDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealth, models.ZFSPoolHealth] = models.ZFSPoolHealth.objects.all()


class ZFSPoolHealthBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealth, models.ZFSPoolHealth] = models.ZFSPoolHealth.objects.all()
    table = tables.ZFSPoolHealthTable


class ZFSPoolHealthReadingView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealthReading, models.ZFSPoolHealthReading] = (
        models.ZFSPoolHealthReading.objects.all()
    )


class ZFSPoolHealthReadingListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealthReading, models.ZFSPoolHealthReading] = (
        models.ZFSPoolHealthReading.objects.all()
    )
    table = tables.ZFSPoolHealthReadingTable
    filterset = filtersets.ZFSPoolHealthReadingFilterSet
    filterset_form = forms.ZFSPoolHealthReadingFilterForm


class ZFSPoolHealthReadingEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealthReading, models.ZFSPoolHealthReading] = (
        models.ZFSPoolHealthReading.objects.all()
    )
    form = forms.ZFSPoolHealthReadingForm


class ZFSPoolHealthReadingDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealthReading, models.ZFSPoolHealthReading] = (
        models.ZFSPoolHealthReading.objects.all()
    )


class ZFSPoolHealthReadingBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSPoolHealthReading, models.ZFSPoolHealthReading] = (
        models.ZFSPoolHealthReading.objects.all()
    )
    table = tables.ZFSPoolHealthReadingTable


class ZFSVdevMemberHealthView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealth, models.ZFSVdevMemberHealth] = (
        models.ZFSVdevMemberHealth.objects.all()
    )

    def get_extra_context(self, request: HttpRequest, instance: models.ZFSVdevMemberHealth) -> dict[str, Any]:
        del request
        readings = tables.ZFSVdevMemberHealthReadingTable(instance.readings[:HISTORY_ROWS], orderable=False)
        readings.columns.hide("member")
        return {"readings_table": readings, "readings_count": instance.readings.count()}


class ZFSVdevMemberHealthListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealth, models.ZFSVdevMemberHealth] = (
        models.ZFSVdevMemberHealth.objects.all()
    )
    table = tables.ZFSVdevMemberHealthTable
    filterset = filtersets.ZFSVdevMemberHealthFilterSet
    filterset_form = forms.ZFSVdevMemberHealthFilterForm


class ZFSVdevMemberHealthEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealth, models.ZFSVdevMemberHealth] = (
        models.ZFSVdevMemberHealth.objects.all()
    )
    form = forms.ZFSVdevMemberHealthForm


class ZFSVdevMemberHealthDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealth, models.ZFSVdevMemberHealth] = (
        models.ZFSVdevMemberHealth.objects.all()
    )


class ZFSVdevMemberHealthBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealth, models.ZFSVdevMemberHealth] = (
        models.ZFSVdevMemberHealth.objects.all()
    )
    table = tables.ZFSVdevMemberHealthTable


class ZFSVdevMemberHealthReadingView(generic.ObjectView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealthReading, models.ZFSVdevMemberHealthReading] = (
        models.ZFSVdevMemberHealthReading.objects.all()
    )


class ZFSVdevMemberHealthReadingListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealthReading, models.ZFSVdevMemberHealthReading] = (
        models.ZFSVdevMemberHealthReading.objects.all()
    )
    table = tables.ZFSVdevMemberHealthReadingTable
    filterset = filtersets.ZFSVdevMemberHealthReadingFilterSet
    filterset_form = forms.ZFSVdevMemberHealthReadingFilterForm


class ZFSVdevMemberHealthReadingEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealthReading, models.ZFSVdevMemberHealthReading] = (
        models.ZFSVdevMemberHealthReading.objects.all()
    )
    form = forms.ZFSVdevMemberHealthReadingForm


class ZFSVdevMemberHealthReadingDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealthReading, models.ZFSVdevMemberHealthReading] = (
        models.ZFSVdevMemberHealthReading.objects.all()
    )


class ZFSVdevMemberHealthReadingBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ZFSVdevMemberHealthReading, models.ZFSVdevMemberHealthReading] = (
        models.ZFSVdevMemberHealthReading.objects.all()
    )
    table = tables.ZFSVdevMemberHealthReadingTable
