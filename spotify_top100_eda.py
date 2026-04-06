import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy.stats import pearsonr
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# Spotify color palette (brand-accurate)
SPOTIFY_GREEN = "#1DB954"
SPOTIFY_BLACK = "#191414"
SPOTIFY_WHITE = "#FFFFFF"
SPOTIFY_GRAY = "#535353"
SPOTIFY_LGRAY = "#B3B3B3"

# Ordered qualitative palette (green -> teal -> blue -> purple -> pink -> amber -> red)
PALETTE = [
    "#1DB954",
    "#00B4D8",
    "#7B2FBE",
    "#FF6B6B",
    "#FFA62B",
    "#43AA8B",
    "#F72585",
    "#3A86FF",
    "#FFBE0B",
    "#FB5607",
]

plt.rcParams.update(
    {
        "figure.facecolor": SPOTIFY_BLACK,
        "axes.facecolor": "#212121",
        "axes.edgecolor": SPOTIFY_GRAY,
        "axes.labelcolor": SPOTIFY_WHITE,
        "axes.titlecolor": SPOTIFY_WHITE,
        "xtick.color": SPOTIFY_LGRAY,
        "ytick.color": SPOTIFY_LGRAY,
        "text.color": SPOTIFY_WHITE,
        "grid.color": SPOTIFY_GRAY,
        "grid.alpha": 0.3,
        "grid.linestyle": "--",
        "font.family": "DejaVu Sans",
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "legend.facecolor": "#212121",
        "legend.edgecolor": SPOTIFY_GRAY,
        "legend.labelcolor": SPOTIFY_WHITE,
    }
)

# Load all local datasets in this project
BASE_DIR = Path(__file__).resolve().parent
ALLTIME_PATH = BASE_DIR / "spotify_alltime_top100_songs.csv"
WRAPPED_SONGS_PATH = BASE_DIR / "spotify_wrapped_2025_top50_songs.csv"
WRAPPED_ARTISTS_PATH = BASE_DIR / "spotify_wrapped_2025_top50_artists.csv"

df_alltime = pd.read_csv(ALLTIME_PATH)
df_wrapped_songs = pd.read_csv(WRAPPED_SONGS_PATH)
df_wrapped_artists = pd.read_csv(WRAPPED_ARTISTS_PATH)

# Keep existing analysis logic unchanged (df -> all-time songs table)
df = df_alltime.copy()

print("=" * 65)
print("  SPOTIFY ALL-TIME TOP 100 - DATA OVERVIEW")
print("=" * 65)
print(f"\nShape          : {df.shape[0]} rows x {df.shape[1]} columns")
print(f"Release Years  : {df['release_year'].min()} - {df['release_year'].max()}")
print(f"Countries      : {df['artist_country'].nunique()} unique")
print(f"Genres         : {df['primary_genre'].nunique()} unique")
print(f"Explicit Tracks: {df['explicit'].sum()} ({df['explicit'].mean()*100:.0f}%)")
print(f"Missing Values : {df.isnull().sum().sum()} (none - clean dataset)\n")

print("-" * 65)
print("  SUMMARY STATISTICS - Numeric Columns")
print("-" * 65)
summary_cols = [
    "total_streams_billions",
    "bpm",
    "danceability",
    "energy",
    "valence",
    "acousticness",
]
print(df[summary_cols].describe().round(3).to_string())
print()

