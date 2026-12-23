# SPDX-License-Identifier: AGPL-3.0-or-later
from django.urls import URLPattern, path
from netbox.views.generic import ObjectChangeLogView, ObjectJournalView

from . import models, views
from .bulk import bulk_for_lists

urlpatterns: list[URLPattern] = [
    # Pools
    path("pools/", views.ZFSPoolListView.as_view(), name="zfspool_list"),
    path("pools/add/", views.ZFSPoolEditView.as_view(), name="zfspool_add"),
    path("pools/delete/", views.ZFSPoolBulkDeleteView.as_view(), name="zfspool_bulk_delete"),
    path("pools/<int:pk>/", views.ZFSPoolView.as_view(), name="zfspool"),
    path("pools/<int:pk>/edit/", views.ZFSPoolEditView.as_view(), name="zfspool_edit"),
    path("pools/<int:pk>/delete/", views.ZFSPoolDeleteView.as_view(), name="zfspool_delete"),
    path(
        "pools/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfspool_changelog",
        kwargs={"model": models.ZFSPool},
    ),
    path(
        "pools/<int:pk>/journal/", ObjectJournalView.as_view(), name="zfspool_journal", kwargs={"model": models.ZFSPool}
    ),
    # Vdevs
    path("vdevs/", views.ZFSVdevListView.as_view(), name="zfsvdev_list"),
    path("vdevs/add/", views.ZFSVdevEditView.as_view(), name="zfsvdev_add"),
    path("vdevs/delete/", views.ZFSVdevBulkDeleteView.as_view(), name="zfsvdev_bulk_delete"),
    path("vdevs/<int:pk>/", views.ZFSVdevView.as_view(), name="zfsvdev"),
    path("vdevs/<int:pk>/edit/", views.ZFSVdevEditView.as_view(), name="zfsvdev_edit"),
    path("vdevs/<int:pk>/delete/", views.ZFSVdevDeleteView.as_view(), name="zfsvdev_delete"),
    path(
        "vdevs/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsvdev_changelog",
        kwargs={"model": models.ZFSVdev},
    ),
    path(
        "vdevs/<int:pk>/journal/", ObjectJournalView.as_view(), name="zfsvdev_journal", kwargs={"model": models.ZFSVdev}
    ),
    # Vdev members
    path("vdev-members/", views.ZFSVdevMemberListView.as_view(), name="zfsvdevmember_list"),
    path("vdev-members/add/", views.ZFSVdevMemberEditView.as_view(), name="zfsvdevmember_add"),
    path("vdev-members/delete/", views.ZFSVdevMemberBulkDeleteView.as_view(), name="zfsvdevmember_bulk_delete"),
    path("vdev-members/<int:pk>/", views.ZFSVdevMemberView.as_view(), name="zfsvdevmember"),
    path("vdev-members/<int:pk>/edit/", views.ZFSVdevMemberEditView.as_view(), name="zfsvdevmember_edit"),
    path("vdev-members/<int:pk>/delete/", views.ZFSVdevMemberDeleteView.as_view(), name="zfsvdevmember_delete"),
    path(
        "vdev-members/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsvdevmember_changelog",
        kwargs={"model": models.ZFSVdevMember},
    ),
    path(
        "vdev-members/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfsvdevmember_journal",
        kwargs={"model": models.ZFSVdevMember},
    ),
    # Datasets
    path("datasets/", views.ZFSDatasetListView.as_view(), name="zfsdataset_list"),
    path("datasets/add/", views.ZFSDatasetEditView.as_view(), name="zfsdataset_add"),
    path("datasets/delete/", views.ZFSDatasetBulkDeleteView.as_view(), name="zfsdataset_bulk_delete"),
    path("datasets/<int:pk>/", views.ZFSDatasetView.as_view(), name="zfsdataset"),
    path("datasets/<int:pk>/edit/", views.ZFSDatasetEditView.as_view(), name="zfsdataset_edit"),
    path("datasets/<int:pk>/delete/", views.ZFSDatasetDeleteView.as_view(), name="zfsdataset_delete"),
    path(
        "datasets/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsdataset_changelog",
        kwargs={"model": models.ZFSDataset},
    ),
    path(
        "datasets/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfsdataset_journal",
        kwargs={"model": models.ZFSDataset},
    ),
    # Volumes (zvols)
    path("volumes/", views.ZFSVolumeListView.as_view(), name="zfsvolume_list"),
    path("volumes/add/", views.ZFSVolumeEditView.as_view(), name="zfsvolume_add"),
    path("volumes/delete/", views.ZFSVolumeBulkDeleteView.as_view(), name="zfsvolume_bulk_delete"),
    path("volumes/<int:pk>/", views.ZFSVolumeView.as_view(), name="zfsvolume"),
    path("volumes/<int:pk>/edit/", views.ZFSVolumeEditView.as_view(), name="zfsvolume_edit"),
    path("volumes/<int:pk>/delete/", views.ZFSVolumeDeleteView.as_view(), name="zfsvolume_delete"),
    path(
        "volumes/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsvolume_changelog",
        kwargs={"model": models.ZFSVolume},
    ),
    path(
        "volumes/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfsvolume_journal",
        kwargs={"model": models.ZFSVolume},
    ),
    # ZFSPoolHealth
    path("pool-health/", views.ZFSPoolHealthListView.as_view(), name="zfspoolhealth_list"),
    path("pool-health/add/", views.ZFSPoolHealthEditView.as_view(), name="zfspoolhealth_add"),
    path("pool-health/delete/", views.ZFSPoolHealthBulkDeleteView.as_view(), name="zfspoolhealth_bulk_delete"),
    path("pool-health/<int:pk>/", views.ZFSPoolHealthView.as_view(), name="zfspoolhealth"),
    path("pool-health/<int:pk>/edit/", views.ZFSPoolHealthEditView.as_view(), name="zfspoolhealth_edit"),
    path("pool-health/<int:pk>/delete/", views.ZFSPoolHealthDeleteView.as_view(), name="zfspoolhealth_delete"),
    path(
        "pool-health/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfspoolhealth_changelog",
        kwargs={"model": models.ZFSPoolHealth},
    ),
    path(
        "pool-health/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfspoolhealth_journal",
        kwargs={"model": models.ZFSPoolHealth},
    ),
    # ZFSPoolHealthReading
    path("pool-health-readings/", views.ZFSPoolHealthReadingListView.as_view(), name="zfspoolhealthreading_list"),
    path("pool-health-readings/add/", views.ZFSPoolHealthReadingEditView.as_view(), name="zfspoolhealthreading_add"),
    path(
        "pool-health-readings/delete/",
        views.ZFSPoolHealthReadingBulkDeleteView.as_view(),
        name="zfspoolhealthreading_bulk_delete",
    ),
    path("pool-health-readings/<int:pk>/", views.ZFSPoolHealthReadingView.as_view(), name="zfspoolhealthreading"),
    path(
        "pool-health-readings/<int:pk>/edit/",
        views.ZFSPoolHealthReadingEditView.as_view(),
        name="zfspoolhealthreading_edit",
    ),
    path(
        "pool-health-readings/<int:pk>/delete/",
        views.ZFSPoolHealthReadingDeleteView.as_view(),
        name="zfspoolhealthreading_delete",
    ),
    path(
        "pool-health-readings/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfspoolhealthreading_changelog",
        kwargs={"model": models.ZFSPoolHealthReading},
    ),
    path(
        "pool-health-readings/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfspoolhealthreading_journal",
        kwargs={"model": models.ZFSPoolHealthReading},
    ),
    # ZFSVdevMemberHealth
    path("member-health/", views.ZFSVdevMemberHealthListView.as_view(), name="zfsvdevmemberhealth_list"),
    path("member-health/add/", views.ZFSVdevMemberHealthEditView.as_view(), name="zfsvdevmemberhealth_add"),
    path(
        "member-health/delete/",
        views.ZFSVdevMemberHealthBulkDeleteView.as_view(),
        name="zfsvdevmemberhealth_bulk_delete",
    ),
    path("member-health/<int:pk>/", views.ZFSVdevMemberHealthView.as_view(), name="zfsvdevmemberhealth"),
    path("member-health/<int:pk>/edit/", views.ZFSVdevMemberHealthEditView.as_view(), name="zfsvdevmemberhealth_edit"),
    path(
        "member-health/<int:pk>/delete/",
        views.ZFSVdevMemberHealthDeleteView.as_view(),
        name="zfsvdevmemberhealth_delete",
    ),
    path(
        "member-health/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsvdevmemberhealth_changelog",
        kwargs={"model": models.ZFSVdevMemberHealth},
    ),
    path(
        "member-health/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfsvdevmemberhealth_journal",
        kwargs={"model": models.ZFSVdevMemberHealth},
    ),
    # ZFSVdevMemberHealthReading
    path(
        "member-health-readings/",
        views.ZFSVdevMemberHealthReadingListView.as_view(),
        name="zfsvdevmemberhealthreading_list",
    ),
    path(
        "member-health-readings/add/",
        views.ZFSVdevMemberHealthReadingEditView.as_view(),
        name="zfsvdevmemberhealthreading_add",
    ),
    path(
        "member-health-readings/delete/",
        views.ZFSVdevMemberHealthReadingBulkDeleteView.as_view(),
        name="zfsvdevmemberhealthreading_bulk_delete",
    ),
    path(
        "member-health-readings/<int:pk>/",
        views.ZFSVdevMemberHealthReadingView.as_view(),
        name="zfsvdevmemberhealthreading",
    ),
    path(
        "member-health-readings/<int:pk>/edit/",
        views.ZFSVdevMemberHealthReadingEditView.as_view(),
        name="zfsvdevmemberhealthreading_edit",
    ),
    path(
        "member-health-readings/<int:pk>/delete/",
        views.ZFSVdevMemberHealthReadingDeleteView.as_view(),
        name="zfsvdevmemberhealthreading_delete",
    ),
    path(
        "member-health-readings/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="zfsvdevmemberhealthreading_changelog",
        kwargs={"model": models.ZFSVdevMemberHealthReading},
    ),
    path(
        "member-health-readings/<int:pk>/journal/",
        ObjectJournalView.as_view(),
        name="zfsvdevmemberhealthreading_journal",
        kwargs={"model": models.ZFSVdevMemberHealthReading},
    ),
]
urlpatterns += bulk_for_lists(urlpatterns)
