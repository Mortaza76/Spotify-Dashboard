const visuals = [
  { file: "fig1_top15_songs.png", title: "Top 15 Most Streamed Songs", desc: "Highest all-time tracks by total Spotify streams.", tags: ["All-Time", "Ranking"], analysis: ["The head of distribution is steep, indicating winner-takes-most behavior in global catalog consumption.", "Use this chart to prioritize reliability checks for top-ranked rows because outliers strongly influence means and trendlines.", "For downstream modeling, apply robust scaling/log transforms on stream metrics to reduce long-tail skew impact."] },
  { file: "fig2_genre_distribution.png", title: "Genre Distribution", desc: "Donut + bar breakdown of top genres.", tags: ["All-Time", "Genre"], analysis: ["Genre mass is concentrated in a few categories, while the tail is fragmented across many low-frequency labels.", "This suggests label normalization matters: subtle taxonomy differences can change genre shares significantly.", "A controlled genre dictionary would improve comparability across future datasets and time windows."] },
  { file: "fig3_decade_analysis.png", title: "Decade Analysis", desc: "Average streams and count by release decade.", tags: ["All-Time", "Time"], analysis: ["The 2010s dominate both volume and average streams, showing platform-era amplification effects.", "Decade-level aggregation separates supply effects (count) from performance effects (average streams).", "For fair benchmarking, compare songs within release cohorts to avoid era-based survivorship bias."] },
  { file: "fig4_country_breakdown.png", title: "Country Representation", desc: "Artist country composition in top 100 songs.", tags: ["All-Time", "Geography"], analysis: ["Country representation is uneven, with a few markets supplying most entries.", "This can bias feature interpretations if country-specific production styles are correlated with audio metrics.", "Segmenting by geography in later analyses can reduce confounding and improve interpretability."] },
  { file: "fig5_audio_radar.png", title: "Audio Feature Radar", desc: "Average profile of danceability, energy, valence, acousticness.", tags: ["All-Time", "Audio"], analysis: ["The centroid profile indicates upbeat, dance-oriented tracks with comparatively lower acousticness.", "Radar averages provide directional signal but can hide multimodal behavior across genres.", "Pair this view with distribution charts when making engineering decisions on feature thresholds."] },
  { file: "fig6_correlation_heatmap.png", title: "Correlation Heatmap", desc: "Feature relationships across streams and audio metrics.", tags: ["All-Time", "Audio"], analysis: ["No single feature shows a dominant linear relationship with total streams, indicating multifactor outcomes.", "Correlation structure is useful for redundancy checks before feature selection pipelines.", "Given weak stream correlations, include interaction terms or non-linear models in predictive workflows."] },
  { file: "fig7_energy_vs_danceability.png", title: "Energy vs Danceability", desc: "Scatter plot with stream intensity and Pearson correlation.", tags: ["All-Time", "Audio"], analysis: ["Energy and danceability move together modestly, but high-stream songs still appear across the plane.", "The dispersion implies performance is not explained by this bivariate pair alone.", "Use this as a QA plot for outlier detection and cluster sanity checks in audio-feature space."] },
  { file: "fig8_bpm_distribution.png", title: "BPM Distribution", desc: "Histogram + KDE of song tempo.", tags: ["All-Time", "Audio"], analysis: ["Tempo mass clusters around a central range, consistent with mainstream pop/dance production norms.", "The shape supports binning BPM into practical tiers for feature engineering.", "Median markers are useful for tracking drift if future yearly snapshots are appended."] },
  { file: "fig9_streams_over_years.png", title: "Streams Over Release Years", desc: "Scatter with trendline and top genres.", tags: ["All-Time", "Time"], analysis: ["Recent decades contribute many high-stream observations, reflecting platform growth and recency effects.", "Polynomial trend helps summarize macro direction, but local genre pockets remain heterogeneous.", "Use year-normalized residuals when comparing songs from different eras."] },
  { file: "fig10_explicit_comparison.png", title: "Explicit vs Clean", desc: "Feature/stream differences for explicit and clean songs.", tags: ["All-Time", "Behavior"], analysis: ["Distribution overlap is substantial, suggesting explicitness alone is not a strong performance discriminator.", "Class imbalance (few explicit tracks) should be considered before inferential testing.", "If modeling explicitness impact, apply bootstrap or stratified methods for stable uncertainty estimates."] },
  { file: "fig11_top_artists.png", title: "Top Artists by Streams", desc: "Combined stream totals for top contributing artists.", tags: ["All-Time", "Artist"], analysis: ["Artist contribution is concentrated among a limited set of names, indicating portfolio concentration risk.", "This chart supports Pareto-style prioritization for artist-level operational insights.", "Monitor concentration drift over time to understand whether the catalog is diversifying."] },
  { file: "fig12_mood_map.png", title: "Mood Map", desc: "Valence vs acousticness map colored by stream performance.", tags: ["All-Time", "Audio"], analysis: ["High-stream songs occupy multiple mood quadrants, which reinforces that emotional profile is not one-dimensional.", "Quadrant partitions help produce interpretable audience-segment hypotheses.", "The map is useful for taxonomy enrichment and recommendation-surface exploration."] },
  { file: "fig13_audio_feature_comparison.png", title: "Audio Feature Comparison", desc: "Distribution shift: all-time vs wrapped 2025 songs.", tags: ["Cross-Dataset", "Audio"], analysis: ["Wrapped 2025 distributions show noticeable shifts versus all-time baselines, especially in valence/danceability.", "Comparing full densities avoids over-reliance on means that can hide tail behavior.", "Treat this as a drift monitor: schema-stable metrics can be tracked release-over-release."] },
  { file: "fig14_decade_comparison.png", title: "Decade Composition Comparison", desc: "Era composition of all-time vs wrapped tracks.", tags: ["Cross-Dataset", "Time"], analysis: ["Wrapped data skews to newer decades, while all-time preserves legacy representation.", "This difference is expected and should be normalized in any cross-table performance benchmark.", "Constructing decade weights can align cohorts for apples-to-apples comparison."] },
  { file: "fig15_artist_overlap.png", title: "Artist Overlap", desc: "Unique and overlapping artists across datasets.", tags: ["Cross-Dataset", "Artist"], analysis: ["Overlap size quantifies continuity between historical dominance and current-cycle visibility.", "The non-overlap segments reveal emerging artists and legacy-only names as separate populations.", "Use overlap membership as a feature for lifecycle and retention analyses."] },
  { file: "fig16_wrapped_artists_reach.png", title: "Wrapped Artist Reach", desc: "Listeners vs followers, colored by Grammy wins.", tags: ["Wrapped", "Artist"], analysis: ["Listener and follower metrics are related but not equivalent, indicating distinct audience dynamics.", "Award count color-coding shows prestige is not a strict proxy for platform-scale reach.", "Use this for segmentation: high-listener/low-follower artists may be algorithmically amplified."] },
  { file: "fig17_genre_momentum_shift.png", title: "Genre Momentum Shift", desc: "Genre share deltas between legacy and current cycle.", tags: ["Cross-Dataset", "Momentum"], analysis: ["Delta bars isolate momentum directly, making rise/fall patterns operationally clear.", "Positive shifts indicate genres over-indexing in current-cycle consumption.", "This is suitable for editorial or campaign allocation decisions by genre."] },
  { file: "fig18_country_momentum_shift.png", title: "Country Momentum Shift", desc: "Country-level share shifts for 2025.", tags: ["Cross-Dataset", "Momentum"], analysis: ["Country deltas expose market acceleration and deceleration relative to all-time baseline.", "Large positive movement can signal stronger release pipelines or distribution reach in that market.", "Track these deltas longitudinally to detect strategic regional inflection points."] },
  { file: "fig19_overlap_paired_streams.png", title: "Overlap Paired Streams", desc: "Matched songs: all-time vs 2025 stream magnitudes.", tags: ["Cross-Dataset", "Momentum"], analysis: ["Paired lines compare persistent catalog strength against current-year velocity for the same songs.", "Distance between paired points approximates recency lift vs legacy accumulation.", "This enables evergreen-vs-trending classification without model complexity."] },
  { file: "fig20_artist_conversion.png", title: "Artist Conversion", desc: "Listener base vs generated 2025 stream output.", tags: ["Wrapped", "Artist"], analysis: ["Artists with similar listener bases can produce different stream outputs, showing conversion heterogeneity.", "Color by streams-per-listener surfaces efficiency outliers for deeper investigation.", "Useful for benchmarking fanbase monetization/engagement effectiveness."] },
  { file: "fig21_concentration_lorenz_gini.png", title: "Lorenz + Gini Concentration", desc: "Inequality curves of stream concentration by artist.", tags: ["Cross-Dataset", "Distribution"], analysis: ["Lorenz curves quantify how much stream volume is captured by top artist fractions.", "Gini comparison indicates wrapped period is slightly more concentrated than all-time.", "This metric is robust for executive reporting on catalog concentration risk."] },
  { file: "fig22_genre_slopegraph.png", title: "Genre Slopegraph", desc: "Before/after slope view of genre share changes.", tags: ["Advanced", "Momentum"], analysis: ["Slope direction encodes movement while slope magnitude encodes intensity of change.", "This chart is ideal for communicating rank reshuffling across periods in a compact form.", "Outlier slopes should be traced to taxonomy drift or true consumer preference shifts."] },
  { file: "fig23_country_decade_dual_heatmap.png", title: "Country-Decade Heatmaps", desc: "Dual heatmap comparing geographic era patterns.", tags: ["Advanced", "Geography"], analysis: ["Heatmap intensity reveals joint structure between geography and release era.", "Side-by-side matrices show whether current cycles preserve or break historical country-era patterns.", "This is strong for multivariate QA before building geo-temporal models."] },
  { file: "fig24_artist_conversion_atlas.png", title: "Artist Conversion Atlas", desc: "Scatter + marginal distributions + trendline.", tags: ["Advanced", "Artist"], analysis: ["Main scatter captures relationship, marginals show univariate distributions, and trendline gives global tendency.", "Deviation from the line highlights overperforming and underperforming conversion profiles.", "A practical next step is residual ranking to prioritize artist-level deep dives."] },
  { file: "fig25_multi_profile_radar.png", title: "Multi-Profile Radar", desc: "Legacy, wrapped, and overlap sonic signatures.", tags: ["Advanced", "Audio"], analysis: ["Three-profile overlay makes sonic drift and convergence visually immediate.", "Overlap profile helps identify what characteristics persist across historical and current success.", "This can guide feature-weight initialization for similarity/recommendation experiments."] },
  { file: "fig26_decade_ridgeline_streams.png", title: "Decade Ridgeline", desc: "Ridgeline-like stream density by decade.", tags: ["Advanced", "Time"], analysis: ["Ridgelines emphasize distribution shape per decade rather than only central tendency.", "Comparing peaks and spread highlights decade-specific performance variability.", "This is useful for validating era-normalization choices in analytical pipelines."] }
];

