import asyncio
import hashlib
import os
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

import asyncpg


KST = ZoneInfo("Asia/Seoul")


class HistoryStorageError(RuntimeError):
    pass


_pool: asyncpg.Pool | None = None
_pool_lock = asyncio.Lock()


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is not None:
        return _pool

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise HistoryStorageError("History storage is not configured.")

    async with _pool_lock:
        if _pool is None:
            try:
                _pool = await asyncpg.create_pool(
                    dsn=database_url,
                    min_size=1,
                    max_size=10,
                    command_timeout=30,
                )
            except Exception as error:
                raise HistoryStorageError("Could not connect to history storage.") from error
    return _pool


def _safe_https_url(value: object) -> str | None:
    if not isinstance(value, str) or len(value) > 2048:
        return None
    try:
        parsed = urlparse(value)
        return value if parsed.scheme == "https" and parsed.netloc else None
    except ValueError:
        return None


def _snapshot_item_rows(items: list[dict[str, object]]) -> list[tuple[object, ...]]:
    rows: list[tuple[object, ...]] = []
    for fallback_rank, item in enumerate(items, start=1):
        try:
            rank = int(item.get("rank", fallback_rank))
        except (TypeError, ValueError):
            continue
        if not 1 <= rank <= 100:
            continue

        title = str(item.get("title") or "Untitled").strip()[:500]
        artist = str(item.get("artist") or "Unknown artist").strip()[:500]
        item_id = str(item.get("itemId") or "").strip()[:255]
        if not item_id:
            digest = hashlib.sha256(f"{rank}\0{title}\0{artist}".encode()).hexdigest()[:24]
            item_id = f"fallback-{rank}-{digest}"

        rows.append(
            (
                item_id,
                rank,
                title or "Untitled",
                artist or "Unknown artist",
                _safe_https_url(item.get("image")),
                _safe_https_url(item.get("link")),
            )
        )
    return rows


async def _save_chart_snapshot(
    chart_type: str,
    region_code: str,
    region_name: str,
    items: list[dict[str, object]],
    fetched_at: datetime,
) -> None:
    pool = await get_pool()
    item_rows = _snapshot_item_rows(items)
    fetched_at_kst = fetched_at.astimezone(KST)
    snapshot_date = fetched_at_kst.date()
    snapshot_hour = fetched_at_kst.hour

    try:
        async with pool.acquire() as connection:
            async with connection.transaction():
                snapshot = await connection.fetchrow(
                    """
                    INSERT INTO itunes_chart_snapshots
                        (region_code, region_name, chart_type, snapshot_date, snapshot_hour, fetched_at, item_count)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    RETURNING id
                    """,
                    region_code,
                    region_name,
                    chart_type,
                    snapshot_date,
                    snapshot_hour,
                    fetched_at,
                    len(item_rows),
                )
                snapshot_id = snapshot["id"]
                await connection.execute(
                    "DELETE FROM itunes_chart_snapshot_items WHERE snapshot_id = $1",
                    snapshot_id,
                )
                if item_rows:
                    await connection.executemany(
                        """
                        INSERT INTO itunes_chart_snapshot_items
                            (snapshot_id, item_id, rank, title, artist, image_url, store_url)
                        VALUES ($1, $2, $3, $4, $5, $6, $7)
                        """,
                        [(snapshot_id, *row) for row in item_rows],
                    )
    except HistoryStorageError:
        raise
    except Exception as error:
        raise HistoryStorageError("Could not save a chart snapshot.") from error


async def save_chart_snapshots(
    chart_type: str,
    snapshots: list[tuple[str, str, list[dict[str, object]]]],
) -> None:
    if not snapshots:
        return

    fetched_at = datetime.now(timezone.utc)
    results = await asyncio.gather(
        *(
            _save_chart_snapshot(chart_type, region_code, region_name, items, fetched_at)
            for region_code, region_name, items in snapshots
        ),
        return_exceptions=True,
    )
    errors = [result for result in results if isinstance(result, BaseException)]
    if errors:
        raise HistoryStorageError("One or more chart snapshots could not be saved.") from errors[0]


