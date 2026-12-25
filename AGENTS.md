# Friheim Assets — agent guide

This repository holds only assets **owned by the Friheim project**: branding
(e.g. `assets/banner.svg`), client configuration templates
(`client/data/clientinfo.xml`) and Friheim patches/overrides (`patches/`).
Friheim is a free, no-pay-to-win Ragnarok Online Renewal server family
(Pure/Swift/Storm; first server: Midgard Pure). The 1–5x / 6–20x / 50–100x figures are internal design bands: each server's exact rate is set by Friheim and fixed for everyone — players choose a server, never an XP rate.

**Language rule (Allan, 2026-12-25):** Friheim product and repos are
English-first; translations are generated later from the English source.
Conversation/memory with Allan stay pt-PT; do not write new product or
repo text in Portuguese.

## Hard boundary: no Gravity data

- Official kRO/iRO game data — `data.grf`, `rdata.grf`, any `*.grf`, `BGM/`,
  `game-data/`, extracted sprites/maps/tables — is player-supplied and must
  **never** be committed here (or in any Friheim repo). `.gitignore` blocks
  these paths; do not weaken it, and do not force-add around it.
- If an asset is derived from official data (recoloured sprite, edited
  official table, cropped official art), it does not belong here either.
  Friheim patches must be original content or small override instructions
  that apply on top of the player's own data.
- No secrets, credentials or personal data in templates. `clientinfo.xml`
  templates use placeholder/local addresses (e.g. `127.0.0.1`, port 6900,
  PACKETVER 20250402); real server addresses are set by the
  launcher/umbrella config, not baked into assets.

## Relation to other repos

- Version locking lives in the umbrella repo `admorelli/friheim`
  (`versions.lock.json`); this repo is pinned from there like every other
  component. Do not invent local version schemes that fight the lock.
- Client code/packaging → `friheim-client`; server → `friheim-server`;
  launcher/patcher → `friheim-launcher`; translation text →
  `friheim-translation` (translated strings are not "assets" here);
  GRF/SPR/ACT tooling → `friheim-tools`.
- An asset change that needs code to be consumed is two changes: asset here,
  consumer in its own repo, then a lock bump in the umbrella.

## Content rules instead of code layers

There is no code here, so the project-wide Presentation → BLL → DML layering
shows up as content discipline:

- **Presentation assets** (branding, UI art): original work, consistent
  naming, source files (SVG) preferred over baked rasters; export sizes the
  client/launcher actually use — no speculative variants (YAGNI).
- **Configuration templates** (clientinfo, patch definitions): declarative
  only. A template must never encode a business decision the server should
  make (prices, rates, limits, escrow) — the server is authoritative;
  templates only point the client at it.
- **Patches/overrides**: each patch documents what it changes, why, which
  client/data version it targets, and how it is applied/removed. Downloads
  and patch payloads are pinned by manifest + hash in the launcher flow;
  never reference an unpinned "latest" file.

Reuse over duplication: one canonical banner/logo source, referenced by the
umbrella/client/launcher, instead of near-identical copies drifting apart.
If two repos need the same asset, it lives here and they consume the pinned
version.

## Good practice

- Small, focused commits; describe the asset and its consumer in the message.
- Keep file names lowercase, descriptive, stable — renames break pinned
  manifests and launcher patches.
- Check licences/attribution for anything not made by the project; when in
  doubt, do not commit it.
- Before committing, list what you are about to add and confirm none of it
  is official game data, a secret, or a build artifact.

## Verification

There is no build. Verify by inspection and by the consumer:

```bash
git status --short          # nothing ignored-but-forced, no game data
ls -R assets client patches # structure matches README.md
```

Then confirm the consuming repo (umbrella README banner, client config,
launcher patch) still resolves the asset at the pinned version. Record
progress in the project `PROGRESS.md`/`TODO.md`; on long tasks report status
roughly every 5 minutes. Do not push unless explicitly asked.

## Future work: shared AI harness (APM) — not yet

Planned, not implemented: a shared AI-agent harness for all Friheim repos
via APM (Microsoft Agent Package Manager), proposed repo
`admorelli/friheim-harness` (`.apm/{skills,instructions,agents,prompts,hooks}/`,
`apm.yml` + `apm.lock.yaml` per repo, `apm install --frozen`). Until then
this `AGENTS.md` is the source of truth; do not create that repo or install
APM unless explicitly asked. Tracked in the umbrella `TODO.md`.