const chipsContainer = document.getElementById("chips");
const grid = document.getElementById("galleryGrid");
const modal = document.getElementById("imageModal");
const modalImg = document.getElementById("modalImg");
const modalTitle = document.getElementById("modalTitle");
const modalDesc = document.getElementById("modalDesc");
const modalAnalysis = document.getElementById("modalAnalysis");
const modalClose = document.getElementById("modalClose");

const allTags = ["All", ...new Set(visuals.flatMap((v) => v.tags))];
let activeTag = "All";

function renderChips() {
  chipsContainer.innerHTML = "";
  allTags.forEach((tag) => {
    const btn = document.createElement("button");
    btn.className = `chip ${tag === activeTag ? "active" : ""}`;
    btn.textContent = tag;
    btn.addEventListener("click", () => {
      activeTag = tag;
      renderChips();
      renderGrid();
    });
    chipsContainer.appendChild(btn);
  });
}

function openModal(item) {
  modalImg.src = item.file;
  modalTitle.textContent = item.title;
  modalDesc.textContent = item.desc;
  modalAnalysis.innerHTML = "";
  (item.analysis || ["This visual summarizes distribution and comparative signal for the selected metric."]).forEach((line) => {
    const li = document.createElement("li");
    li.textContent = line;
    modalAnalysis.appendChild(li);
  });
  modal.classList.remove("hidden");
  modal.setAttribute("aria-hidden", "false");
}

