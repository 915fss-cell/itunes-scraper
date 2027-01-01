import asyncio

from history_store import close_history_pool
from main import scan_all_chart_types


async def main() -> None:
    try:
        result = await scan_all_chart_types()
        print(
            "Saved {itemsSaved} chart entries across {snapshotsSaved} storefront snapshots "
            "for {chartTypes} chart types; {failedFeeds} storefront feeds were unavailable.".format(**result)
        )
        if result["failedFeeds"]:
            raise SystemExit("The scan completed with missing storefront feeds.")
    finally:
        await close_history_pool()


if __name__ == "__main__":
    asyncio.run(main())
