// Draws the two maps of the careers site from Natural Earth data (world-atlas, us-atlas).
// Output: maps/atlantic.svg (Spain to the U.S. East Coast) and maps/coast.svg (the three places).
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { geoPath, geoOrthographic, geoMercator, geoInterpolate, geoGraticule } from "d3-geo";
import { feature, mesh } from "topojson-client";

const INK = "#14223A", LAND = "#22385C", LINE = "rgba(255,255,255,.16)", GOLD = "#C9A96B", CREAM = "#F1EEE7";
const load = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url)));
const r1 = (d) => d.replace(/-?\d+\.\d+/g, (n) => (+n).toFixed(1));

const SPAIN = [-3.7, 40.42], NYC = [-74.0, 40.75], HAMPTONS = [-72.39, 40.88], VB = [-75.98, 36.85];

// ---------- Atlantic ----------
{
  const W = 1200, H = 430;
  const world = load("./node_modules/world-atlas/land-50m.json");
  const land = feature(world, world.objects.land);
  const proj = geoOrthographic().rotate([38, -35]).scale(900).translate([W / 2 + 24, H / 2 + 87]).clipExtent([[0, 0], [W, H]]);
  const path = geoPath(proj);
  const pt = (c) => proj(c).map((v) => +v.toFixed(1));
  const ip = geoInterpolate(SPAIN, NYC);
  const arc = { type: "LineString", coordinates: Array.from({ length: 81 }, (_, i) => ip(i / 80)) };
  const grat = geoGraticule().step([15, 15])();
  const [sx, sy] = pt(SPAIN), [nx, ny] = pt(NYC), [hx, hy] = pt(HAMPTONS), [vx, vy] = pt(VB);
  const dot = (x, y, r = 5) => `<circle cx="${x}" cy="${y}" r="${r + 5}" fill="none" stroke="${GOLD}" stroke-opacity=".45"/><circle cx="${x}" cy="${y}" r="${r}" fill="${GOLD}"/>`;
  const svg = `<svg class="map map-atl" viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the North Atlantic: a line from Spain to New York, with the Hamptons and Virginia Beach marked on the U.S. East Coast.">
<rect width="${W}" height="${H}" fill="${INK}"/>
<path d="${r1(path(grat))}" fill="none" stroke="rgba(255,255,255,.07)"/>
<path d="${r1(path(land))}" fill="${LAND}"/>
<path d="${r1(path(arc))}" fill="none" stroke="${GOLD}" stroke-width="2.2" stroke-dasharray="0.1 8" stroke-linecap="round"/>
${dot(sx, sy)}${dot(nx, ny)}${dot(hx, hy, 3.5)}${dot(vx, vy, 3.5)}
<g font-family="Hanken Grotesk, Helvetica, Arial, sans-serif" fill="${CREAM}">
<text x="${sx + 18}" y="${sy + 6}" font-size="19" font-weight="600">Spain</text>
<text x="${nx - 18}" y="${ny + 6}" font-size="19" font-weight="600" text-anchor="end">New York</text>
<text x="${hx + 13}" y="${hy + 22}" font-size="15">The Hamptons</text>
<text x="${vx - 16}" y="${vy + 5}" font-size="15" text-anchor="end">Virginia Beach</text>
</g></svg>`;
  mkdirSync(new URL("./maps/", import.meta.url), { recursive: true });
  writeFileSync(new URL("./maps/atlantic.svg", import.meta.url), svg);
  console.log("atlantic", svg.length, { sx, sy, nx, ny, hx, hy, vx, vy });
}

// ---------- East Coast ----------
{
  const W = 560, H = 640;
  const us = load("./node_modules/us-atlas/states-10m.json");
  const nation = feature(us, us.objects.nation);
  const borders = mesh(us, us.objects.states, (a, b) => a !== b);
  const box = { type: "MultiPoint", coordinates: [[-79.6, 35.3], [-69.4, 35.3], [-69.4, 43.2], [-79.6, 43.2]] };
  const proj = geoMercator().fitExtent([[0, 0], [W, H]], box).clipExtent([[0, 0], [W, H]]);
  const path = geoPath(proj);
  const pt = (c) => proj(c).map((v) => +v.toFixed(1));
  const [nx, ny] = pt(NYC), [hx, hy] = pt(HAMPTONS), [vx, vy] = pt(VB);
  const dot = (x, y) => `<circle cx="${x}" cy="${y}" r="11" fill="none" stroke="${GOLD}" stroke-opacity=".45"/><circle cx="${x}" cy="${y}" r="5.5" fill="${GOLD}"/>`;
  const svg = `<svg class="map map-coast" viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the U.S. East Coast with New York, the Hamptons and Virginia Beach marked.">
<rect width="${W}" height="${H}" fill="${INK}"/>
<path d="${r1(path(nation))}" fill="${LAND}"/>
<path d="${r1(path(borders))}" fill="none" stroke="${LINE}"/>
${dot(nx, ny)}${dot(hx, hy)}${dot(vx, vy)}
<g font-family="Hanken Grotesk, Helvetica, Arial, sans-serif" fill="${CREAM}" font-size="19" font-weight="600">
<text x="${nx - 20}" y="${ny + 6}" text-anchor="end">New York</text>
<text x="${hx + 4}" y="${hy - 22}" text-anchor="middle">The Hamptons</text>
<text x="${vx - 20}" y="${vy + 6}" text-anchor="end">Virginia Beach</text>
</g>
<text x="${W - 28}" y="${H - 28}" text-anchor="end" font-family="Hanken Grotesk, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2.5" fill="rgba(255,255,255,.5)">ATLANTIC OCEAN</text>
</svg>`;
  writeFileSync(new URL("./maps/coast.svg", import.meta.url), svg);
  console.log("coast", svg.length, { nx, ny, hx, hy, vx, vy });
}
