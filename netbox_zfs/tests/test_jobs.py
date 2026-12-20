# SPDX-License-Identifier: AGPL-3.0-or-later
"""The OpenObserve fetch and the daily sync job, against a real HTTP server on the loopback interface
that answers the Prometheus instant-query API (nothing outside this machine is contacted)."""

from __future__ import annotations

import json
import os
import threading
from base64 import b64encode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, ClassVar, cast
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from core.choices import JobStatusChoices
from core.models import Job
from django.test import TestCase

from netbox_zfs import sync
from netbox_zfs.jobs import ZFSHealthSyncJob
from netbox_zfs.models import ZFSPoolHealth, ZFSVdev, ZFSVdevMember, ZFSVdevMemberHealth
from netbox_zfs.tests.test_health import GUID, T1, merged, results, topology

ENV_PREFIX = "NETBOX_ZFS_OPENOBSERVE_"


class _Handler(BaseHTTPRequestHandler):
    @property
    def oo(self) -> _Server:
        return cast("_Server", self.server)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)["query"][0]
        self.oo.requests.append((parsed.path, query, self.headers.get("Authorization", "")))
        if self.oo.failing:
            body: dict[str, Any] = {"status": "error", "error": "boom"}
        else:
            body = {"status": "success", "data": {"result": self.oo.payload.get(query, [])}}
        raw = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format: str, *args: Any) -> None:
        del format, args


class _Server(ThreadingHTTPServer):
    payload: dict[str, list[dict[str, Any]]]
    failing: bool
    requests: list[tuple[str, str, str]]


class _OpenObserveTestCase(TestCase):
    server: ClassVar[_Server]

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.server = _Server(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        super().tearDownClass()

    def setUp(self) -> None:
        super().setUp()
        self.server.payload = {}
        self.server.failing = False
        self.server.requests = []

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def run_job(self, configured: bool = True) -> Job:
        env = {f"{ENV_PREFIX}{k}": v for k, v in (("URL", self.url), ("USERNAME", "u"), ("PASSWORD", "p"))}
        with patch.dict(os.environ):
            for key in env:
                os.environ.pop(key, None)
            if configured:
                os.environ.update(env)
            job = ZFSHealthSyncJob.enqueue(immediate=True)
        return Job.objects.get(pk=job.pk)


class FetchTest(_OpenObserveTestCase):
    def test_queries_each_series_with_basic_auth(self) -> None:
        self.server.payload = results(T1, pool={"health": 0})
        config = sync.OpenObserveConfig(self.url + "/", "default", "u", "p")
        fetched = sync.fetch(config)
        self.assertEqual(set(fetched), set(sync.QUERIES))
        self.assertEqual(fetched["zfs_pool_metric"], self.server.payload["zfs_pool_metric"])
        token = b64encode(b"u:p").decode()
        self.assertEqual(
            sorted(self.server.requests),
            sorted(("/api/default/prometheus/api/v1/query", query, f"Basic {token}") for query in sync.QUERIES),
        )

    def test_error_status_raises(self) -> None:
        self.server.failing = True
        with self.assertRaisesRegex(RuntimeError, "'zfs_pool_metric' failed: boom"):
            sync.fetch(sync.OpenObserveConfig(self.url, "default", "u", "p"))


class SyncJobTest(_OpenObserveTestCase):
    def test_not_configured_logs_and_completes(self) -> None:
        pool, _ = topology()
        job = self.run_job(configured=False)
        self.assertEqual(job.status, JobStatusChoices.STATUS_COMPLETED)
        self.assertIn(f"Not configured: set {sync.ENV_PREFIX}URL", str(job.log_entries))
        self.assertEqual(self.server.requests, [])
        self.assertFalse(ZFSPoolHealth.objects.filter(pool=pool).exists())

    def test_syncs_and_reports_every_kind_of_gap(self) -> None:
        pool, (m1, m2) = topology()
        spare = ZFSVdev.objects.create(pool=pool, vdev_class="spare", index=0, redundancy="stripe")
        ZFSVdevMember.objects.create(vdev=spare, partition=m1.partition)  # SER-1 now matches two members
        self.server.payload = merged(
            results(
                T1,
                pool={"health": 0, "capacity_percent": 93},
                members={
                    ("SER-1", 1): {"state": 0},
                    ("SER-2", 1): {"state": 0, "checksum_errors": 4},
                    ("NO-ASSET", 1): {"state": 0},
                },
            ),
            results(T1, guid="999"),
        )
        job = self.run_job()
        self.assertEqual(job.status, JobStatusChoices.STATUS_COMPLETED)
        log = str(job.log_entries)
        self.assertIn("pools written 1, unchanged 0; members written 1", log)
        self.assertIn("No pool with GUID 999", log)
        self.assertIn(f"No vdev member for pool {GUID}, serial NO-ASSET, partition 1", log)
        self.assertIn(f"Several vdev members for pool {GUID}, serial SER-1, partition 1", log)
        self.assertEqual(ZFSPoolHealth.objects.get(pool=pool).capacity_percent, 93)
        self.assertEqual(ZFSVdevMemberHealth.objects.get(member=m2).checksum_errors, 4)
        self.assertFalse(ZFSVdevMemberHealth.objects.filter(member=m1).exists())

    def test_unchanged_pool_still_completes(self) -> None:
        topology()
        self.server.payload = results(T1, pool={"health": 0})
        self.run_job()
        job = self.run_job()
        self.assertEqual(job.status, JobStatusChoices.STATUS_COMPLETED)
        self.assertIn("pools written 0, unchanged 1; members written 0", str(job.log_entries))

    def test_readings_for_no_known_pool_fail_the_job(self) -> None:
        topology()
        self.server.payload = results(T1, guid="999", pool={"health": 0})
        job = self.run_job()
        self.assertEqual(job.status, JobStatusChoices.STATUS_FAILED)
        self.assertIn("No pool with GUID 999", str(job.log_entries))
        self.assertFalse(ZFSPoolHealth.objects.exists())
