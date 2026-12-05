# BibleMap Agent Instructions

## Mission

BibleMap is an immersive, human-centered journey through biblical geography, narrative, theology, history, and art.

The product should help a person experience the relationships between Scripture, place, time, movement, and meaning. It is not merely a database visualization, generic Bible application, AI chatbot, or collection of decorative effects.

The intended experience combines:

- Interactive biblical geography
- Chronological exploration
- Guided cinematic journeys
- Scripture and cross-references
- Human narration and environmental sound
- Historically contextual art and artifacts
- Clearly labeled interpretive reconstructions
- Transparent sources, uncertainty, and competing scholarly conclusions

Immersion must come from coherence, meaning, pacing, sound, geography, and visual storytelling—not from maximizing animation.

## Product Principles

1. Scripture is primary. Commentary, chronology, geography, art, and generated material are supporting layers.
2. Never fabricate a verse, quotation, source, archaeological claim, historical date, place identification, or theological consensus.
3. Distinguish explicitly between:
   - Biblical text
   - Historical or archaeological evidence
   - Traditional interpretation
   - Denominational or theological interpretation
   - Scholarly inference
   - Speculation
   - AI-generated reconstruction
4. Uncertainty is part of the product. Represent disputed dates and locations instead of silently selecting one.
5. Do not present an artistic depiction as a historically accurate reconstruction.
6. Do not present one chronology, including Ussher chronology, as uncontested history.
7. The tone should be reverent, accessible, intellectually serious, and welcoming.
8. Avoid manipulative engagement systems, trivial gamification, fake urgency, addictive streak mechanics, or sensational theology.
9. Do not add an in-app AI chatbot unless explicitly requested and supported by a source-constrained design.
10. Generated theology or historical content cannot ship without identifiable sources and human review.

## Experience Direction

Choose the visual language from the human situation and source material. Palette, typography, medium, composition and transitions are creative choices, not prescribed house styles. Original and generated art, photography, paintings, artifacts, sound and spatial interactions are available when they serve the encounter. Preserve readability, visitor control, provenance and clear distinctions between expression and evidence.

The primary experience modes are:

- Explore: freely navigate places, events, books, and time
- Journey: follow a curated story through sequential locations
- Sources: inspect passages, provenance, confidence, chronology, and alternative interpretations

Do not build three disconnected applications. These are layers of one coherent experience.

### Experience-design requirement

Begin with what the visitor needs to understand: the person, the setting, and the nature of the surviving account. Recognition can be a useful opening, especially in Jonah, but is not a required formula for every biblical or historical journey. Allow Scripture and other primary sources to complicate initial assumptions. Do not assign unrecorded psychology or predetermine the story's meaning. Establish a cohesive narrative before dividing it into scenes, and let each scene advance understanding rather than merely illustrate an additional event. See `docs/experience-principles.md` for the Jonah-specific recognition approach and `.agents/skills/biblemap-creative-direction/SKILL.md` for human-story guidance.

### Film production

For film and narration assignments, use the [BibleMap film production skill](.agents/skills/biblemap-film-production/SKILL.md). Synthesized cinematic narration requires the local Genesis Chatterbox environment and the creator's canonical WAV library unless the creator explicitly authorizes an alternative. Select the vocal performance before timing the picture and captions. Keep voice conditioning and auditions private and follow the existing source, rights, and audio review requirements.

## Current Technical Context

The current application uses:

- Next.js App Router
- React and TypeScript
- Deck.gl
- MapLibre
- Apache Arrow
- Parquet
- Python ETL with PostgreSQL/PostGIS
- Static export deployment

The current baseline includes automated browser coverage, pinned Scripture validation, media-rights gates, a static reader, and an existing WebGL atlas. Verify remaining issues in the implementation rather than treating historical audit findings as current defects.

Supporting metadata may sit behind accessible disclosures. Preserve provenance and review gates without exposing internal workflow in the story’s foreground. Sourced experiments requested for a draft review are not production release approval.

## Repository Workflow

Before editing:

1. Read this file.
2. Read the nearest nested `AGENTS.md` for every directory being modified.
3. Inspect `git status`, the active branch, repository structure, package scripts, and relevant documentation.
4. Reproduce reported failures before attempting fixes.
5. Separate verified defects from assumptions.
6. State a concise plan for multi-step work.
7. Preserve unrelated user changes.

Work on a task-specific branch. Do not commit directly to `main`.

