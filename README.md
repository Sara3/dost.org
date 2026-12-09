# Dost website

A portable redesign of the existing website. Open `index.html` in a browser to use it on your laptop. There is no installation or build step needed to view it. Images and styling are local. Internet is only needed for donations, original Medium reports, Partiful events, and contact messages.

## Add photos, videos and reports by year

Drop public media into `media/2025/`, `media/2026/`, or another four-digit year folder. Double-click **Update website.command** to resize photos, prepare videos and rebuild the website. For automatic updates while you add files, open **Watch media.command** and leave its Terminal window running. Then refresh the preview. Nothing is published automatically.

Original files stay untouched. Web copies, thumbnails and video posters are organized under `assets/media/YEAR/`, with a generated catalog in `content/media-generated.json`. The year appears beneath each gallery item and becomes available in the gallery's year selector. Optional `captions.json` files let you customize titles, descriptions, ordering and exclusions. Put a public `report.pdf` inside the year folder to add a downloadable report and update its archive status. See [the full media instructions](media/README.md).

The downloadable website includes optimized media and the updater, with empty year folders for future additions; it excludes original inbox files. Viewing remains installation-free. Updating media requires Python, Pillow and FFmpeg, all currently available on this laptop.

## Organization

- `index.html` — homepage, eight sections: what Dost does, a trust bar (the “penny in, penny out” goal, tax-exempt status, who coordinates in Afghanistan, how to verify), three reported distributions with field photographs, the 100% goal and how it works, how a gift reaches a family, the people responsible, independent records, and one ask. Edit `content/home.html`.
- `work.html` — Our work: the three areas of support, the photo gallery, and the need in two sourced figures. Edit `content/work.html`.
- `impact.html` — Impact: three headline figures, the six reported distributions, and the 2021 and 2022 field reports as posted. Edit `content/impact.html`.
- `accountability.html` — legal identity, links to the IRS’s own records, the 100% goal with a link to the 2025 report’s itemized costs, how support reaches a family, the standards Dost holds to, the people responsible, documents, and donor questions. Edit `content/accountability.html` and `content/org.json`.
- `about.html` — About: how Dost began, a 2018–2026 timeline, and the team. Edit `content/about.html`.
- `donate.html` — the embedded Givebutter form first, a panel on where a gift goes, what happens after giving, employer matching and the Ramadan gathering, and donor questions. Edit `content/donate.html`.
- `programs/` — one page per area of support (women’s education, food & basic needs, medical support), from `content/programs.json`.
- `reports/` — six distribution reports (2018–2022 and 2025) and an index that also accounts for 2023, 2024 and 2026 in one line each. From `content/reports.json`; a year with `"page": false` has no page of its own.
- `content/org.json` — legal name, EIN, status, the verification links, the “penny in, penny out” model, the standards and the “after you give” steps.
- `content/site.json` — shared content: trust bar, headline figures, completed distributions, timeline, the three “need” figures with their sources, the gift flow, more ways to give and donor questions.
- `content/media.json` — the gallery. New year-folder media is added automatically from `content/media-generated.json`; do not edit that generated file.
- `scripts/visuals.py` draws the money bars, timeline and gift flow.
- `assets/` — shared design and interactions; `assets/field/` holds the hero and field photographs; `assets/records/` holds the dated field posts for 2021 and 2022.
- `downloads/dost-report-archive.zip` — the six report summaries for offline reading. Unzip and open `START-HERE.html`.
- `api/` — original photographs that pages still use, and two portrait sources. Files that no page shows are not served.
- `scripts/build.py` — standard-library generator for the pages and archive.
- `_redirects` — sends the addresses of retired pages to their replacements.

After editing anything in `content/` or `scripts/build.py`, run `python3 scripts/build.py`. Shared CSS and JavaScript can be edited directly. Report pages support Print / Save as PDF.

To preview through a local web address, run `python3 -m http.server 4173 --bind 127.0.0.1`, then visit http://127.0.0.1:4173.

## Facts and sources