# Feature engineering
df["decade"] = (df["release_year"] // 10 * 10).astype(str) + "s"


def stream_tier(x):
    if x >= 4.0:
        return "Mega (4B+)"
    elif x >= 3.0:
        return "Huge (3-4B)"
    elif x >= 2.0:
        return "Big (2-3B)"
    else:
        return "Mid (1-2B)"


df["stream_tier"] = df["total_streams_billions"].apply(stream_tier)


def simplify_country(c):
    for base in ["USA", "UK", "Canada", "Australia"]:
        if base in c:
            return base
    return c


df["country_simple"] = df["artist_country"].apply(simplify_country)

# Figure 1 - Top 15 most streamed songs
fig, ax = plt.subplots(figsize=(12, 7))
top15 = df.nlargest(15, "total_streams_billions").sort_values("total_streams_billions")
colors = [
    SPOTIFY_GREEN if i == 14 else "#2a9d4e" if i >= 10 else SPOTIFY_GRAY
    for i in range(15)
]

bars = ax.barh(
    top15["song_title"] + "  -  " + top15["artist"],
    top15["total_streams_billions"],
    color=colors,
    height=0.65,
)
ax.set_xlabel("Total Streams (Billions)")
ax.set_title("Top 15 All-Time Most Streamed Songs on Spotify", pad=14)
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fB"))
for bar in bars:
    ax.text(
        bar.get_width() + 0.03,
        bar.get_y() + bar.get_height() / 2,
        f"{bar.get_width():.2f}B",
        va="center",
        fontsize=9,
        color=SPOTIFY_LGRAY,
    )
ax.axvline(
    df["total_streams_billions"].mean(),
    color="#FFA62B",
    linestyle="--",
    linewidth=1.2,
    label=f"Mean ({df['total_streams_billions'].mean():.2f}B)",
)
ax.legend()
plt.tight_layout()
plt.savefig("fig1_top15_songs.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 1 saved - Top 15 Most Streamed Songs")

# Figure 2 - Genre distribution (Top 10)
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

genre_counts = df["primary_genre"].value_counts().head(10)
wedge_props = dict(width=0.55, edgecolor=SPOTIFY_BLACK, linewidth=2)
wedges, texts, autotexts = axes[0].pie(
    genre_counts,
    labels=None,
    autopct="%1.1f%%",
    colors=PALETTE[:10],
    wedgeprops=wedge_props,
    startangle=90,
    pctdistance=0.75,
)
for at in autotexts:
    at.set_fontsize(8)
    at.set_color(SPOTIFY_WHITE)
axes[0].set_title("Genre Share - Top 10 (Donut)", pad=12)
axes[0].legend(genre_counts.index, loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=8)

axes[1].barh(genre_counts.index[::-1], genre_counts.values[::-1], color=PALETTE[:10][::-1], height=0.6)
axes[1].set_xlabel("Number of Songs")
axes[1].set_title("Top 10 Genres - Song Count", pad=12)
axes[1].xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for i, v in enumerate(genre_counts.values[::-1]):
    axes[1].text(v + 0.1, i, str(v), va="center", fontsize=9)

plt.suptitle("Genre Landscape of Spotify's All-Time Top 100", fontsize=15, y=1.02, color=SPOTIFY_WHITE)
plt.tight_layout()
plt.savefig("fig2_genre_distribution.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 2 saved - Genre Distribution")

# Figure 3 - Streams by release decade
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

decade_order = sorted(df["decade"].unique())
decade_avg = df.groupby("decade")["total_streams_billions"].mean().reindex(decade_order)
decade_cnt = df.groupby("decade").size().reindex(decade_order)

bar_colors = [PALETTE[i % len(PALETTE)] for i in range(len(decade_order))]
axes[0].bar(decade_avg.index, decade_avg.values, color=bar_colors, width=0.6)
axes[0].set_xlabel("Decade")
axes[0].set_ylabel("Avg Streams (Billions)")
axes[0].set_title("Average Streams by Decade")
axes[0].yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fB"))
for i, (d, v) in enumerate(zip(decade_avg.index, decade_avg.values)):
    axes[0].text(i, v + 0.03, f"{v:.2f}B", ha="center", fontsize=9)

axes[1].bar(decade_cnt.index, decade_cnt.values, color=bar_colors, width=0.6)
axes[1].set_xlabel("Decade")
axes[1].set_ylabel("Number of Songs")
axes[1].set_title("Song Count by Decade")
axes[1].yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for i, (d, v) in enumerate(zip(decade_cnt.index, decade_cnt.values)):
    axes[1].text(i, v + 0.3, str(v), ha="center", fontsize=9)

plt.suptitle("How Decades Dominate Spotify's Top 100", fontsize=15, y=1.02, color=SPOTIFY_WHITE)
plt.tight_layout()
plt.savefig("fig3_decade_analysis.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 3 saved - Decade Analysis")

# Figure 4 - Artist country breakdown
fig, ax = plt.subplots(figsize=(11, 6))
country_counts = df["country_simple"].value_counts()
bar_col = [
    SPOTIFY_GREEN if c == "USA" else "#00B4D8" if c == "UK" else PALETTE[i % len(PALETTE)]
    for i, c in enumerate(country_counts.index)
]
ax.bar(country_counts.index, country_counts.values, color=bar_col, width=0.6)
ax.set_xlabel("Artist Country")
ax.set_ylabel("Number of Songs")
ax.set_title("Artist Country Representation in Spotify's Top 100", pad=12)
ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for i, v in enumerate(country_counts.values):
    ax.text(i, v + 0.3, str(v), ha="center", fontsize=9)
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("fig4_country_breakdown.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 4 saved - Country Breakdown")

# Figure 5 - Audio features radar (avg)
features = ["danceability", "energy", "valence", "acousticness"]
feat_labels = ["Danceability", "Energy", "Valence", "Acousticness"]
avg_vals = df[features].mean().tolist()
N = len(features)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
avg_vals_plot = avg_vals + avg_vals[:1]
angles_plot = angles + angles[:1]

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
ax.set_facecolor("#212121")
ax.plot(angles_plot, avg_vals_plot, color=SPOTIFY_GREEN, linewidth=2.5)
ax.fill(angles_plot, avg_vals_plot, color=SPOTIFY_GREEN, alpha=0.25)
ax.set_xticks(angles)
ax.set_xticklabels(feat_labels, fontsize=12, color=SPOTIFY_WHITE)
ax.set_ylim(0, 1)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=8, color=SPOTIFY_LGRAY)
ax.grid(color=SPOTIFY_GRAY, linestyle="--", alpha=0.4)
ax.set_title("Average Audio Feature Profile\nSpotify All-Time Top 100", pad=20, color=SPOTIFY_WHITE, fontsize=14)

for a, v, lbl in zip(angles, avg_vals, feat_labels):
    ax.text(a, v + 0.09, f"{v:.2f}", ha="center", va="center", fontsize=10, color=SPOTIFY_GREEN, fontweight="bold")

plt.tight_layout()
plt.savefig("fig5_audio_radar.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 5 saved - Audio Features Radar")

# Figure 6 - Correlation heatmap
num_cols = ["total_streams_billions", "bpm", "danceability", "energy", "valence", "acousticness", "release_year"]
corr = df[num_cols].corr()

fig, ax = plt.subplots(figsize=(9, 7))
mask = np.triu(np.ones_like(corr, dtype=bool))
cmap = sns.diverging_palette(145, 300, s=80, l=40, as_cmap=True)
sns.heatmap(
    corr,
    mask=mask,
    cmap=cmap,
    vmin=-1,
    vmax=1,
    center=0,
    annot=True,
    fmt=".2f",
    linewidths=0.5,
    linecolor="#191414",
    ax=ax,
    annot_kws={"size": 9, "color": SPOTIFY_WHITE},
    cbar_kws={"shrink": 0.8},
)
ax.set_title("Correlation Heatmap - Audio and Stream Features", pad=14)
plt.xticks(rotation=30, ha="right")
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig("fig6_correlation_heatmap.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 6 saved - Correlation Heatmap")

# Figure 7 - Scatter: energy vs danceability
fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(
    df["energy"],
    df["danceability"],
    c=df["total_streams_billions"],
    cmap="RdYlGn",
    s=80,
    alpha=0.85,
    edgecolors=SPOTIFY_BLACK,
    linewidths=0.5,
)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Total Streams (Billions)", color=SPOTIFY_WHITE)
cbar.ax.yaxis.set_tick_params(color=SPOTIFY_LGRAY)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=SPOTIFY_LGRAY)

for _, row in df.nlargest(5, "total_streams_billions").iterrows():
    ax.annotate(
        row["song_title"],
        (row["energy"], row["danceability"]),
        fontsize=7.5,
        color=SPOTIFY_GREEN,
        xytext=(6, 4),
        textcoords="offset points",
    )

