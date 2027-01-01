---
name: polyframe-social
description: "Grow {BRAND}'s own Instagram ({IG_HANDLE}): plan a pillar-balanced posting calendar, write and check captions (hook above the '… more' fold, 3–5 hashtags, one CTA, no filler), turn a finished project into a showcase / breakdown / before-after post, and read the account's own numbers against its own median to see which pillar or hook is working. Use when the owner asks what to post, wants a caption, a content plan, a portfolio post from a client edit, a breakdown reel idea, or 'kaunsa post chala'. Not for client accounts' strategy unless he asks."
license: MIT + Commons Clause (upstream); adaptation for personal use
metadata:
  author: "adapted for {BRAND} from borghei/Claude-Skills (social-content, video-content-strategist, social-media-manager, case-study-writer)"
  version: "1.0-polyframe"
---

# polyframe-social

`scripts/ig.py`, stdlib only. Upstream was B2B-SaaS social across five networks.
This version is just Instagram, for an editor whose product is the edit itself.

## Commands

```powershell
ig.py caption "This 6-second shot took 40 layers of glass. …"   # or a file, or - for stdin
ig.py calendar --weeks 4 --days mon,wed,fri --out {ROOT}\polyframe-social\jan.csv
ig.py stats {ROOT}\polyframe-social\posts.csv --by pillar        # or --by hook / format
```

- **caption** FAILs over 2,200 chars, over 30 hashtags, or with a placeholder left
  in. It WARNs on filler openers ("hey guys", "new reel"), hashtags in the first
  line, a first line longer than the ~125 chars the feed shows, a missing CTA,
  and hype words.
- **calendar** spreads `assets/pillars.json` by weight over the run and avoids
  putting the same pillar twice in a row. Edit the weights there.
- **stats** reads a CSV you fill from Instagram Insights (template:
  `assets/stats.template.csv`) and compares each pillar/hook with **your own
  median**. It never compares against an industry benchmark. Saves + shares per
  view is the second column, because that is what pushes a reel's reach. It
  needs at least 5 posts, and it marks groups with n<3 as untrustworthy.

## Pillars (default mix, edit freely)

| Pillar | Weight | What it is |
|---|---|---|
| showcase | 3 | A finished edit, best 15–30 s, strongest frame first |
| breakdown | 2 | Before → after, or how one effect was built |
| tip | 2 | One lesson from `polyframe-edit/references/lessons.md`, carousel, saveable |
| process | 1 | Real session timelapse + the decision that mattered |
| result | 1 | Client result with numbers the client agreed to share |

## Hooks that fit an editor

Pulled from upstream's hook library and rewritten for edits. The **first frame**
does the hook's job as much as the first line does.

- **Cost hook:** "This 6-second shot took 40 layers." (real number from the project)
- **Before/after:** "Raw clip vs final. Same footage."
- **Mistake hook:** "The cut was on the beat. It still felt late. Here's why."
- **Contrarian:** "Stop adding motion blur to everything."
- **Specific result:** "3 reels, one debate society, 0 reused clips." (true, or don't post it)

## Rules

   ask the owner before posting their edits.
2. **Every number in a post traces to something real**: the project, the client's
   own figures (with permission), or the stats CSV. That's upstream's case-study
   rule, and it matches the owner's "invent no facts" rule.
3. Showcase reels follow the same delivery rules as client reels: safe zone,
   loudness, real musical ending. Render them through `polyframe-edit`.
4. Music on {IG_HANDLE} posts should be from Instagram's own library, or cleared.
   A label claim on the owner's own account costs reach.
5. Drafts go to the owner. Nothing gets posted or scheduled without his "post kar do".