All annual numbers link to the source report. The legal identity (name, EIN 92-3493451, 501(c)(3) public-charity status, exemption effective April 4, 2023, Publication 78 listing) was read from the IRS Tax Exempt Organization Search and the determination letters the IRS publishes there on December 7, 2026; see “Trust review” below. Sara Daqiq and Shakiba Daqiq’s names and roles are retained from the repository. Gulafroz Dailey’s profile was removed at the owner’s request. Ahmad Zia Arman’s name and Country Coordinator role in Afghanistan were supplied by the owner, including responsibility for receiving donated funds, distribution and reporting back. Photographs are from the existing repository and are not assigned an unverified year.

The archive includes distribution reports for 2018, 2019, 2020, 2021, 2022 and 2025. Owner-supplied Facebook records dated May 28, 2021 and April 1, 2022 document assistance for 80 and 110 families respectively. The 2021 follow-up supersedes the earlier 60-family target as the reported outcome. The 2023 Zeffy page documents a project plan, not final distribution results. A retrospective 2024 update, supplied by Dost, records a private campaign funded directly by friends and family; no public annual report was published then. The 2026 update confirms funds were collected during Ramadan and distribution is in progress; a final distribution account is still to add. No missing annual totals or founding date has been invented; the EIN is the one on the IRS record. The owner confirmed support@dostforgood.org as the public contact address.

`content/reports.json` supports narrative sections, lists, budget tables, multiple source links and source screenshots, which are shown open. The 2021 and 2022 field posts are preserved unchanged in `assets/records/YEAR/` and included in the offline report archive. The 2018 screenshot was taken down in December 2026 because it showed a family at close range. The Afghan Girls Build entry stays in `content/programs.json` with `"page": false`, so it has no page of its own.

The old “since 2010” and “over 50,000 lives” claims were removed because they were not supported by the supplied reports. The site states 100% to families as Dost’s goal, under the name the Executive Director gave it in December 2026: “a penny in, a penny out.” Her 2025 letter to supporters says the organizer covered event costs as far as she could. The site says the organizers pay costs themselves wherever they can; it does not state 100% as a fact about any year, and it does not print her statement that most years reached 100%, because the published reports cannot show it (the 2019 report records fees). The 2025 split, in which about 86% went directly to families, stays in the 2025 report and is linked from the Accountability page and the donor questions. At the owner’s direction it is not shown anywhere else, and no card or headline carries a year’s dollar total. A raised-and-sent figure for each year would let the site state the record outright. Historical snapshots are not presented as live 2026 fundraising numbers. Current campaign totals and supporter counts are omitted at the owner’s request. Earlier financial details remain in their dated reports; the 2026 distribution account is still outstanding.

Original sources:
- https://sadaqiq0.medium.com/how-your-donation-made-a-big-difference-ee44fb5dec5d
- https://sadaqiq0.medium.com/eid-gift-2019-97668ddd575d
- https://sadaqiq0.medium.com/dear-friends-and-family-5a08e8f1f98f
- https://sadaqiq0.medium.com/eid-gift-2021-7f90825af13f
- https://sadaqiq0.medium.com/eid-gift-2025-5b5ec5480628
- https://www.zeffy.com/en-US/fundraising/0fe4cdad-3011-4ddf-8d08-f602f7d797f9 (2023 project plan)
- https://www.gofundme.com/f/aa42a-eid-gift (2020 campaign; no longer linked from the site, because the page shows donors’ names)
- https://advanceweb-1fe40.firebaseapp.com/ (Afghan Girls Build)
- https://www.facebook.com/people/Afghan-Girls-Build/100064091859169/
- https://givebutter.com/dost2026
- https://partiful.com/e/FpdCN9VsM3NM3NyAMmSJ (March 14, 2025; no longer linked from the site)
- https://partiful.com/e/56K53FUVIIo8VudnjrxN (March 14, 2026; no longer linked from the site)

## Before publishing