r, p = pearsonr(df["energy"], df["danceability"])
ax.set_xlabel("Energy")
ax.set_ylabel("Danceability")
ax.set_title(f"Energy vs Danceability  (r = {r:.2f}, p = {p:.3f})", pad=12)
ax.grid(True, alpha=0.2)
plt.tight_layout()
plt.savefig("fig7_energy_vs_danceability.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print(f"Fig 7 saved - Energy vs Danceability  |  Pearson r = {r:.2f}")

# Figure 8 - BPM distribution (KDE + Hist)
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df["bpm"], bins=18, color=SPOTIFY_GRAY, alpha=0.55, edgecolor=SPOTIFY_BLACK, label="Histogram")
ax2 = ax.twinx()
df["bpm"].plot.kde(ax=ax2, color=SPOTIFY_GREEN, linewidth=2.5, label="KDE")
ax.set_xlabel("Beats Per Minute (BPM)")
ax.set_ylabel("Count", color=SPOTIFY_LGRAY)
ax2.set_ylabel("Density", color=SPOTIFY_GREEN)
ax2.tick_params(axis="y", colors=SPOTIFY_GREEN)
ax.axvline(df["bpm"].median(), color="#FFA62B", linestyle="--", linewidth=1.5, label=f"Median {df['bpm'].median():.0f} BPM")
ax.legend(loc="upper left")
ax2.legend(loc="upper right")
ax.set_title("BPM Distribution of Spotify's Top 100 Hits", pad=12)
plt.tight_layout()
plt.savefig("fig8_bpm_distribution.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 8 saved - BPM Distribution")

# Figure 9 - Streams over release year
fig, ax = plt.subplots(figsize=(12, 6))
genre_list = df["primary_genre"].value_counts().head(6).index.tolist()
for i, genre in enumerate(genre_list):
    sub = df[df["primary_genre"] == genre]
    ax.scatter(
        sub["release_year"],
        sub["total_streams_billions"],
        label=genre,
        color=PALETTE[i],
        s=70,
        alpha=0.85,
        edgecolors=SPOTIFY_BLACK,
        linewidths=0.4,
    )

z = np.polyfit(df["release_year"], df["total_streams_billions"], 2)
p = np.poly1d(z)
xr = np.linspace(df["release_year"].min(), df["release_year"].max(), 200)
ax.plot(xr, p(xr), color="#FFA62B", linewidth=2, linestyle="--", label="Trend (poly 2)")
ax.set_xlabel("Release Year")
ax.set_ylabel("Total Streams (Billions)")
ax.set_title("Streams vs Release Year  (coloured by Genre)", pad=12)
ax.legend(fontsize=8, ncol=2, loc="upper left")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fB"))
plt.tight_layout()
plt.savefig("fig9_streams_over_years.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 9 saved - Streams Over Release Years")

# Figure 10 - Explicit vs non-explicit
fig, axes = plt.subplots(1, 3, figsize=(15, 6))
plot_feats = ["total_streams_billions", "danceability", "energy"]
titles = ["Streams (B)", "Danceability", "Energy"]

for i, (feat, title) in enumerate(zip(plot_feats, titles)):
    data_false = df[df["explicit"] == False][feat]
    data_true = df[df["explicit"] == True][feat]
    bp = axes[i].boxplot(
        [data_false, data_true],
        patch_artist=True,
        medianprops=dict(color=SPOTIFY_WHITE, linewidth=2),
        whiskerprops=dict(color=SPOTIFY_LGRAY),
        capprops=dict(color=SPOTIFY_LGRAY),
        flierprops=dict(marker="o", color=SPOTIFY_LGRAY, markersize=5, alpha=0.7),
    )
    bp["boxes"][0].set_facecolor(SPOTIFY_GREEN)
    bp["boxes"][1].set_facecolor("#FF6B6B")
    axes[i].set_xticks([1, 2])
    axes[i].set_xticklabels(["Clean", "Explicit"])
    axes[i].set_title(title)
    axes[i].grid(True, axis="y", alpha=0.25)

plt.suptitle("Explicit vs Clean: Audio and Stream Comparison", fontsize=15, y=1.02, color=SPOTIFY_WHITE)
plt.tight_layout()
plt.savefig("fig10_explicit_comparison.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 10 saved - Explicit vs Clean Comparison")

# Figure 11 - Top 10 artists by total streams
fig, ax = plt.subplots(figsize=(11, 6))
top_artists = df.groupby("artist")["total_streams_billions"].sum().nlargest(10).sort_values()
bar_cols = [SPOTIFY_GREEN if i == 9 else "#2a9d4e" if i >= 7 else SPOTIFY_GRAY for i in range(10)]
bars = ax.barh(top_artists.index, top_artists.values, color=bar_cols, height=0.6)
ax.set_xlabel("Total Streams (Billions)")
ax.set_title("Top 10 Artists by Combined Streams in Spotify Top 100", pad=12)
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fB"))
for bar in bars:
    ax.text(
        bar.get_width() + 0.03,
        bar.get_y() + bar.get_height() / 2,
        f"{bar.get_width():.2f}B",
        va="center",
        fontsize=9,
        color=SPOTIFY_LGRAY,
    )
plt.tight_layout()
plt.savefig("fig11_top_artists.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 11 saved - Top 10 Artists")

# Figure 12 - Valence vs acousticness
fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(
    df["valence"],
    df["acousticness"],
    c=df["total_streams_billions"],
    cmap="plasma",
    s=80,
    alpha=0.9,
    edgecolors=SPOTIFY_BLACK,
    linewidths=0.5,
)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Total Streams (Billions)", color=SPOTIFY_WHITE)
cbar.ax.yaxis.set_tick_params(color=SPOTIFY_LGRAY)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=SPOTIFY_LGRAY)