async def list_history_calendar(year: int | None, month: int | None) -> dict[str, object]:
    pool = await get_pool()
    try:
        async with pool.acquire() as connection:
            latest_date = await connection.fetchval("SELECT MAX((fetched_at AT TIME ZONE 'Asia/Seoul')::date) FROM itunes_chart_snapshots")
            if year is None or month is None:
                latest_date = latest_date or datetime.now(KST).date()
                year, month = latest_date.year, latest_date.month
            rows = await connection.fetch(
                """
                SELECT (fetched_at AT TIME ZONE 'Asia/Seoul')::date AS snapshot_date, chart_type,
                       ARRAY_AGG(DISTINCT EXTRACT(HOUR FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint
                                 ORDER BY EXTRACT(HOUR FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint) AS hours
                FROM itunes_chart_snapshots
                WHERE (fetched_at AT TIME ZONE 'Asia/Seoul')::date >= make_date($1, $2, 1)
                  AND (fetched_at AT TIME ZONE 'Asia/Seoul')::date < (make_date($1, $2, 1) + INTERVAL '1 month')::date
                GROUP BY (fetched_at AT TIME ZONE 'Asia/Seoul')::date, chart_type
                ORDER BY snapshot_date
                """,
                year,
                month,
            )
    except Exception as error:
        raise HistoryStorageError("Could not read chart history calendar.") from error

    days: dict[str, dict[str, list[int]]] = {}
    for row in rows:
        day = row["snapshot_date"].isoformat()
        days.setdefault(day, {})[row["chart_type"]] = list(row["hours"])
    return {
        "year": year,
        "month": month,
        "latestDate": latest_date.isoformat() if latest_date else None,
        "days": days,
    }


async def list_history_snapshot_times(
    snapshot_date: date,
    chart_type: str,
    snapshot_hour: int,
) -> list[datetime]:
    pool = await get_pool()
    try:
        async with pool.acquire() as connection:
            rows = await connection.fetch(
                """
                SELECT DISTINCT date_trunc('minute', fetched_at) AS snapshot_time
                FROM itunes_chart_snapshots
                WHERE (fetched_at AT TIME ZONE 'Asia/Seoul')::date = $1
                  AND chart_type = $2
                  AND EXTRACT(HOUR FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint = $3
                ORDER BY snapshot_time DESC
                """,
                snapshot_date,
                chart_type,
                snapshot_hour,
            )
    except Exception as error:
        raise HistoryStorageError("Could not read chart snapshot times.") from error
    return [row["snapshot_time"] for row in rows]


async def list_previous_chart_ranks(chart_type: str) -> tuple[dict[str, dict[str, int]], set[str]]:
    pool = await get_pool()
    try:
        async with pool.acquire() as connection:
            rows = await connection.fetch(
                """
                WITH ranked_snapshots AS (
                    SELECT id, region_code,
                           ROW_NUMBER() OVER (
                               PARTITION BY region_code
                               ORDER BY snapshot_date DESC, fetched_at DESC, id DESC
                           ) AS snapshot_order
                    FROM itunes_chart_snapshots
                    WHERE chart_type = $1
                )
                SELECT snapshots.region_code, items.item_id, items.rank
                FROM ranked_snapshots AS snapshots
                LEFT JOIN itunes_chart_snapshot_items AS items ON items.snapshot_id = snapshots.id
                WHERE snapshots.snapshot_order = 2
                """,
                chart_type,
            )
    except Exception as error:
        raise HistoryStorageError("Could not read previous chart ranks.") from error

    ranks: dict[str, dict[str, int]] = {}
    regions_with_previous: set[str] = set()
    for row in rows:
        region_code = row["region_code"]
        regions_with_previous.add(region_code)
        if row["item_id"] is not None:
            ranks.setdefault(region_code, {})[row["item_id"]] = row["rank"]
    return ranks, regions_with_previous