1. Confirm that EIN 92-3493451 and the legal name “Dost” on the IRS record are this organization’s, and that “California nonprofit corporation, incorporated April 4, 2023” is right. They now appear in the top bar, the trust bar, the footer, the donation page and `accountability.html`.
2. Confirm current team roles and photograph permissions, and decide whether a board or officers list should be published.
3. Supply the outcome of the 2023 appeal, figures for 2024 and the final 2026 distribution report. Set `"page": true` on a year in `content/reports.json` once it has a report worth a page.
4. The contact page and all footers link directly to `support@dostforgood.org`, using the owner’s existing catch-all routing. No test message has been sent; mail routing is managed outside this repository.
5. Confirm the preferred domain. Existing redirects refer to `wearedost.org`, while the requested domain is `dostforgood.org`; the donation campaign also links to the older domain. Do not change DNS or redirects until the intended hosting setup is confirmed.

Updating the repository does not itself confirm a production deployment. Preview locally and review the items above before publishing the site. The previous design remains available in Git history.

## Private records

Keep internal records outside the public website folder and outside Git. A useful laptop folder structure is `Dost Records / YEAR / Reports`, `Finance`, `Distribution`, `Photos`, and `Events`, with a separate `Governance` folder for organization documents. Only approved public summaries, photos, and redacted documents should be copied into the website. No donor lists or beneficiary case files are included here.

## Research-led content revision

The rationale, primary sources, comparison sites, and proposed donor testing tasks are in `docs/design-research.md`. This is desk research, not a completed study with Dost donors. The homepage copy now lives in `content/home.html`; edit it there and rebuild. The homepage leads with what Dost does, the 100% goal, its legal status and what gifts have delivered. Family-dinner details and the organizers’ personal schedules are not part of the public introduction. Community appeals are secondary to the organization’s work. No full-time staffing, unpaid-staff policy or unsupported scale is implied.

## Archive gallery

The gallery uses original local media, rounded frames and visible neighboring cards. Photographs are shown in their own colors; the earlier sepia tint was removed in December 2026. It supports arrows, direct thumbnail selection, keyboard navigation, and horizontal dragging/swiping on photos. Videos use native controls; moving to another item pauses playback. No automatic movement or playback is used, and reduced-motion preferences are respected.

The gallery is on the Our work page. Media years are awaiting owner confirmation, and an item without a year shows “Afghanistan” in place of a year. The files have no date metadata, and the selected photographs were not matched to the supplied public reports. Do not infer a recording year from a repository commit, upload date, or visual similarity. Set each verified `year` in `content/media.json`, then rebuild. The local video also needs an accurate transcript/captions before claiming full media accessibility.


## Country coordination and portrait

Ahmad Zia Arman is included in the team section with the responsibilities provided by the owner. The edited portrait is `assets/ahmad-zia-arman-headshot.png`; the original user-supplied image was not overwritten. The built-in image generator replaced the background and adjusted the lighting and framing. The exact prompt is recorded in `docs/ahmad-portrait-edit.txt`.

The hero is a food-distribution photograph, `assets/field/hero.jpg`, cropped from `api/content/images/2.jpg`. The two classroom photographs that were the hero and the first gallery image are no longer displayed or served, because the people in them can be recognised. The team presents Sara Daqiq, Shakiba Daqiq and Ahmad Zia Arman.


## Team biographies

`content/team.json` is the source for all three matching team cards, biography dialogs and standalone pages in `team/`. Clicking a card opens its biography; Escape or Close returns focus to the card. Normal profile-page links work without JavaScript and in the laptop download. Sara’s and Shakiba’s biographies were recovered from the original repository and edited for clarity; the original wording is preserved in `docs/original-team-biographies.txt`. Their public LinkedIn profiles are linked from the biographies. Ahmad’s profile uses the role and responsibilities supplied by the owner; additional career or education details have not been supplied.


## Donation widget

The dedicated donation page embeds Givebutter widget `L3xbQ8` once and loads the owner-supplied installation script only on that page. The account ID is a public widget identifier, not an API secret. Navigation and giving links lead to this local donation page; dated report sources continue to reference their original fundraising campaigns. A direct link to `https://givebutter.com/dostforgood` remains available if the embed cannot load.

