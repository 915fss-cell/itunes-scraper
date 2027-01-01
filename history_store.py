import asyncio
import hashlib
import os
from datetime import date, datetime, timezone
from urllib.parse import urlparse

import asyncpg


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
) -> None:
    pool = await get_pool()
    item_rows = _snapshot_item_rows(items)
    snapshot_date = datetime.now(timezone.utc).date()

    try:
        async with pool.acquire() as connection:
            async with connection.transaction():
                snapshot = await connection.fetchrow(
                    """
                    INSERT INTO itunes_chart_snapshots
                        (region_code, region_name, chart_type, snapshot_date, fetched_at, item_count)
                    VALUES ($1, $2, $3, $4, NOW(), $5)
                    ON CONFLICT (region_code, chart_type, snapshot_date)
                    DO UPDATE SET
                        region_name = EXCLUDED.region_name,
                        fetched_at = NOW(),
                        item_count = EXCLUDED.item_count
                    RETURNING id
                    """,
                    region_code,
                    region_name,
                    chart_type,
                    snapshot_date,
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

    results = await asyncio.gather(
        *(
            _save_chart_snapshot(chart_type, region_code, region_name, items)
            for region_code, region_name, items in snapshots
        ),
        return_exceptions=True,
    )
    errors = [result for result in results if isinstance(result, BaseException)]
    if errors:
        raise HistoryStorageError("One or more chart snapshots could not be saved.") from errors[0]


async def list_history_snapshots(
    region_code: str | None,
    chart_type: str | None,
    snapshot_date: date | None,
    limit: int,
    offset: int,
) -> tuple[list[dict[str, object]], int]:
    pool = await get_pool()
    where = """
        ($1::text IS NULL OR region_code = $1)
        AND ($2::text IS NULL OR chart_type = $2)
        AND ($3::date IS NULL OR snapshot_date = $3)
    """

    try:
        async with pool.acquire() as connection:
            total = await connection.fetchval(
                f"SELECT COUNT(*) FROM itunes_chart_snapshots WHERE {where}",
                region_code,
                chart_type,
                snapshot_date,
            )
            rows = await connection.fetch(
                f"""
                WITH selected_snapshots AS (
                    SELECT id, region_code, region_name, chart_type, snapshot_date, fetched_at, item_count
                    FROM itunes_chart_snapshots
                    WHERE {where}
                    ORDER BY snapshot_date DESC, fetched_at DESC, region_name ASC, chart_type ASC
                    LIMIT $4 OFFSET $5
                )
                SELECT
                    s.id AS snapshot_id,
                    s.region_code,
                    s.region_name,
                    s.chart_type,
                    s.snapshot_date,
                    s.fetched_at,
                    s.item_count,
                    i.item_id,
                    i.rank,
                    i.title,
                    i.artist,
                    i.image_url,
                    i.store_url
                FROM selected_snapshots AS s
                LEFT JOIN itunes_chart_snapshot_items AS i ON i.snapshot_id = s.id
                ORDER BY s.snapshot_date DESC, s.fetched_at DESC, s.region_name ASC, s.chart_type ASC, i.rank ASC
                """,
                region_code,
                chart_type,
                snapshot_date,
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
                "fetchedAt": row["fetched_at"].isoformat(),
                "itemCount": row["item_count"],
                "items": [],
            }
            snapshots_by_id[snapshot_id] = snapshot

        if row["item_id"] is not None:
            snapshot["items"].append(
                {
                    "itemId": row["item_id"],
                    "rank": row["rank"],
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