async def list_latest_chart_snapshots(chart_type: str) -> list[dict[str, object]]:
    pool = await get_pool()
    try:
        async with pool.acquire() as connection:
            rows = await connection.fetch(
                """
                WITH latest AS (
                    SELECT MAX(fetched_at) AS fetched_at
                    FROM itunes_chart_snapshots
                    WHERE chart_type = $1
                ), selected_snapshots AS (
                    SELECT s.id, s.region_code, s.region_name, s.chart_type,
                           (s.fetched_at AT TIME ZONE 'Asia/Seoul')::date AS snapshot_date,
                           EXTRACT(HOUR FROM s.fetched_at AT TIME ZONE 'Asia/Seoul')::smallint AS snapshot_hour,
                           s.fetched_at, s.item_count
                    FROM itunes_chart_snapshots AS s
                    JOIN latest AS l ON s.fetched_at = l.fetched_at
                    WHERE s.chart_type = $1
                )
                SELECT
                    s.id AS snapshot_id,
                    s.region_code,
                    s.region_name,
                    s.chart_type,
                    s.snapshot_date,
                    s.snapshot_hour,
                    s.fetched_at,
                    s.item_count,
                    i.item_id,
                    i.rank,
                    previous_snapshot.id AS previous_snapshot_id,
                    previous_item.rank AS previous_rank,
                    i.title,
                    i.artist,
                    i.image_url,
                    i.store_url
                FROM selected_snapshots AS s
                LEFT JOIN LATERAL (
                    SELECT previous.id
                    FROM itunes_chart_snapshots AS previous
                    WHERE previous.region_code = s.region_code
                      AND previous.chart_type = s.chart_type
                      AND (previous.fetched_at, previous.id) < (s.fetched_at, s.id)
                    ORDER BY previous.fetched_at DESC, previous.id DESC
                    LIMIT 1
                ) AS previous_snapshot ON TRUE
                LEFT JOIN itunes_chart_snapshot_items AS i ON i.snapshot_id = s.id
                LEFT JOIN itunes_chart_snapshot_items AS previous_item
                    ON previous_item.snapshot_id = previous_snapshot.id
                    AND previous_item.item_id = i.item_id
                ORDER BY s.region_name ASC, i.rank ASC
                """,
                chart_type,
            )
    except Exception as error:
        raise HistoryStorageError("Could not read the latest chart snapshots.") from error

    snapshots_by_id: dict[int, dict[str, object]] = {}
    for row in rows:
        snapshot_id = row["snapshot_id"]
        snapshot = snapshots_by_id.get(snapshot_id)
        if snapshot is None:
            snapshot = {
                "id": snapshot_id,
                "regionCode": row["region_code"],
                "region": row["region_name"],
                "chart": row["chart_type"],
                "date": row["snapshot_date"].isoformat(),
                "hour": row["snapshot_hour"],
                "fetchedAt": row["fetched_at"].isoformat(),
                "itemCount": row["item_count"],
                "hasPreviousSnapshot": row["previous_snapshot_id"] is not None,
                "items": [],
            }
            snapshots_by_id[snapshot_id] = snapshot

        if row["item_id"] is not None:
            snapshot["items"].append(
                {
                    "itemId": row["item_id"],
                    "rank": row["rank"],
                    "previousRank": row["previous_rank"],
                    "title": row["title"],
                    "artist": row["artist"],
                    "image": row["image_url"],
                    "link": row["store_url"],
                }
            )

    return list(snapshots_by_id.values())