Publish the campaign in Givebutter and enable the intended one-time/monthly frequencies before publishing this integration. Amounts, recurring settings, branding, optional tips and payment methods are controlled in Givebutter. The website does not create or charge a recurring plan. Givebutter must separately register `dostforgood.org` for embedded Apple Pay to appear. Its widget needs an internet connection; offline archives still work without it.


## Color theme

Since December 2026 the site uses deep blue on white, chosen at the owner’s direction to replace the earlier cream, rust and dark green. Blue is the color of the lapis lazuli mined in Afghanistan, and the hue most often rated trustworthy in website experiments; no light blue is used as a surface. The palette is the single `:root` block at the top of `assets/site.css`.

| Token | Value | Used for |
| --- | --- | --- |
| `--ink` | `#1a2a49` | Headings, body text, the top bar, the homepage hero and the closing band |
| `--muted` | `#394b6c` | Secondary text |
| `--brand`, `--brand-strong` | `#1f58a3`, `#184a8c` | Headline numbers, small labels, the Donate button and its hover |
| `--paper`, `--white` | `#ffffff` | Page and cards |
| `--tint`, `--band` | `#f5f6f8`, `#f0f2f5` | Neutral gray sections |
| `--line`, `--band-line` | `#d9dce1`, `#d5d9df` | Borders and dividers |
| `--on-dark-focus` | `#a9c4ec` | Keyboard focus ring on the dark bands |

Every text and background pair meets WCAG AA; the lowest is the brand blue on a gray band at 6.3 to 1. Field photographs carry no color filter.

## Trust review, December 2026

The owner’s rule: every section has to increase a visitor’s trust that Dost is a good and trustworthy organization, and anything that does not is removed. Each section was tested against five things a first-time donor needs to be able to check: that Dost legally exists, that the money goes where it says, that the work happened, that identifiable people are responsible, and that the site tells the truth about its limits.

| Change | Where | Basis |
| --- | --- | --- |
| Legal identity published: name, EIN, 501(c)(3) public charity, exemption effective April 4, 2023, Publication 78 listing, San Francisco | Top bar, home trust bar, footer, donation page, contact page, `accountability.html` | IRS Tax Exempt Organization Search record for EIN 92-3493451 and the determination letter dated February 2, 2024, both read on December 7, 2026 |
| “Don’t take our word for it”: links to the IRS search and the IRS-hosted determination letter | Home, Accountability | The same IRS pages |
| New Accountability page replaces “Ask us for the paperwork” | `accountability.html` | Existing report data; `content/org.json` |
| Homepage cut from twelve sections to eight and led by proof | `content/home.html` | Independent donor and design audits of the previous build |
| Hero photograph changed from a classroom to a food distribution; headline now “Help that reaches families in Afghanistan.” | Home | The reports document food, medical and school-cost support. The two classroom photographs show people who can be recognised and are no longer displayed anywhere on the site |
| Six reported distributions shown as proof cards, headed by families reached or the kind of support; 2022, 2021 and 2020 on the homepage | Home, Impact | `content/reports.json` |
| The 2021 and 2022 field posts shown open, as posted | Impact, 2021 and 2022 reports | Public Facebook posts by Sara Daqiq and Zia Arman, in `assets/records/` |
| “A penny in, a penny out”: 100% of what is raised is meant for families, stated as the goal | Home, Accountability, the donation page, the closing band and footer | The Executive Director’s direction, December 2026; her 2025 letter to supporters |
| The 2025 split is kept in the 2025 report and linked from the goal; it is not shown elsewhere | Accountability and donor questions link to the 2025 report | Owner’s direction, December 2026: the 2025 figures are not to be showcased, and 2026 is expected to be larger |
| Total since 2018: 257 families (tagged “Counted”) beside about 1,700 people (tagged “Estimated”), with a “How we count” note | Home (above the proof cards), Impact (`impact.html#count`) | Added up at build time from the `counted` field of the six reports in `content/reports.json`: 8 + 8 + 44 + 80 + 110 + 7. The 2019 figure is counted from the table in the original report (ten households listed, two not reached). The estimate is 257 × 7 = 1,799, rounded down; seven per household is the figure in the original 2020 report and the planning figure agreed by the humanitarian clusters in Afghanistan (Cash and Voucher Working Group guidance, October 2023). A family supported in two years counts twice, and the note says so. `scripts/test_site.py` fails if the published total stops matching the reports |
| Donation page: form first, a panel on where a gift goes, tax-deductibility sentence, what happens after giving | `content/donate.html` | Givebutter emails receipts automatically (givebutter.com help pages) |
| Get involved page retired; employer matching and the Ramadan gathering moved to the donation page | `donate.html#more-ways` | The 2025 letter to supporters |
| 2023, 2024 and 2026 no longer have pages of their own; each is accounted for in one line | `reports/index.html`, About timeline | No distribution report exists for those years yet |
| Afghan Girls Build page retired; the bootcamp is described as team background | Women’s education page, Shakiba Daqiq’s profile | It predates Dost and was not a Dost program |
| Internal notes removed: “year not yet confirmed”, “still to come”, “supplied by Dost”, “a note on the archive” and similar | Every page | Donor audit |
| Privacy page now covers the families Dost supports and how to have a photograph removed | `privacy.html` | The reports on this site leave out names and personal details; the wording describes this site’s own pages |
| Smallest text raised from 7–11 px to at least 12 px; body copy to 15–18 px | `assets/site.css` | Design audit |

