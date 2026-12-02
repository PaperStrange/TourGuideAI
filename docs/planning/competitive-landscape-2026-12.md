# Competitive landscape · December 2026

2 December 2026 · Desk research for the next sprint plan. Read with the
[draft sprint plan](sprint-r27-draft.md) and the
[hands-on review of our own published site](hands-on-review-2026-12.md).

This is a desk review of public web sources (press, official pages, app-store
listings, trade media). No competitor product was operated hands-on for this
review; our own site was. User counts, funding and feature claims are mostly company statements and
are marked as such. The earlier boards remain valid context:
[competitor snapshots, 28 Oct 2026](https://github.com/PaperStrange/TourGuideAI/blob/chore-sow-delivery-plan/experience/sprints/realism-01/research/competitors.md)
and [competition beyond games, 7 Oct 2026](https://github.com/PaperStrange/TourGuideAI/blob/chore-sow-delivery-plan/experience/docs/city-country-strategy.md#competition-beyond-games).

## 1 · Where TourGuideAI stands today

The repository has two parts, separated by date.

| Part | Dates | Branch | What it is |
| --- | --- | --- | --- |
| MVP web app | Mar–Jun 2025 | `master` (`v1.1.0-mvp`) | React/MUI + Express. OpenAI chat itinerary generation, Google Maps route display, JWT login, beta-program tooling. Last application change 24 Jun 2025 (PR #32). |
| Immersive real-place experience | Sep–Dec 2026 | `iteration` (to 4 Oct), `chore-sow-delivery-plan` (452 commits, to 2 Dec), `gh-pages` | SOW for a 2.5D overseas-travel simulation, then the `experience/` app: Kyoto Shijō walks, Ginza Wako study, "Borrow someone's eyes", travel companion with Google Maps handoff, and the Realism-01 sprint (R01–R26) on captured real-place 3D. |

The current public state ([handover](../handOff/agent-handover.md)):

- **Live:** the Kyoto surface demo (66,755-triangle surface reconstructed from four
  Panoramax panoramas, EN/ZH, recovery, 169 local + 169 hosted checks) and the
  approved Canada Hall architectural review.
- **Open gates:** hosted first view is 4,493,752 bytes against the 4 MiB
  (4,194,304-byte) target, a gap of **299,448 bytes (6.7%)**. The full 1.35 km
  six-sight route has no qualified eastward or ground surfaces from free sources.
- **Never run:** physical-device tests, fresh-participant tests (R14 "unarranged"),
  and the approved Borrow-someone's-eyes A/B (immersive vs story/map).

So after 26 increments, the product's core questions are still untested: whether
people enjoy a real place more in live 3D than in a well-made photo/story version,
and whether anyone would come back or pay.

## 2 · Market map

```mermaid
quadrantChart
    title Where products compete (qualitative placement)
    x-axis Practical planning --> Experience of the place
    y-axis Generic / generated --> Real, specific place
    quadrant-1 Real place, experienced
    quadrant-2 Real place, practical
    quadrant-3 Generic planning
    quadrant-4 Generated worlds
    Google Maps Ask and Immersive Nav: [0.25, 0.80]
    Amap Navigation Live: [0.40, 0.85]
    OTA agents Fliggy Ctrip Expedia: [0.10, 0.35]
    Agoda and Klook via Meta Muse: [0.15, 0.50]
    Mindtrip and Wanderlog: [0.20, 0.30]
    Polarsteps: [0.55, 0.60]
    VoiceMap audio tours: [0.65, 0.75]
    Kyoto Zoom tours: [0.80, 0.85]
    Marble world model: [0.85, 0.15]
    Splat tour vendors: [0.70, 0.55]
    TourGuideAI 2026: [0.85, 0.90]
```

Placement is a team judgment from the descriptions below, not a measurement.

## 3 · Segment findings

### 3.1 AI trip planning has consolidated around incumbents

| Product | Recent development (2026) | Source quality |
| --- | --- | --- |
| Google Maps | **Ask Maps** (Gemini conversational planning) and **Immersive Navigation** (3D surroundings) launched 12 Mar 2026; Ask Maps US/India, Immersive Nav US. No confirmed new countries found. | Major press |
| Expedia | Acquired **Layla** (AI trip planner) 31 Jul 2026. Layla claimed 5M+ users. Expedia and Booking.com run ChatGPT apps since Oct 2025; booking still completes on partner sites, and in-chat checkout was reported abandoned (Mar 2026). | Trade press; user figure is a company claim |
| Mindtrip | Free; reported first in-chat flight purchase (May 2026, Sabre + PayPal). ~$22.5M raised. | Secondary blogs |
| Wanderlog | Free core, Pro ~$39.99/yr for the AI assistant. ~$1.5M seed. | Secondary blogs |
| Fliggy / Ctrip / Tongcheng | Fliggy launched **飞猪帮帮** (10 Aug 2026): plan, book, change and cancel inside its own ecosystem. Ctrip 问道 and Tongcheng 程心 are tied to their own inventory. | Chinese trade press |
| **Agoda** | **AI Assistant**: limited beta 15 Sep 2026, then 21 markets (late Oct–early Nov 2026). It plans and books a whole trip in one conversation over 6M+ listings plus flights, tours and attractions, and adds web search beside live inventory. Agoda calls it its first new booking experience in 20+ years. Reported to use OpenAI and Google models. | Press release coverage and Asian trade press |
| **Klook** | Consumer: bookable **inside Meta's Muse agent in Japan** since 23 Oct 2026. Muse interprets destination, interests and dates, narrows options, answers follow-ups and places the order, then hands off to Klook payment. Merchant side: **K.ai** (3 Nov 2026) is an agent for tour operators that checks bookings, changes prices and drafts listings. Klook reports 3.4× monthly bookings for K.ai users (company figure). | Klook newsroom, Skift |
| **Trip.com TripGenie** | Since 2023, upgraded with Gemini. ~60% of interactions are now booking-related, and core tool use (hotel comparison, menu help, live translation) is up ~300% year on year (Mar 2026 company data). An agent-pays demo with Mastercard targets commercial rollout from early 2027. | Company releases, Google Cloud case study |
| **Meta Muse** (channel) | Meta's consumer agent connected to Agoda (Singapore, Japan) and Klook (Japan) in Oct–Nov 2026, so experiences and stays in **Japan** are now bookable inside a social-platform agent. | Skift, Klook newsroom |
| Funding | Travel-startup funding hit its lowest quarter in Q1 2026 (~$1B, 44 rounds). | Trade press |

**Implication:** the 2025 MVP (an OpenAI itinerary chat on Google Maps) is now a
free feature of Google Maps and of every large OTA. Reviving it as a standalone
product would compete against distribution and supplier inventory we do not have.
The 2026 move away from itinerary generation is supported by the market.

**Agoda and Klook matter most for a Japan product.** Both are Asia-first, both
already sell Kyoto stays, tours and activities, and both now sit inside Meta's Muse
in Japan. "Ask an agent, get a bookable Kyoto day" is a solved and well-distributed
problem. Klook's K.ai also shows where these platforms are going: content and
listing work done by agents. A real person's authored view of a place is the kind of
content those agents do not generate. Distributing a paid chapter through such
platforms is a possible later channel. Kyoto livestream tours are already sold through
booking platforms, but supplier contact is outside the current free-only period.

### 3.2 Incumbents are moving into real-place 3D and on-site guidance

- **Google** owns photorealistic 3D at scale (Photorealistic 3D Tiles in 49+
  countries; Immersive Navigation). Ground-level quality for Kyoto's covered
  arcades and alleys is not confirmed by any source found.
- **Amap (高德地图 2026,** released Sep 2026**)**: 导航Live uses the phone camera to
  recognize heritage sites and landmarks and narrate their history on the spot;
  AI 伴行 (Apr 2026) understands street-view camera input. This overlaps directly
  with "a guide at a real place," but only on site and in mainland China.
- **Niantic Spatial** (Scaniverse for business, VPS 2.0, Large Geospatial Model on
  30B+ posed images) sells mapping and localization to businesses, not a consumer
  exploration product.

**Implication:** "realistic 3D of real places" is not a defensible position by
itself; the team reached the same conclusion in October. Incumbents compete on
coverage. A small team can only compete on authorship and on how a place is
experienced.

### 3.3 Captured and generated 3D worlds: mature tools, no consumer travel winner

- **World Labs Marble** (commercial since Nov 2025; Marble 1.1 / 1.1 Plus Apr 2026
  with auto-expanding scenes; World API; $1B raised Feb 2026). It generates
  explorable worlds and exports splats/meshes, and by design it invents unseen
  regions. It is useful for concept art and context fill, but not for factual
  street identity.
- **Gaussian-splat viewers** run well in browsers and on Quest (SuperSplat, AirVis,
  vendor galleries). Commercial adoption is in real estate (Zillow, Apartments.com)
  and heritage capture, not consumer travel.
- **Meta Hyperscape** turned off sharing, invites and co-experiencing on
  **12 May 2026**; captured worlds are now view-only on Quest. Horizon Worlds VR
  access ended 15 Jun 2026.

**Implication:** the rendering technology the team qualified in R06–R26 is
commodity and getting cheaper. Meta's retreat from shared captured spaces is a
caution signal for the planned "Together" multiplayer walking. Social presence in
a scanned place has not yet shown consumer pull at Meta's scale.

### 3.4 Human perspective, memory and story: crowded, and people pay for it

| Product | Relevant fact |
| --- | --- |
| Polarsteps | 18M+ users (Feb 2026), 23M+ claimed on App Store; paid **Polarsteps Plus** launched Jul 2026; AI planner added. A privacy controversy about user tracking was reported. |
| Xiaohongshu | Remains the main Chinese-language discovery feed for travel inspiration (Oct 2026 review). |
| VoiceMap | 2,026 published tours by Jan 2026; human-narrated, GPS-triggered, offline. |
| AI audio guides | Many new 2026 entrants (SelfTour AI, Storia, AI TourMate, Guidude, Audiala); SmartGuide covers 1,600+ destinations with GPT-drafted content. |
| Kyoto live virtual tours | Paid Zoom/livestream Kyoto walks with a human guide, ~1 hour, **JPY 3,500–10,500** per person, 2026 dates bookable. |

**Implication:** AI-generated narration is now abundant and cheap. What people
still pay for is a **specific human guide's way of seeing a place** (VoiceMap
authors, paid Kyoto livestream guides). That supports the approved "Borrow
someone's eyes" hypothesis better than the realism race does. It is also the
cheapest part to test.

### 3.5 Demand context: Japan and the Chinese-speaking audience

- Japan inbound H1 2026 was ~21.1M (−2% vs record H1 2025); full-year 2026 forecast
  40.5–42M. **Arrivals from mainland China fell ~56%** year on year after
  Beijing's travel advisory (Nov 2025). Taiwan (+20.9%), South Korea (+18.6%) and
  the US (+7.1%) grew.
- Kyoto reports record foreign visitors alongside overtourism pressure and
  slowing growth (press; no city figures verified here).

**Implications:**
1. The ZH audience for a Kyoto product is shifting. Mainland users who are not
   travelling to Japan now are a possible **armchair** segment. Taiwan and Hong Kong
   travellers are growing and read Traditional Chinese, which the UI does not
   currently support.
2. Overtourism makes "experience it remotely" and "go at a better moment, see it
   the way a local does" relevant arguments, not just "plan your trip".

### 3.6 Source and tooling watch

- Kyoto's PLATEAU LOD3 model: 2023 vehicle laser survey geometry, 2022 aerial and
  oblique textures (Kyoto City FAQ). R04 already found municipal inputs alone
  insufficient for the close walk.
- A 2026 ISPRS paper documents an open-source **PLATEAU → Blender → Godot**
  pipeline with automatic collision geometry. Useful for context geometry and
  walkable floors if the route work resumes; it does not solve facade realism.

## 4 · What this means for positioning

| Do not compete on | Reason |
| --- | --- |
| Itinerary generation / booking | Free inside Google Maps, Agoda, Klook, Fliggy, Ctrip, Expedia, ChatGPT and Meta Muse; needs supplier inventory |
| Photoreal coverage | Google and Amap own coverage; capture of a single 1.35 km route from free sources stalled at R25 |
| AI narration | Commodity; dozens of new apps in 2026 |
| Multiplayer presence in scanned places | Meta turned it off; no consumer proof |

| Candidate edge | Evidence that it matters | Still unproven for us |
| --- | --- | --- |
| A specific person's way of seeing a real place, inside the place | VoiceMap authors and paid Kyoto livestream guides; the user's own "footprints" feedback | Whether live 3D beats a well-made photo/story version (approved A/B, never run) |
| Truthful, attributable real places | Generated worlds invent unseen regions; the team's provenance discipline is unusual | Whether users notice or value it |
| EN/ZH remote experience of Japan | Mainland travel to Japan suppressed; Taiwan/HK growing | Segment interest; Traditional Chinese not supported |

The October recommendation still holds: a connected journey of authored local
experiences, with live 3D where it earns its cost. The market adds urgency. The
cheapest decisive step is the human test of 3D vs story/photo, not further
realism or byte work.

## Sources

- [Forbes, Google Maps adds Gemini, Mar 2026](https://www.forbes.com/sites/anishasircar/2026/03/16/google-maps-adds-gemini-ai-with-conversational-search-and-3d-immersive-navigation/) · [TechCrunch, Ask Maps](https://www.techcrunch.com/2026/03/12/google-maps-is-getting-an-ai-ask-maps-feature-and-upgraded-immersive-navigation/)
- [10 Minutes News, AI trip planning market 2026](https://en.10minhotel.com/2026/10/16/the-ai-trip-planning-market-2026-10-minutes-news-for-hoteliers/) · [Analytics Insight, AI travel planners 2026](https://www.analyticsinsight.net/artificial-intelligence/best-ai-travel-planners-in-2026-features-prices-and-what-they-offer)
- [Skift, ChatGPT travel apps](https://skift.com/2025/10/06/expedia-booking-chatgpt-apps-openai/) · [Skift, checkout walkback, Mar 2026](https://skift.com/2026/03/05/openai-chatgpt-checkout-walkback/) · [Skift, hands-on test, Jul 2026](https://skift.com/2026/07/06/chatgpt-apps-claude-connectors-travel-hands-on-test/)
- [Agoda AI Assistant, 21 markets (Travel Daily News Asia)](https://www.traveldailynews.asia/technology/agoda-ai-assistant-21-markets-travel-booking/) · [Agoda beta (Yahoo Finance)](https://finance.yahoo.com/technology/ai/articles/agoda-begins-limited-public-beta-030000344.html) · [Techgoondu, Agoda assistant](https://www.techgoondu.com/2026/11/03/new-agoda-ai-assistant-promises-simpler-travel-planning-in-one-conversation/) · [Skift, Agoda in Meta Muse](https://skift.com/2026/10/28/agoda-plugs-into-metas-muse-in-singapore-and-japan/)
- [Klook newsroom, Meta Muse](https://www.klook.com/newsroom/klook-meta-muse-agentic-travel-booking/) · [Skift, Klook K.ai](https://skift.com/2026/11/17/klooks-ai-agent-handles-the-admin-but-operators-want-help-selling/) · [Marketech APAC, K.ai](https://marketech-apac.com/klook-bridges-experience-booking-back-office-automation-with-global-launch-of-k-ai/)
- [VIR, TripGenie three-year usage](https://vir.com.vn/tripcom-analyzes-three-years-of-ai-travel-assistant-usage-patterns-148571.html) · [Google Cloud, Trip.com case study](https://cloud.google.com/customers/tripgenie)
- [新浪科技，飞猪帮帮](https://finance.sina.com.cn/tech/roll/2026-08-12/doc-inimzumt4085338.shtml) · [掘金，三大 OTA AI Agent 对比](https://juejin.cn/post/7676253300934066217)
- [凤凰科技，高德地图 2026 导航Live](https://tech.ifeng.com/c/8wT5lvoOboi) · [数英，高德 AI 伴行](https://www.digitaling.com/articles/1493281.html)
- [GeekWire, Niantic Spatial mapping platform](https://www.geekwire.com/2026/from-pokemon-go-to-physical-ai-niantic-spatial-unveils-its-global-3d-mapping-platform/) · [Niantic Spatial, Scaniverse](https://nianticspatial.com/blog/scaniverse)
- [NYU Shanghai RITS, Marble 1.1](https://rits.shanghai.nyu.edu/ai/world-labs-releases-marble-1-1-auto-expanding-3d-world-generation/) · [World Labs, World API](https://worldlabs.ai/blog/announcing-the-world-api)
- [UploadVR, splat viewers on Quest](https://www.uploadvr.com/the-best-ways-to-view-gaussian-splats-on-quest/) · [Polyvia, 3DGS for real estate](https://www.polyvia3d.com/guides/gaussian-splatting-real-estate)
- [Meta Help, Hyperscape Capture](https://www.meta.com/help/quest/1088536553019177/) · [Engadget, Horizon Worlds VR shutdown](https://engadget.com/ar-vr/meta-will-shut-down-vr-horizon-worlds-access-in-june-222028919.html)
- [Polarsteps, 20M travelers](https://www.polarsteps.com/news/20-million-travelers-and-counting-tech-success-story-polarsteps-celebrates-its-fast-growing-community) · [Polarsteps on the App Store](https://apps.apple.com/us/app/-/id947925763)
- [VoiceMap on the App Store](https://apps.apple.com/us/app/-/id852027939) · [SmartGuide, tour guide apps 2026](https://blog.smart-guide.org/en/best-tour-guide-apps-for-travelers-in-2026)
- [Kyoto livestream tour listing](https://isla.book.ntmg.com/products/537e3136-3283-5914-a1ce-8ba0c444c0fb?lng=en-US) · [LIVE JAPAN Kyoto virtual tour](https://livejapan.com/en/vt168723P6)
- [TTG Asia, Japan inbound Aug 2026](https://www.ttgasia.com/2026/08/24/japan-inbound-numbers-dip-as-spend-per-visitor-reaches-new-high/) · [nippon.com, H1 2026 visitors](https://www.nippon.com/ja/japan-data/h02835/) · [SoraNews24, Jul 2026](https://soranews24.com/2026/07/17/is-japans-tourism-boom-slowing-down-foreign-visitor-numbers-fall-for-first-time-in-five-years/)
- [Google, Photorealistic 3D Tiles](https://developers.google.com/maps/documentation/tile/3d-tiles-overview?hl=en) · [ISPRS 2026, PLATEAU → Blender → Godot](https://isprs-archives.copernicus.org/articles/L-4-W1-2026/143/2026/) · [Kyoto City 3D model FAQ](https://www.city.kyoto.lg.jp/tokei/cmsfiles/contents/0000312/312935/syoukai.pdf)
