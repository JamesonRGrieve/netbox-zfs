# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.api.viewsets import NetBoxModelViewSet

from .. import filtersets
from ..models import (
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
from .serializers import (
    ZFSDatasetSerializer,
    ZFSPoolHealthReadingSerializer,
    ZFSPoolHealthSerializer,
    ZFSPoolSerializer,
    ZFSVdevMemberHealthReadingSerializer,
    ZFSVdevMemberHealthSerializer,
    ZFSVdevMemberSerializer,
    ZFSVdevSerializer,
    ZFSVolumeSerializer,
)

if TYPE_CHECKING:
    from utilities.querysets import RestrictedQuerySet


class ZFSPoolViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSPool, ZFSPool] = ZFSPool.objects.prefetch_related("host", "tags")
    serializer_class: type[ZFSPoolSerializer] = ZFSPoolSerializer
    filterset_class = filtersets.ZFSPoolFilterSet


class ZFSVdevViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSVdev, ZFSVdev] = ZFSVdev.objects.prefetch_related("pool", "tags")
    serializer_class: type[ZFSVdevSerializer] = ZFSVdevSerializer
    filterset_class = filtersets.ZFSVdevFilterSet


class ZFSVdevMemberViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSVdevMember, ZFSVdevMember] = ZFSVdevMember.objects.prefetch_related(
        "vdev", "vdev__pool", "partition", "partition__disk", "tags"
    )
    serializer_class: type[ZFSVdevMemberSerializer] = ZFSVdevMemberSerializer
    filterset_class = filtersets.ZFSVdevMemberFilterSet


class ZFSDatasetViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSDataset, ZFSDataset] = ZFSDataset.objects.prefetch_related("pool", "parent", "tags")
    serializer_class: type[ZFSDatasetSerializer] = ZFSDatasetSerializer
    filterset_class = filtersets.ZFSDatasetFilterSet


class ZFSVolumeViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSVolume, ZFSVolume] = ZFSVolume.objects.prefetch_related("pool", "parent", "tags")
    serializer_class: type[ZFSVolumeSerializer] = ZFSVolumeSerializer
    filterset_class = filtersets.ZFSVolumeFilterSet


class ZFSPoolHealthViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSPoolHealth, ZFSPoolHealth] = ZFSPoolHealth.objects.prefetch_related("pool", "tags")
    serializer_class: type[ZFSPoolHealthSerializer] = ZFSPoolHealthSerializer
    filterset_class = filtersets.ZFSPoolHealthFilterSet


class ZFSPoolHealthReadingViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSPoolHealthReading, ZFSPoolHealthReading] = (
        ZFSPoolHealthReading.objects.prefetch_related("pool", "tags")
    )
    serializer_class: type[ZFSPoolHealthReadingSerializer] = ZFSPoolHealthReadingSerializer
    filterset_class = filtersets.ZFSPoolHealthReadingFilterSet


class ZFSVdevMemberHealthViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSVdevMemberHealth, ZFSVdevMemberHealth] = (
        ZFSVdevMemberHealth.objects.prefetch_related("member", "tags")
    )
    serializer_class: type[ZFSVdevMemberHealthSerializer] = ZFSVdevMemberHealthSerializer
    filterset_class = filtersets.ZFSVdevMemberHealthFilterSet


class ZFSVdevMemberHealthReadingViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ZFSVdevMemberHealthReading, ZFSVdevMemberHealthReading] = (
        ZFSVdevMemberHealthReading.objects.prefetch_related("member", "tags")
    )
    serializer_class: type[ZFSVdevMemberHealthReadingSerializer] = ZFSVdevMemberHealthReadingSerializer
    filterset_class = filtersets.ZFSVdevMemberHealthReadingFilterSet