Taken off the site in this review: the 2018 Facebook screenshot showing a family at close range (`assets/records/2018/`, deleted from the served files; the text record stays), the close-up video and two gallery photographs with recognisable people in the foreground, links to the two Partiful event pages and to the 2020 GoFundMe page (which shows donors’ names), the share buttons, the “need” figures from FEWS NET (out of date) and on literacy, the planned $107 figure from 2023, and the words “registered charity” (in California that means the Attorney General’s registry, which is unconfirmed). On December 9, 2026 every photograph and video that no page showed was taken out of the served files, so none can be opened by direct address.

### Portraits

Team portraits are optimized copies in `assets/team/`, about 60 KB each instead of 1–2 MB. To replace one, run:

```
python3 scripts/optimize_images.py portrait sara-daqiq ~/Downloads/linkedin-photo.jpg
```

```
python3 scripts/build.py
```

The first command resizes the photo, removes its metadata and records the new size in `content/team.json`. Sara Daqiq’s portrait is her LinkedIn profile photo, installed this way on December 7, 2026; the earlier photograph is no longer served. The portrait appears on the team card, the profile dialog, the profile page, the homepage note and Our story. Running `python3 scripts/optimize_images.py` with no arguments refreshes every portrait, the gallery thumbnails in `assets/gallery/thumbs/` and the link-preview image `assets/social-card.jpg`.

### Checks run on this revision

- `python3 -m unittest test_media test_site` in `scripts/`, after a build: 7 tests pass. `test_site` checks that the total equals the sum of the reports, that each counted report shows its own count, that the estimate is labeled, and that the 2025 dollar figures appear only in the 2025 report.
- Internal links, anchors and image references across all 22 pages, and the 36 external links: none missing.
- axe-core (WCAG 2.1 A and AA, best practice) on all 22 pages at 1440 px and 390 px: no violations, no horizontal overflow, no script errors.
- Two independent reviews of the rebuilt site, one for facts and one as a skeptical donor; their findings are applied, apart from the items listed under “Still open”.

### Still open

1. Owner to confirm the legal identity as published (see “Before publishing”).
2. Facts only the owner can supply: a board or officers list, how funds are transferred to Afghanistan, raised-and-sent figures for each year, the 2023 outcome, 2024 figures, the 2026 report, literacy-class details, dates for the photographs, and whether Givebutter receipts show the EIN.
3. Owner to confirm the 2019 count of eight families, taken from the table in the original report, and whether a count exists for the cash support in Kabul in 2020.
4. Photographs that show recognisable people return only by the owner’s decision and with the agreement of the people shown.
5. Decisions that are the owner’s alone are kept in her own notes, outside this repository.