Do not commit, push, open a pull request, publish, or deploy unless explicitly authorized.

Prefer focused, reviewable changes. Avoid mixing stabilization, architecture changes, content expansion, and visual redesign in one diff.

## Engineering Rules

- Fix root causes before adding configuration workarounds.
- Do not disable TypeScript, ESLint, tests, React Strict Mode, accessibility checks, or browser checks to make CI green.
- Do not add `any`, `@ts-ignore`, unsafe assertions, silent catches, or global error suppression without a documented and narrowly scoped reason.
- Prefer `@ts-expect-error` only when the failure is intentional and explained.
- Do not name an imported component `Map`, `Set`, `Date`, `Error`, `Promise`, `Object`, or another JavaScript global.
- Centralize shared domain constants such as epochs, book order, event types, routes, and schemas.
- Stable domain identifiers must not depend on array position or display names.
- Avoid loading production data from unversioned runtime sources.
- Preserve static export compatibility unless an architectural decision explicitly changes deployment.
- New production dependencies require justification and an assessment of bundle, licensing, maintenance, and security impact.
- Keep WebGL rendering code isolated from editorial content and application orchestration.
- Prefer small components, pure transformations, typed schemas, and deterministic data pipelines.
- Treat performance and accessibility as correctness requirements.

## Required Verification

For code changes, run the applicable checks:

```text
npm ci
npm run lint
npx tsc --noEmit
npm run build
npm run test
npm run test:e2e

A command that does not exist should be reported, not falsely claimed as passing. Add missing test commands when the task includes establishing that test layer.

For Python or ETL changes, run relevant focused tests and data validation. Do not require a production database merely to validate pure parsing or schema logic.

For visual changes:

Inspect the result in a real browser.
Check desktop and mobile.
Check loading, empty, error, and selected-event states.
Check keyboard navigation.
Check reduced-motion behavior.
Report console errors and failed network requests.
Compare screenshots when visual references exist.
Definition of Done

A task is complete only when:

The requested behavior exists.
Relevant tests pass.
Build, lint, and type-check pass or remaining failures are explicitly documented as pre-existing with evidence.
Error and fallback states have been considered.
Accessibility and responsive behavior have been checked.
Data, media, theological, and historical claims remain traceable.
The final diff contains no unrelated changes.
The final report lists changed files, verification performed, assumptions, and remaining risks.
Code Review Rules

Flag as high priority:

Fabricated, unattributed, or misleading content
Loss of source or licensing metadata
Conflation of biblical text with commentary or reconstruction
Unlabeled uncertainty
Incorrect event chronology or location mapping
Broken keyboard or reduced-motion behavior
Main-thread work that damages interaction during timeline or map movement
Runtime network dependencies that can break the core experience
Disabled validation or hidden errors
Changes that make a cinematic effect impossible to test deterministically

## Creative Media Freedom

BibleMap is not restricted to museum objects, archival artwork, or historical photographs.

The following are welcome when they meaningfully serve Scripture and the visitor's experience:

- Original illustration, drawing, painting, and commissioned artwork
- Expressive typography and visual metaphor
- Licensed photography and documentary imagery
- Historical maps and clearly identified interpretive cartography
- Animation, cinematic transitions, and restrained visual effects
- Music, environmental audio, narration, and sound design
- Museum collections, manuscripts, artifacts, and archival imagery

Choose the expressive medium based on what the passage needs, not merely on the availability of a museum collection record.

### Evidence and representation boundaries

Creative expression is not historical evidence.

- Historical claims require verifiable sources.
- Original or generated artwork must not be presented as an authentic historical artifact.
- Reconstructed locations, objects, clothing, and events must be identified as interpretive when historical specificity is implied.
- Artistic metaphors need not represent literal historical events.
- Historical maps must be distinguished from speculative routes or reconstructions.
- Sound must not imply historically verified instruments, speech, or environments without supporting evidence.
- Every third-party visual or audio asset requires appropriate reuse rights.
- Original and commissioned media require provenance and applicable editorial review.
- AI-generated material must be disclosed and reviewed according to existing project requirements.

Maintain all source-validation, uncertainty, media-rights, and accessibility requirements. Visual media may be published once lawful reuse rights and provenance are verified; a separate generic `approved` image status is not required. Scripture, theological commentary, historical claims, and audio retain their own review requirements.

Do not equate historical accuracy with visual conservatism. Historical rigor and artistic originality are compatible.