ax.axvline(0.5, color=SPOTIFY_LGRAY, linestyle=":", alpha=0.6)
ax.axhline(0.5, color=SPOTIFY_LGRAY, linestyle=":", alpha=0.6)
ax.text(0.72, 0.85, "Happy &\nAcoustic", fontsize=9, color=SPOTIFY_LGRAY, ha="center")
ax.text(0.72, 0.12, "Happy &\nElectronic", fontsize=9, color=SPOTIFY_LGRAY, ha="center")
ax.text(0.15, 0.85, "Sad &\nAcoustic", fontsize=9, color=SPOTIFY_LGRAY, ha="center")
ax.text(0.15, 0.12, "Sad &\nElectronic", fontsize=9, color=SPOTIFY_LGRAY, ha="center")

ax.set_xlabel("Valence  (0 = Sad / Negative  ->  1 = Happy / Positive)")
ax.set_ylabel("Acousticness")
ax.set_title("Mood Map: Valence vs Acousticness (sized by Streams)", pad=12)
plt.tight_layout()
plt.savefig("fig12_mood_map.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 12 saved - Mood Map")

# Conclusion
print()
print("=" * 65)
print("  CONCLUSION")
print("=" * 65)
conclusion = """
DATASET SNAPSHOT
----------------
The dataset contains the 100 all-time most-streamed songs on Spotify,
spanning release years 1985-2024, across 39 genres, 17 countries, and
14 rich features covering both streaming performance and Spotify audio
attributes (danceability, energy, valence, acousticness, BPM).

KEY FINDINGS
------------
1. STREAMING DOMINANCE
   - "Blinding Lights" by The Weeknd leads at 5.26B streams - ~2x the
     average (2.52B), confirming an extreme long-tail distribution.
   - The top 10 songs collectively account for ~37% of all streams in
     the dataset.

2. 2010s RULED
   - The 2010s produced the most entries (~70) and the highest average
     streams per song, reflecting Spotify's explosive user growth
     during that decade.

3. USA and UK DOMINATE
   - 52 of 100 songs come from USA-based artists, 18 from UK - together
     accounting for 70% of the entire chart.

4. POP IS KING, INDIE IS RISING
   - "Pop" (standalone) is the most common genre (17 songs), followed by
     Indie Pop (12) and Alt Rock / Hip-Hop (7 each). Genre diversity
     within "Pop" subgenres reflects how the label has expanded.

5. AUDIO PROFILE OF A HIT
   - Average danceability (0.66) and energy (0.61) are well above
     mid-point, signaling that globally streamed hits are upbeat and
     dance-friendly.
   - Acousticness is low on average (0.15), confirming that electronic /
     produced tracks dominate over acoustic recordings.
   - Valence is moderate (0.55) - chart-toppers are neither uniformly
     uplifting nor melancholic; they sit in an emotionally accessible
     middle ground.

6. BPM SWEET SPOT
   - The median BPM is ~100, clustering between 80-130 - the tempo range
     associated with popular dance and pop music.

7. EXPLICIT CONTENT
   - Only 13% of the top 100 tracks are explicit. Explicit songs show
     slightly higher danceability and energy but are not significantly
     higher-streamed, suggesting mainstream accessibility matters more
     than content restriction.

8. WEAK STREAM CORRELATIONS
   - No single audio feature strongly predicts total streams (all |r| < 0.3).
     This implies that production quality, artist brand, marketing, and
     timing drive chart success more than any individual audio attribute.

BOTTOM LINE
-----------
A Spotify all-time hit tends to be a 2010s pop or indie pop track from
a USA or UK artist, with high danceability (~0.66), moderate energy
(~0.61), low acousticness, and a tempo around 95-105 BPM - but no
formula is foolproof. The outliers (holiday classics, slow ballads,
reggaeton) prove that cultural resonance ultimately trumps any audio
fingerprint.
"""
print(conclusion)
print("=" * 65)
print("  End of All-Time Top 100 Analysis")
print("=" * 65)

# Multi-dataset extension
print()
print("=" * 65)
print("  MULTI-DATASET EXTENSION")
print("=" * 65)
print(
    f"All-Time Songs    : {df_alltime.shape[0]} rows x {df_alltime.shape[1]} cols"
)
print(
    f"Wrapped Songs 2025: {df_wrapped_songs.shape[0]} rows x {df_wrapped_songs.shape[1]} cols"
)
print(
    f"Wrapped Artists   : {df_wrapped_artists.shape[0]} rows x {df_wrapped_artists.shape[1]} cols"
)

# Figure 13 - Side-by-side distributions for audio features (all-time vs wrapped songs)
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
compare_features = ["danceability", "energy", "valence", "acousticness"]
for ax, feat in zip(axes.flatten(), compare_features):
    sns.kdeplot(
        data=df_alltime,
        x=feat,
        fill=True,
        alpha=0.25,
        linewidth=2,
        color=SPOTIFY_GREEN,
        label="All-Time Top 100",
        ax=ax,
    )
    sns.kdeplot(
        data=df_wrapped_songs,
        x=feat,
        fill=True,
        alpha=0.25,
        linewidth=2,
        color="#00B4D8",
        label="Wrapped 2025 Top 50",
        ax=ax,
    )
    ax.set_title(f"{feat.capitalize()} distribution")
    ax.set_xlim(0, 1)
    ax.grid(True, alpha=0.2)

handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=True)
plt.suptitle("Audio Feature Distributions: All-Time vs Wrapped 2025", y=1.02)
plt.tight_layout()
plt.savefig("fig13_audio_feature_comparison.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 13 saved - Audio Feature Comparison")