function closeModal() {
  modal.classList.add("hidden");
  modal.setAttribute("aria-hidden", "true");
}

function renderGrid() {
  const filtered = activeTag === "All" ? visuals : visuals.filter((v) => v.tags.includes(activeTag));
  grid.innerHTML = "";
  filtered.forEach((item) => {
    const card = document.createElement("article");
    card.className = "card";

    const img = document.createElement("img");
    img.className = "thumb";
    img.src = item.file;
    img.alt = item.title;
    img.loading = "lazy";

    const body = document.createElement("div");
    body.className = "card-body";

    const title = document.createElement("h3");
    title.className = "card-title";
    title.textContent = item.title;

    const desc = document.createElement("p");
    desc.className = "card-desc";
    desc.textContent = item.desc;

    const tagRow = document.createElement("div");
    tagRow.className = "tag-row";
    item.tags.forEach((tag) => {
      const t = document.createElement("span");
      t.className = "tag";
      t.textContent = tag;
      tagRow.appendChild(t);
    });

    body.appendChild(title);
    body.appendChild(desc);
    body.appendChild(tagRow);
    card.appendChild(img);
    card.appendChild(body);
    card.addEventListener("click", () => openModal(item));
    grid.appendChild(card);
  });
}

modalClose.addEventListener("click", closeModal);
modal.addEventListener("click", (e) => {
  if (e.target.dataset.close === "true") closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeModal();
});

renderChips();
renderGrid();
