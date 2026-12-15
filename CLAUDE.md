# netbox-zfs — Agent Operating Guide

Same engineering + test discipline as `../netbox-pf` and `../netbox-fs`.

`netbox-zfs` is an **AGPL-3.0** NetBox 4.6 plugin: the **native source of truth for ZFS pools,
vdevs, datasets, and zvols**. Vdev members reference **`netbox_fs.Partition`** (not whole drives),
so it **depends on `netbox-fs`** (which depends on `netbox-inventory`). Install/migrate order is
`netbox_inventory` → `netbox_fs` → `netbox_zfs`.

---

## Key Directives / Rules

### DO, ALWAYS:
- If functionality won't work without a parameter, make it a **required positional** parameter.
- Any source change gets **comprehensive tests WITHOUT MOCKS** under `netbox_zfs/tests/`.
- Write concise code. **SPDX header on every source file**.

### DO NOT, EVER:
- Make assumptions or answer with "is likely" / "probably".
- Skip a failing test instead of fixing the root cause.
- **Mock the database, the ORM, the NetBox API test client, or any integration path.** Real test
  DB only. The backfill command is tested against real Asset/Disk/Partition fixtures.

### Python / Django Guidelines:
- Import children of `datetime`: `from datetime import date`.
- Imports are package-relative inside `netbox_zfs` (`from .models import ZFSPool`); the cross-plugin
  partition reference is the one deliberate exception (`from netbox_fs.models import Partition`).
- Models inherit `netbox.models.NetBoxModel`.
- Migrations are **hand-authored**; the initial migration `dependencies` on
  `("netbox_fs", "0001_initial")` enforces cross-plugin ordering. Verify with
  `makemigrations netbox_zfs --check --dry-run`.

---

## Architecture (NetBox 4.6 plugin)

| File | Responsibility |
|------|----------------|
| `__init__.py` | `PluginConfig` — name `netbox_zfs`, `base_url='zfs'` |
| `choices.py` | vdev class & redundancy, device-link type, ZFS property enums |
| `models.py` | `ZFSPool`, `ZFSVdev`, `ZFSVdevMember`, `ZFSDataset`, `ZFSVolume` |
| `migrations/` | hand-authored; cross-plugin FK to `netbox_fs.Partition` |
| `api/`, `filtersets.py`, `tables.py`, `forms.py`, `views.py`, `urls.py`, `navigation.py`, `templates/` | REST API + UI |
| `models.py` (health) | `ZFSPoolHealth` / `ZFSVdevMemberHealth` (1:1 latest, observed) + `…Reading` history (one per owner + `captured_at`); saving a snapshot with `captured_at` records the reading |
| `sync.py`, `jobs.py` | OpenObserve PromQL → health by pool GUID and member (serial → Disk → Partition number → member in that pool); `ZFSHealthSyncJob`, a daily `@system_job` registered in `ready()`; config from `NETBOX_ZFS_OPENOBSERVE_*` env |
| `management/commands/backfill_zfs_from_inventory.py` | idempotent backfill from legacy Asset custom fields |

### Model notes
- `ZFSPool.pool_guid` is `unique`, nullable (blank → NULL via `save()`); it is the stable identity.
  `host` is `SET_NULL`/nullable (pools export/import between hosts).
- `ZFSVdev` splits `vdev_class` from `redundancy` (mirrored SLOG, dRAID). `(pool, class, index)` unique.
- `ZFSVdevMember.partition` is a `ForeignKey` to `netbox_fs.Partition`, `on_delete=PROTECT`, uniqued
  per `(vdev, partition)`. A partition may back members in several vdevs (a hot spare shared across
  pools is the same partition in each pool's spare vdev); it may not appear twice in one vdev.
- `ZFSDataset` is hierarchical (`parent`, CASCADE). `ZFSVolume.volsize` is required; zvols are leaves.
- Observed health stays out of the intent models: it lives in the four health models (typed fields,
  never `last_seen_state`). The collector encodes states as indexes into `ZFSHealthChoices.CODES` /
  `ZFSScanStateChoices.CODES`: never reorder those tuples.

---

## Testing (NO MOCKS — real DB, NetBox test framework)
- `python /opt/netbox/app/netbox/manage.py test netbox_zfs --keepdb -v2`.
- Coverage bar: every model, serializer, filterset, view, plus the cross-plugin FK round-trip, the
  dual-partition (live + spare) drive case, mirrored SLOG, required-`volsize` zvol, and the backfill
  command (idempotency, `--dry-run`, single-partition limitation).

---

## Licensing
- **AGPL-3.0-or-later**. SPDX header in every file.

## Gate and ratchets

Never run lint, type checks or tests on the desktop. The gate runs on a build runner under a Chief of Staff GO, on an
ephemeral NetBox at prod's release with every SI 186 plugin loaded (SOP *Testing a NetBox Plugin on a Build Runner*),
in two tiers; the slow tier runs only once the fast tier is green at that SHA.

- **Fast:** `tools/test_ratchet.py`, `ruff format --check` (zero diff, hard), then the measured metrics: `ruff check`,
  `basedpyright --strict` (app and tests counted apart), `--verifytypes` (needs `netbox_zfs/py.typed`), `vulture
  --min-confidence 80` and `tools/ratchet.py scan`; then `tools/ratchet.py check fast`.
- **Slow:** `makemigrations netbox_zfs --check --dry-run`, the suite under coverage (`[tool.coverage]` in
  `pyproject.toml`), then `tools/ratchet.py check slow` and `final`.

`.ratchet-baseline.json` holds every metric; a metric may improve and never regress. The gate never writes the
baseline: a seed or an improvement fails the run with the whole baseline printed between `RATCHET_BASELINE_BEGIN` and
`RATCHET_BASELINE_END`, and that block is committed as the new baseline. `tools/ratchet.py` and `tools/test_ratchet.py`
are byte-identical copies of netbox-host's reference (checked by md5); change them there first.