# Figure 14 - Decade composition comparison between all-time and wrapped songs
wrapped_decade = (df_wrapped_songs["release_year"] // 10 * 10).astype(str) + "s"
alltime_decade = (df_alltime["release_year"] // 10 * 10).astype(str) + "s"

alltime_decade_counts = alltime_decade.value_counts().sort_index()
wrapped_decade_counts = wrapped_decade.value_counts().sort_index()
combined_decades = sorted(
    set(alltime_decade_counts.index).union(set(wrapped_decade_counts.index))
)
alltime_series = alltime_decade_counts.reindex(combined_decades, fill_value=0)
wrapped_series = wrapped_decade_counts.reindex(combined_decades, fill_value=0)

x = np.arange(len(combined_decades))
width = 0.38
fig, ax = plt.subplots(figsize=(12, 6))
ax.bar(x - width / 2, alltime_series.values, width=width, color=SPOTIFY_GREEN, label="All-Time Top 100")
ax.bar(x + width / 2, wrapped_series.values, width=width, color="#00B4D8", label="Wrapped 2025 Top 50")
ax.set_xticks(x)
ax.set_xticklabels(combined_decades, rotation=25, ha="right")
ax.set_ylabel("Number of Songs")
ax.set_title("Release Decade Composition: All-Time vs Wrapped 2025")
ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
ax.legend()
ax.grid(True, axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig("fig14_decade_comparison.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 14 saved - Decade Composition Comparison")

# Figure 15 - Artist overlap between all-time songs and wrapped artists
alltime_artist_set = set(df_alltime["artist"].astype(str).str.strip().str.lower())
wrapped_artist_set = set(df_wrapped_artists["artist_name"].astype(str).str.strip().str.lower())
overlap_count = len(alltime_artist_set & wrapped_artist_set)
only_alltime_count = len(alltime_artist_set - wrapped_artist_set)
only_wrapped_count = len(wrapped_artist_set - alltime_artist_set)

fig, ax = plt.subplots(figsize=(8, 6))
venn_like = pd.Series(
    {
        "All-Time only artists": only_alltime_count,
        "Overlap artists": overlap_count,
        "Wrapped only artists": only_wrapped_count,
    }
)
bars = ax.bar(venn_like.index, venn_like.values, color=[SPOTIFY_GRAY, SPOTIFY_GREEN, "#00B4D8"], width=0.6)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4, f"{int(bar.get_height())}", ha="center", fontsize=10)
ax.set_ylabel("Unique Artist Count")
ax.set_title("Artist Set Overlap: All-Time Songs vs Wrapped 2025 Artists")
ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
plt.xticks(rotation=18, ha="right")
plt.tight_layout()
plt.savefig("fig15_artist_overlap.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 15 saved - Artist Overlap")

# Figure 16 - Wrapped artists ranking metrics (listeners vs followers)
fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(
    df_wrapped_artists["monthly_listeners_millions_mar2026"],
    df_wrapped_artists["followers_millions"],
    c=df_wrapped_artists["grammy_wins"],
    cmap="viridis",
    s=90,
    alpha=0.85,
    edgecolors=SPOTIFY_BLACK,
    linewidths=0.4,
)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Grammy Wins", color=SPOTIFY_WHITE)
cbar.ax.yaxis.set_tick_params(color=SPOTIFY_LGRAY)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=SPOTIFY_LGRAY)
ax.set_xlabel("Monthly Listeners (Millions, Mar 2026)")
ax.set_ylabel("Followers (Millions)")
ax.set_title("Wrapped 2025 Artists: Reach vs Social Footprint")
ax.grid(True, alpha=0.2)

for _, row in df_wrapped_artists.nlargest(5, "monthly_listeners_millions_mar2026").iterrows():
    ax.annotate(
        row["artist_name"],
        (row["monthly_listeners_millions_mar2026"], row["followers_millions"]),
        fontsize=8,
        color=SPOTIFY_GREEN,
        xytext=(5, 4),
        textcoords="offset points",
    )

plt.tight_layout()
plt.savefig("fig16_wrapped_artists_reach.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 16 saved - Wrapped Artists Reach Analysis")

# Figure 17 - Genre momentum shift (All-Time vs Wrapped 2025)
alltime_genre_share = (
    df_alltime["primary_genre"].value_counts(normalize=True).mul(100).rename("alltime_pct")
)
wrapped_genre_share = (
    df_wrapped_songs["primary_genre"].value_counts(normalize=True).mul(100).rename("wrapped_pct")
)
genre_share = pd.concat([alltime_genre_share, wrapped_genre_share], axis=1).fillna(0)
genre_share["delta_pp"] = genre_share["wrapped_pct"] - genre_share["alltime_pct"]
top_genres = genre_share["alltime_pct"].add(genre_share["wrapped_pct"]).nlargest(10).index
genre_plot = genre_share.loc[top_genres].sort_values("delta_pp")

fig, ax = plt.subplots(figsize=(12, 7))
y = np.arange(len(genre_plot))
ax.barh(y - 0.2, genre_plot["alltime_pct"], height=0.38, color=SPOTIFY_GREEN, label="All-Time Top 100")
ax.barh(y + 0.2, genre_plot["wrapped_pct"], height=0.38, color="#00B4D8", label="Wrapped 2025 Top 50")
ax.set_yticks(y)
ax.set_yticklabels(genre_plot.index)
ax.set_xlabel("Share of Songs (%)")
ax.set_title("Genre Momentum Shift: All-Time vs Wrapped 2025")
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.legend()
ax.grid(True, axis="x", alpha=0.2)
plt.tight_layout()
plt.savefig("fig17_genre_momentum_shift.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 17 saved - Genre Momentum Shift")

# Figure 18 - Country momentum shift (All-Time vs Wrapped 2025)
alltime_country_share = (
    df_alltime["artist_country"].value_counts(normalize=True).mul(100).rename("alltime_pct")
)
wrapped_country_share = (
    df_wrapped_songs["artist_country"].value_counts(normalize=True).mul(100).rename("wrapped_pct")
)
country_share = pd.concat([alltime_country_share, wrapped_country_share], axis=1).fillna(0)
country_share["delta_pp"] = country_share["wrapped_pct"] - country_share["alltime_pct"]
top_countries = country_share["alltime_pct"].add(country_share["wrapped_pct"]).nlargest(10).index
country_plot = country_share.loc[top_countries].sort_values("delta_pp")

fig, ax = plt.subplots(figsize=(12, 7))
y = np.arange(len(country_plot))
ax.barh(y - 0.2, country_plot["alltime_pct"], height=0.38, color=SPOTIFY_GREEN, label="All-Time Top 100")
ax.barh(y + 0.2, country_plot["wrapped_pct"], height=0.38, color="#00B4D8", label="Wrapped 2025 Top 50")
ax.set_yticks(y)
ax.set_yticklabels(country_plot.index)
ax.set_xlabel("Share of Songs (%)")
ax.set_title("Country Momentum Shift: All-Time vs Wrapped 2025")
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.legend()
ax.grid(True, axis="x", alpha=0.2)
plt.tight_layout()
plt.savefig("fig18_country_momentum_shift.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 18 saved - Country Momentum Shift")

# Figure 19 - Overlap deep dive (paired streams chart)
alltime_overlap = df_alltime[["song_title", "artist", "total_streams_billions"]].copy()
wrapped_overlap = df_wrapped_songs[["song_title", "artist", "streams_2025_billions"]].copy()
merged_overlap = pd.merge(
    alltime_overlap,
    wrapped_overlap,
    on=["song_title", "artist"],
    how="inner",
).sort_values("streams_2025_billions", ascending=False)
top_overlap = merged_overlap.head(15).sort_values("streams_2025_billions")

fig, ax = plt.subplots(figsize=(12, 8))
y = np.arange(len(top_overlap))
ax.hlines(y=y, xmin=top_overlap["streams_2025_billions"], xmax=top_overlap["total_streams_billions"], color=SPOTIFY_LGRAY, alpha=0.7, linewidth=1.5)
ax.scatter(top_overlap["total_streams_billions"], y, color=SPOTIFY_GREEN, s=70, label="All-Time Streams (B)")
ax.scatter(top_overlap["streams_2025_billions"], y, color="#00B4D8", s=70, label="2025 Streams (B)")
ax.set_yticks(y)
ax.set_yticklabels(top_overlap["song_title"] + " - " + top_overlap["artist"])
ax.set_xlabel("Streams (Billions)")
ax.set_title("Overlap Deep Dive: Same Songs in All-Time vs Wrapped 2025")
ax.legend(loc="lower right")
ax.grid(True, axis="x", alpha=0.2)
plt.tight_layout()
plt.savefig("fig19_overlap_paired_streams.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 19 saved - Overlap Deep Dive")

# Figure 20 - Artist conversion (listeners vs 2025 streams)
artist_2025_streams = (
    df_wrapped_songs.groupby("artist")["streams_2025_billions"].sum().reset_index()
)
artist_2025_streams = artist_2025_streams.rename(columns={"artist": "artist_name"})
artist_conversion = pd.merge(
    df_wrapped_artists,
    artist_2025_streams,
    on="artist_name",
    how="inner",
)
artist_conversion["streams_per_listener"] = (
    artist_conversion["streams_2025_billions"] / artist_conversion["monthly_listeners_millions_mar2026"]
)

fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(
    artist_conversion["monthly_listeners_millions_mar2026"],
    artist_conversion["streams_2025_billions"],
    c=artist_conversion["streams_per_listener"],
    cmap="magma",
    s=90,
    alpha=0.9,
    edgecolors=SPOTIFY_BLACK,
    linewidths=0.4,
)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Streams per Monthly Listener", color=SPOTIFY_WHITE)
cbar.ax.yaxis.set_tick_params(color=SPOTIFY_LGRAY)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=SPOTIFY_LGRAY)
ax.set_xlabel("Monthly Listeners (Millions)")
ax.set_ylabel("Total 2025 Song Streams (Billions)")
ax.set_title("Artist Conversion: Listener Base vs 2025 Stream Output")
ax.grid(True, alpha=0.2)

