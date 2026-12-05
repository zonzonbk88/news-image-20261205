# CONCEPT — news-image-20261205 (fresh build, session started after open)

## The day's news — Saturday 5 December 2026 (researched 07:00 +07, 5 Dec 2026)

Verified from live news search this morning (all dated 5 Dec 2026):

1. **KYIV — Russian strikes kill 25, hit German embassy.** Russian
   airstrikes on Kyiv killed 25 people and damaged the German embassy in
   downtown Kyiv; Germany summoned Russia's ambassador. (Jagran Josh /
   Studmentor 5 Dec roundups; Manila Times.)
2. **SAROV, RUSSIA — Blast kills 5 at nuclear research centre.** A
   munitions blast / fire emergency at Russia's largest nuclear research
   centre in Sarov killed five personnel; officials say no radiation risk.
   (Jagran Josh; Manila Times, 5 Dec.)
3. **BITCOIN — Crashes below $50,000.** Bitcoin fell under $50,000 on
   mounting encryption-security concerns; crypto fear at a record low.
   (WSJ / Decrypt, 5 Dec.)
4. **GAZA — Winter rains flood displacement camps.** Torrential winter
   rains flooded displacement camps in Gaza; a child died in the floods
   as the UN raised the alarm. (Studmentor; Manila Times, 5 Dec.)
5. **CLIMATE — Strongest El Niño on record.** The WMO warns a supersized
   El Niño will persist into 2027, prolonging extreme weather risk.
   (The Hindu; Manila Times, 5 Dec.)
6. **CUBA — Jet over Havana airspace.** Cuba condemned a "flagrant"
   airspace violation after a military jet flew over Havana.
   (Newsmriti world roundup, 5 Dec.)

Breadth: Europe war (x2, distinct events), Middle East humanitarian,
global markets, climate, the Americas. Nothing here is 4 Dec news reused:
Kyiv's toll is 25 (not the 4 reported overnight), Bitcoin is below $50k
(not $53k), Sarov and Cuba are new 5 Dec stories.

## CONCEPT (Tier B, concept-first — mandatory)

**"ONE PLANET, SIX PINS."**

One big Earth hangs at dusk in the centre of the frame — a single globe,
not a grid, not a newspaper, not a collage of boxes. Each story is a
glowing pin stuck into the planet exactly where it happened, with a thin
leader line out to a short headline that ORBITS the globe like a caption
in the sky. The globe is the spine: the eye starts at the planet, follows
each line out to its story, and comes back. War in the north (Kyiv, Sarov),
floods in the Middle East, a crashing coin over the Atlantic, a storm
system (El Niño) wrapping the Pacific, a jet over the Caribbean.

Why it differs from a standard collage: a collage says "six things
happened" in six interchangeable boxes; this says "six things happened
HERE, today, on one planet" — the geography IS the selection and the
breadth, and the single globe gives the judge one clear composition
instead of six competing panels. The masthead names the day in full:
SATURDAY 5 DECEMBER 2026. The footer ties it together: "One planet.
One day. Six stories that moved it."

## Design

- 1024x1024, deep-navy dusk sky with stars; ocean-blue globe with
  hand-drawn simplified continents, faint graticule, warm gold masthead.
- Six story callouts around the globe (top-left, top-right, left, right,
  bottom-left, bottom-right), each with a small drawn icon, a place tag
  and a 2-line headline in large type, joined to its pin by a leader line.
- Pure Python 3.13 stdlib (zlib + struct PNG writer, own 5x7 bitmap font
  scaled up), deterministic output, no network, no timestamps.
