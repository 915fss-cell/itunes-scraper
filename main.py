from datetime import datetime, timezone
from html import escape
from urllib.parse import urlparse

import requests
import streamlit as st

from countrydata import REGIONS

CHARTS = {
    "Top songs": "topsongs",
    "Top albums": "topalbums",
    "Top music videos": "topmusicvideos",
}

st.set_page_config(
    page_title="iTunes Charts Worldwide",
    page_icon="♫",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp { background: #101923; color: #f2f5f7; }
    [data-testid="stSidebar"] { background: #17232e; border-right: 1px solid #2c3944; }
    .block-container { padding-top: 2.7rem; max-width: 1320px; }
    .eyebrow { color: #c3ed45; font-size: .76rem; font-weight: 750; letter-spacing: .17em; text-transform: uppercase; }
    .hero-title { color: #f2f5f7; font-size: clamp(2.5rem, 6vw, 4.5rem); font-weight: 780; letter-spacing: -.065em; line-height: 1.02; margin: .5rem 0 1rem; }
    .hero-copy { color: #aab7c1; font-size: 1.08rem; line-height: 1.55; max-width: 650px; }
    .chart-item { border-top: 1px solid #34414a; padding: 1rem 0; }
    .rank { color: #c3ed45; font-variant-numeric: tabular-nums; font-size: .95rem; font-weight: 750; }
    .item-title { color: #f2f5f7; font-weight: 650; font-size: 1.02rem; line-height: 1.35; }
    .item-meta { color: #aab7c1; font-size: .9rem; line-height: 1.5; }
    div[data-testid="stSelectbox"] label, div[data-testid="stTabs"] button { color: #f2f5f7; }
    [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p { color: #aab7c1 !important; }
    [data-testid="stBaseLinkButton-tertiary"] { color: #c3ed45 !important; }
    [data-testid="stBaseLinkButton-tertiary"]:hover { color: #f2f5f7 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600, show_spinner=False)
def fetch_chart(region_code: str, chart_id: str, limit: int) -> list[dict]:
    url = f"https://itunes.apple.com/{region_code}/rss/{chart_id}/limit={limit}/explicit=true/json"
    response = requests.get(
        url,
        headers={"User-Agent": "iTunesChartsExplorer/1.0"},
        timeout=15,
    )
    response.raise_for_status()
    payload = response.json()
    entries = payload.get("feed", {}).get("entry", [])
    items = []
    for rank, entry in enumerate(entries, start=1):
        title = entry.get("im:name", {}).get("label", "Untitled")
        artist = entry.get("im:artist", {}).get("label", "Unknown artist")
        images = entry.get("im:image", [])
        image = images[-1].get("label") if images else None
        links = entry.get("link", [])
        if isinstance(links, dict):
            links = [links]
        link = next(
            (item.get("attributes", {}).get("href", "") for item in links if isinstance(item, dict)),
            "",
        )
        if link and urlparse(link).scheme != "https":
            link = ""
        items.append({"rank": rank, "title": title, "artist": artist, "image": image, "link": link})
    return items


with st.sidebar:
    st.markdown("<p class='eyebrow'>Browse storefronts</p>", unsafe_allow_html=True)
    region = st.selectbox(
        "Country or region",
        options=list(REGIONS),
        index=list(REGIONS).index("United States"),
        help="Choose an iTunes Store storefront to load its live chart.",
    )
    limit = st.select_slider("Chart size", options=[10, 25, 50, 100], value=100)
    st.caption("Charts are provided by Apple’s public iTunes RSS feeds and refresh every 10 minutes.")

st.markdown("<p class='eyebrow'>Worldwide · iTunes Store</p>", unsafe_allow_html=True)
st.markdown("<h1 class='hero-title'>The charts,<br>everywhere.</h1>", unsafe_allow_html=True)
st.markdown(
    f"<p class='hero-copy'>Explore what listeners are buying in <strong>{region}</strong>. Switch storefronts to see how the sound changes around the world.</p>",
    unsafe_allow_html=True,
)

chart_names = list(CHARTS)
tabs = st.tabs(chart_names)
for tab, chart_name in zip(tabs, chart_names):
    with tab:
        try:
            with st.spinner(f"Loading {chart_name.lower()} in {region}…"):
                entries = fetch_chart(REGIONS[region], CHARTS[chart_name], limit)
            if not entries:
                st.info("Apple returned no chart entries for this storefront.")
            else:
                st.caption(f"{len(entries)} entries · {region} storefront")
                for item in entries:
                    with st.container():
                        artwork, details = st.columns([1, 6])
                        if item["image"]:
                            artwork.image(item["image"], width=76)
                        details.markdown(
                            f"<div class='chart-item'><span class='rank'>#{item['rank']:02d}</span>&nbsp;&nbsp; "
                            f"<span class='item-title'>{escape(item['title'])}</span><br>"
                            f"<span class='item-meta'>{escape(item['artist'])}</span></div>",
                            unsafe_allow_html=True,
                        )
                        if item["link"]:
                            details.link_button("Open in iTunes", item["link"], type="tertiary")
        except requests.RequestException:
            st.error("Could not reach Apple’s chart feed. Try again in a moment or choose another storefront.")
        except (ValueError, KeyError, TypeError):
            st.error("Apple’s chart feed returned an unexpected response for this storefront.")

st.divider()
st.caption(f"Data from Apple iTunes RSS · Last updated {datetime.now(timezone.utc).strftime('%H:%M UTC')}")