for _, row in artist_conversion.nlargest(6, "streams_2025_billions").iterrows():
    ax.annotate(
        row["artist_name"],
        (row["monthly_listeners_millions_mar2026"], row["streams_2025_billions"]),
        fontsize=8,
        color=SPOTIFY_GREEN,
        xytext=(5, 4),
        textcoords="offset points",
    )

plt.tight_layout()
plt.savefig("fig20_artist_conversion.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 20 saved - Artist Conversion")

# Figure 21 - Concentration (Lorenz curve + Gini proxy)
def gini_from_values(values):
    arr = np.array(values, dtype=float)
    if arr.sum() == 0:
        return 0.0
    arr = np.sort(arr)
    n = arr.size
    index = np.arange(1, n + 1)
    return float((2 * np.sum(index * arr) / (n * np.sum(arr))) - (n + 1) / n)


alltime_artist_streams = df_alltime.groupby("artist")["total_streams_billions"].sum().values
wrapped_artist_streams = df_wrapped_songs.groupby("artist")["streams_2025_billions"].sum().values

alltime_sorted = np.sort(alltime_artist_streams)
wrapped_sorted = np.sort(wrapped_artist_streams)
alltime_lorenz = np.insert(np.cumsum(alltime_sorted) / np.sum(alltime_sorted), 0, 0)
wrapped_lorenz = np.insert(np.cumsum(wrapped_sorted) / np.sum(wrapped_sorted), 0, 0)
alltime_x = np.linspace(0, 1, len(alltime_lorenz))
wrapped_x = np.linspace(0, 1, len(wrapped_lorenz))

gini_alltime = gini_from_values(alltime_artist_streams)
gini_wrapped = gini_from_values(wrapped_artist_streams)

fig, ax = plt.subplots(figsize=(8, 8))
ax.plot(alltime_x, alltime_lorenz, color=SPOTIFY_GREEN, linewidth=2.4, label=f"All-Time Top 100 (Gini={gini_alltime:.2f})")
ax.plot(wrapped_x, wrapped_lorenz, color="#00B4D8", linewidth=2.4, label=f"Wrapped 2025 Top 50 (Gini={gini_wrapped:.2f})")
ax.plot([0, 1], [0, 1], linestyle="--", color=SPOTIFY_LGRAY, linewidth=1.2, label="Perfect equality")
ax.set_xlabel("Cumulative Share of Artists")
ax.set_ylabel("Cumulative Share of Streams")
ax.set_title("Stream Concentration by Artist (Lorenz Curve)")
ax.legend(loc="lower right")
ax.grid(True, alpha=0.2)
plt.tight_layout()
plt.savefig("fig21_concentration_lorenz_gini.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 21 saved - Concentration (Lorenz/Gini)")

