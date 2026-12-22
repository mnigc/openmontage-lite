/**
 * Font loading for the compositions.
 *
 * Upstream OpenMontage bundles latin woff2 files (Space Grotesk,
 * Playfair Display; SIL OFL 1.1, licences kept in ../fonts) and
 * registers them with FontFace so renders need no network.
 *
 * This slim derivative ships source only — no binary font files — so
 * the loaders below return font-family stacks that prefer a locally
 * installed copy of each family and fall back to system fonts. To
 * restore the exact upstream rendering, download the woff2 files into
 * ../fonts (see the OFL licence texts there for the family names) and
 * re-register them with FontFace + delayRender as upstream does.
 */

export const loadSpaceGrotesk = (_weights: string[]) => ({
  fontFamily: "'Space Grotesk', 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif",
});

export const loadPlayfair = (_style: "normal" | "italic", _weights: string[]) => ({
  fontFamily: "'Playfair Display', Georgia, 'Songti SC', 'SimSun', serif",
});