async def list_history_snapshots(
    region_code: str | None,
    chart_type: str | None,
    snapshot_date: date | None,
    snapshot_hour: int | None,
    snapshot_minute: int | None,
    limit: int,
    offset: int,
) -> tuple[list[dict[str, object]], int]:
    pool = await get_pool()
    where = """
        ($1::text IS NULL OR region_code = $1)
        AND ($2::text IS NULL OR chart_type = $2)
        AND ($3::date IS NULL OR (fetched_at AT TIME ZONE 'Asia/Seoul')::date = $3)
        AND ($4::smallint IS NULL OR EXTRACT(HOUR FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint = $4)
        AND ($5::smallint IS NULL OR EXTRACT(MINUTE FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint = $5)
    """

    try:
        async with pool.acquire() as connection:
            total = await connection.fetchval(
                f"SELECT COUNT(*) FROM itunes_chart_snapshots WHERE {where}",
                region_code,
                chart_type,
                snapshot_date,
                snapshot_hour,
                snapshot_minute,
            )
            rows = await connection.fetch(
                f"""
                WITH selected_snapshots AS (
                    SELECT id, region_code, region_name, chart_type,
                           (fetched_at AT TIME ZONE 'Asia/Seoul')::date AS snapshot_date,
                           EXTRACT(HOUR FROM fetched_at AT TIME ZONE 'Asia/Seoul')::smallint AS snapshot_hour,
                           fetched_at, item_count
                    FROM itunes_chart_snapshots
                    WHERE {where}
                    ORDER BY fetched_at DESC, region_name ASC, chart_type ASC, id DESC
                    LIMIT $6 OFFSET $7
                )
                SELECT
                    s.id AS snapshot_id,
                    s.region_code,
                    s.region_name,
                    s.chart_type,
                    s.snapshot_date,
                    s.snapshot_hour,
                    s.fetched_at,
                    s.item_count,
                    i.item_id,
                    i.rank,
                    previous_snapshot.id AS previous_snapshot_id,
                    previous_item.rank AS previous_rank,
                    i.title,
                    i.artist,
                    i.image_url,
                    i.store_url
                FROM selected_snapshots AS s
                LEFT JOIN LATERAL (
                    SELECT previous.id
                    FROM itunes_chart_snapshots AS previous
                    WHERE previous.region_code = s.region_code
                      AND previous.chart_type = s.chart_type
                      AND (previous.fetched_at, previous.id) < (s.fetched_at, s.id)
                    ORDER BY previous.fetched_at DESC, previous.id DESC
                    LIMIT 1
                ) AS previous_snapshot ON TRUE
                LEFT JOIN itunes_chart_snapshot_items AS i ON i.snapshot_id = s.id
                LEFT JOIN itunes_chart_snapshot_items AS previous_item
                    ON previous_item.snapshot_id = previous_snapshot.id
                    AND previous_item.item_id = i.item_id
                ORDER BY s.fetched_at DESC, s.region_name ASC, s.chart_type ASC, i.rank ASC
                """,
                region_code,
                chart_type,
                snapshot_date,
                snapshot_hour,
                snapshot_minute,
                limit,
                offset,
            )
    except Exception as error:
        raise HistoryStorageError("Could not read chart history.") from error

    snapshots_by_id: dict[int, dict[str, object]] = {}
    for row in rows:
        snapshot_id = row["snapshot_id"]
        snapshot = snapshots_by_id.get(snapshot_id)
        if snapshot is None:
            snapshot = {
                "id": snapshot_id,
                "regionCode": row["region_code"],
                "region": row["region_name"],
                "chart": row["chart_type"],
                "date": row["snapshot_date"].isoformat(),
                "hour": row["snapshot_hour"],
                "fetchedAt": row["fetched_at"].isoformat(),
                "itemCount": row["item_count"],
                "hasPreviousSnapshot": row["previous_snapshot_id"] is not None,
                "items": [],
            }
            snapshots_by_id[snapshot_id] = snapshot

        if row["item_id"] is not None:
            snapshot["items"].append(
                {
                    "itemId": row["item_id"],
                    "rank": row["rank"],
                    "previousRank": row["previous_rank"],
                    "title": row["title"],
                    "artist": row["artist"],
                    "image": row["image_url"],
                    "link": row["store_url"],
                }
            )

    return list(snapshots_by_id.values()), int(total or 0)


async def close_history_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