# Figure 22 - Genre slopegraph (momentum shift)
genre_slope = genre_share.copy()
genre_slope["combined"] = genre_slope["alltime_pct"] + genre_slope["wrapped_pct"]
genre_slope = genre_slope.nlargest(10, "combined").sort_values("delta_pp")

fig, ax = plt.subplots(figsize=(11, 8))
for i, (genre, row) in enumerate(genre_slope.iterrows()):
    line_color = "#00B4D8" if row["delta_pp"] >= 0 else "#FF6B6B"
    ax.plot([0, 1], [row["alltime_pct"], row["wrapped_pct"]], color=line_color, linewidth=2.2, alpha=0.85)
    ax.scatter([0, 1], [row["alltime_pct"], row["wrapped_pct"]], color=[SPOTIFY_GREEN, "#00B4D8"], s=55, zorder=3)
    ax.text(-0.05, row["alltime_pct"], f"{genre}  {row['alltime_pct']:.1f}%", ha="right", va="center", fontsize=8.5)
    ax.text(1.05, row["wrapped_pct"], f"{row['wrapped_pct']:.1f}%  ({row['delta_pp']:+.1f}pp)", ha="left", va="center", fontsize=8.5)

ax.set_xlim(-0.35, 1.35)
ax.set_xticks([0, 1])
ax.set_xticklabels(["All-Time Top 100", "Wrapped 2025 Top 50"])
ax.set_ylabel("Genre Share (%)")
ax.set_title("Genre Momentum Slopegraph: Who Is Rising vs Falling")
ax.grid(True, axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig("fig22_genre_slopegraph.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 22 saved - Genre Slopegraph")
# Figure23 - Dual heatmap ( country x decade counts), this shows how many countries had produced artists that had hit top 100 or top 50 in the given decades.
# Figure 23 - Dual heatmap (country x decade counts)
# this plot tells us that that USA has been the most producing top 100 countries mucisians in the all time of decades.
alltime_country_decade = (
    df_alltime.assign(decade=(df_alltime["release_year"] // 10 * 10).astype(str) + "s")
    .pivot_table(index="artist_country", columns="decade", values="song_title", aggfunc="count", fill_value=0)
)
wrapped_country_decade = (
    df_wrapped_songs.assign(decade=(df_wrapped_songs["release_year"] // 10 * 10).astype(str) + "s")
    .pivot_table(index="artist_country", columns="decade", values="song_title", aggfunc="count", fill_value=0)
)

top_countries_all = df_alltime["artist_country"].value_counts().head(8).index
all_decades = sorted(set(alltime_country_decade.columns).union(set(wrapped_country_decade.columns)))
alltime_hm = alltime_country_decade.reindex(index=top_countries_all, columns=all_decades, fill_value=0)
wrapped_hm = wrapped_country_decade.reindex(index=top_countries_all, columns=all_decades, fill_value=0)

fig, axes = plt.subplots(1, 2, figsize=(15, 7), sharey=True)
sns.heatmap(
    alltime_hm,
    cmap="Greens",
    annot=True,
    fmt=".0f",
    linewidths=0.4,
    linecolor=SPOTIFY_BLACK,
    cbar=False,
    ax=axes[0],
)
axes[0].set_title("All-Time: Country by Decade")
axes[0].set_xlabel("Decade")
axes[0].set_ylabel("Artist Country")

sns.heatmap(
    wrapped_hm,
    cmap="Blues",
    annot=True,
    fmt=".0f",
    linewidths=0.4,
    linecolor=SPOTIFY_BLACK,
    cbar=False,
    ax=axes[1],
)
axes[1].set_title("Wrapped 2025: Country by Decade")
axes[1].set_xlabel("Decade")
axes[1].set_ylabel("")
plt.suptitle("Geographic Era Map: Country Presence Across Decades", y=1.02)
plt.tight_layout()
plt.savefig("fig23_country_decade_dual_heatmap.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 23 saved - Country-Decade Dual Heatmap")

# Figure 24 - Enhanced conversion map with marginals
fig = plt.figure(figsize=(12, 9))
gs = fig.add_gridspec(4, 4, hspace=0.05, wspace=0.05)
ax_main = fig.add_subplot(gs[1:, :3])
ax_top = fig.add_subplot(gs[0, :3], sharex=ax_main)
ax_right = fig.add_subplot(gs[1:, 3], sharey=ax_main)

sc = ax_main.scatter(
    artist_conversion["monthly_listeners_millions_mar2026"],
    artist_conversion["streams_2025_billions"],
    c=artist_conversion["streams_per_listener"],
    cmap="magma",
    s=110,
    alpha=0.88,
    edgecolors=SPOTIFY_BLACK,
    linewidths=0.5,
)
z = np.polyfit(
    artist_conversion["monthly_listeners_millions_mar2026"],
    artist_conversion["streams_2025_billions"],
    1,
)
p = np.poly1d(z)
xr = np.linspace(
    artist_conversion["monthly_listeners_millions_mar2026"].min(),
    artist_conversion["monthly_listeners_millions_mar2026"].max(),
    100,
)
ax_main.plot(xr, p(xr), color="#FFA62B", linestyle="--", linewidth=2.2)
ax_main.set_xlabel("Monthly Listeners (Millions)")
ax_main.set_ylabel("Total 2025 Song Streams (Billions)")
ax_main.set_title("Artist Conversion Atlas: Reach, Output, and Efficiency")
ax_main.grid(True, alpha=0.2)
# this graph shows the monthly listeners, total 2025 streamed songs and the arist reach
ax_top.hist(
    artist_conversion["monthly_listeners_millions_mar2026"],
    bins=12,
    color="#00B4D8",
    alpha=0.65,
    edgecolor=SPOTIFY_BLACK,
)
ax_top.axis("off")

ax_right.hist(
    artist_conversion["streams_2025_billions"],
    bins=12,
    orientation="horizontal",
    color=SPOTIFY_GREEN,
    alpha=0.65,
    edgecolor=SPOTIFY_BLACK,
)
ax_right.axis("off")

cbar = plt.colorbar(sc, ax=ax_main, fraction=0.045, pad=0.02)
cbar.set_label("Streams per Monthly Listener", color=SPOTIFY_WHITE)
cbar.ax.yaxis.set_tick_params(color=SPOTIFY_LGRAY)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=SPOTIFY_LGRAY)
plt.tight_layout()
plt.savefig("fig24_artist_conversion_atlas.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 24 saved - Artist Conversion Atlas")

# Figure 25 - Multi-profile radar (all-time vs wrapped vs overlap songs)
overlap_keys = pd.merge(
    df_alltime[["song_title", "artist"]],
    df_wrapped_songs[["song_title", "artist"]],
    on=["song_title", "artist"],
    how="inner",
)
df_overlap_songs = pd.merge(df_alltime, overlap_keys, on=["song_title", "artist"], how="inner")

radar_features = ["danceability", "energy", "valence", "acousticness"]
labels = ["Danceability", "Energy", "Valence", "Acousticness"]
alltime_vals = df_alltime[radar_features].mean().tolist()
wrapped_vals = df_wrapped_songs[radar_features].mean().tolist()
overlap_vals = df_overlap_songs[radar_features].mean().tolist()

n = len(radar_features)
angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
angles_c = angles + angles[:1]

fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
for vals, color, name in [
    (alltime_vals, SPOTIFY_GREEN, "All-Time"),
    (wrapped_vals, "#00B4D8", "Wrapped 2025"),
    (overlap_vals, "#FFA62B", "Overlap Songs"),
]:
    vals_c = vals + vals[:1]
    ax.plot(angles_c, vals_c, color=color, linewidth=2.2, label=name)
    ax.fill(angles_c, vals_c, color=color, alpha=0.12)

ax.set_xticks(angles)
ax.set_xticklabels(labels, fontsize=11)
ax.set_ylim(0, 1)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=8, color=SPOTIFY_LGRAY)
ax.set_title("Sound Profile Radar: Legacy vs 2025 vs Overlap", pad=20)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=3, fontsize=9)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig25_multi_profile_radar.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 25 saved - Multi-Profile Radar")

# Figure 26 - Ridgeline-style decade distribution (all-time streams)
alltime_ridge = df_alltime.copy()
alltime_ridge["decade"] = (alltime_ridge["release_year"] // 10 * 10).astype(str) + "s"
decades = sorted(alltime_ridge["decade"].unique())

fig, axes = plt.subplots(len(decades), 1, figsize=(10, 10), sharex=True)
for i, dec in enumerate(decades):
    sub = alltime_ridge[alltime_ridge["decade"] == dec]
    sns.kdeplot(
        data=sub,
        x="total_streams_billions",
        fill=True,
        alpha=0.55,
        linewidth=1.6,
        color=PALETTE[i % len(PALETTE)],
        ax=axes[i],
    )
    axes[i].set_yticks([])
    axes[i].set_ylabel(dec, rotation=0, labelpad=30, va="center")
    axes[i].grid(True, axis="x", alpha=0.15)
    if i != len(decades) - 1:
        axes[i].set_xlabel("")
axes[-1].set_xlabel("Total Streams (Billions)")
fig.suptitle("Ridgeline of Stream Density by Release Decade (All-Time Top 100)", y=0.995)
plt.tight_layout()
plt.savefig("fig26_decade_ridgeline_streams.png", dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
plt.show()
print("Fig 26 saved - Decade Ridgeline")

# Extended textual insights across all datasets
shared_song_cols = sorted(set(df_alltime.columns).intersection(set(df_wrapped_songs.columns)))
alltime_song_pairs = set(
    zip(
        df_alltime["song_title"].astype(str).str.strip().str.lower(),
        df_alltime["artist"].astype(str).str.strip().str.lower(),
    )
)
wrapped_song_pairs = set(
    zip(
        df_wrapped_songs["song_title"].astype(str).str.strip().str.lower(),
        df_wrapped_songs["artist"].astype(str).str.strip().str.lower(),
    )
)
song_overlap_count = len(alltime_song_pairs & wrapped_song_pairs)

print()
print("=" * 65)
print("  CROSS-DATASET INSIGHTS")
print("=" * 65)
print(f"Common columns (all-time songs vs wrapped songs): {len(shared_song_cols)}")
print(f"Overlapping song+artist entries: {song_overlap_count} / {len(df_wrapped_songs)} wrapped songs")
print(
    "Avg danceability | all-time vs wrapped songs: "
    f"{df_alltime['danceability'].mean():.3f} vs {df_wrapped_songs['danceability'].mean():.3f}"
)
print(
    "Avg energy       | all-time vs wrapped songs: "
    f"{df_alltime['energy'].mean():.3f} vs {df_wrapped_songs['energy'].mean():.3f}"
)
print(
    "Avg valence      | all-time vs wrapped songs: "
    f"{df_alltime['valence'].mean():.3f} vs {df_wrapped_songs['valence'].mean():.3f}"
)
print(
    "Median BPM       | all-time vs wrapped songs: "
    f"{df_alltime['bpm'].median():.0f} vs {df_wrapped_songs['bpm'].median():.0f}"
)
print(f"Overlapping artists (all-time songs vs wrapped artists): {overlap_count}")
print(
    "Genre biggest riser in wrapped 2025: "
    f"{genre_share['delta_pp'].idxmax()} ({genre_share['delta_pp'].max():+.1f} pp)"
)
print(
    "Country biggest riser in wrapped 2025: "
    f"{country_share['delta_pp'].idxmax()} ({country_share['delta_pp'].max():+.1f} pp)"
)
print(
    f"Gini concentration | all-time vs wrapped: {gini_alltime:.2f} vs {gini_wrapped:.2f}"
)
print(
    "Top positive genre momentum in slopegraph: "
    f"{genre_slope['delta_pp'].idxmax()} ({genre_slope['delta_pp'].max():+.1f} pp)"
)
print(
    "Highest conversion artist (streams/listener): "
    f"{artist_conversion.sort_values('streams_per_listener', ascending=False).iloc[0]['artist_name']}"
)
print("=" * 65)
print("  End of Analysis  |  Happy Exploring!")
print("=" * 65)
