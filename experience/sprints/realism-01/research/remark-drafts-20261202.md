# R27 stage-1 shared remark: drafts for review

Drafted 2 December 2026 by a delegated subagent (decision D9). Shown in both
variants with the label **"Written by an AI guide" / "由 AI 导览撰写"**.
Web sources were read on 2 December 2026.

## Selected · 2 December 2026

The user selected **Candidate A** (D11) and the Chinese spelling **乌丸** (D12),
which matches the existing Chinese UI. Japanese proper names (signage, OSM
building and station names) keep 烏丸 as written. Following lesson L07 (no
other-language text inside the English UI), the English text uses the UI's
romanization **Shijō–Karasuma** instead of embedded kanji. No other words change.
The fact table under Candidate A still applies.

**Capture position 70**, view ENE (compass about 65°), the Kyoto Mitsui Building
corner across the crossing.

**EN (final)**
> Look across Shijō–Karasuma at the far corner. A tall pale wall, ruled into squares and dotted with small dark windows in tidy rows. Then, low on the corner, the grid breaks off and a curved front of tall columns takes over, as if a smaller, older building had been tucked into the corner.

**ZH (final)**
> 隔着四条乌丸望向对面的街角：浅色的墙面被划成一格一格，嵌满小小的深色窗，排得整整齐齐。可到了底下几层，格子忽然断开，换成一段弧形的立面，几根高高的柱子立在那里——像是有一栋更小、更老的房子，被塞进了墙角。

Delivery-lead checks done before selection: the address and 1984 completion match
the building manager's page; OSM `start_date 1984-09` matches
`city-packs/kyoto-shijo/places.json`; photo rank 70 shows the window grid and the
curved columned corner. Candidates B and C below are kept as the record of what
was offered.

All three candidates use the same subject, so every arm can show it: **the
curved, columned corner of 京都三井ビル (Kyoto Mitsui Building), seen across
the 四条烏丸 crossing from Panoramax capture positions 68–71.** The 3D street
model has this corner (simplified niche and columns), the photographs show it
clearly, and the captured surface's default view covers the window grid and the
top of the corner front.

Photographs: **Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0**, captured 17 Feb
2026, collection `cf65c61d-2a42-452d-8095-a1daee44e6a9`.

## Common camera notes

| Rank | Panoramax id | Capture (UTC) | GPS → scene x, y (m)* | Bearing / distance to Mitsui corner** |
| ---: | --- | --- | --- | --- |
| 68 | `4c9a43fe-f3a7-4ee6-8d2e-eb3c330e2444` | 02:17:57 | −26.8, −6.7 | 69°, 42 m |
| 69 | `d8bcfff6-7942-4cf8-8610-8a777e3ad150` | 02:18:07 | −22.3, −6.8 | 67°, 38 m |
| 70 | `8fa8dca2-39b0-4a49-9a2f-f61fe86354e7` | 02:18:12 | −20.0, −6.8 | 65°, 36 m |
| 71 | `6bcac3e5-738b-4e35-9e46-b00819b4ead1` | 02:18:18 | −17.3, −6.9 | 63°, 33 m |

\* Coordinates come from `experience/evidence/realism-01/connector-source-intake/selection/selected.json`,
projected with `experience/public/content-evidence/street-context.json` → `projection`
(origin 135.759719 E / 35.003739 N; x east, y north). This is the same frame as
`WORLD` in `experience/src/content/kyoto.js`.
\*\* Target: Mitsui chamfer midpoint (12.37, 8.15), from `street-context.json` → `buildings[id=mitsui].chamfer`.

- **Photo arm (story/photo).** The camera is roof-mounted on a car on 四条通 at
  the west side of the crossing. Each 1520² "camera 9" view
  (`experience/evidence/realism-01/connector-surface-review/package/surface/source/rank-NN.jpg`)
  looks toward the Mitsui corner: it is pano yaw +135° from the image centre,
  pitched up 35°, with a 90° FOV (rig in
  `experience/evidence/realism-01/connector-rig/run-02/producers/upstream-panorama.py`, lines 74–80 and 158–187).
  In the 2048×1024 SD panoramas the corner front sits at about x 1840–1905,
  y 425–530. For the story arm, reproject or crop at pitch +10…+15°. At +35°
  the frame is about half sky.
- **3D arm.** Put the shared-look camera at the rank's x, y and look at
  (12.4, 8.2) at about 7–9 m height. That height is an authored choice that
  frames the column zone. The positions are outside `playableBounds`
  (minX 0), so use a fixed look camera or the "look closer" jump (D7), not
  walking. The photographs place the camera on or next to the west crosswalk
  over 四条通: OSM way 907059192, x ≈ −27.8. GPS puts it about 8 m further east,
  so a camera at x ≈ −28…−20 is defensible (see Open issues).
- **Captured surface.** The published default view
  (`experience/evidence/realism-01/connector-surface-review/qa/2-public/surface-1280.png`)
  shows Mitsui's window grid, the 四条烏丸 sign and the top of the columned
  front. The lower columns fall outside the textured patch.

---

## Candidate A: "First look" (a curious first-timer)

**Capture position 70.** View ENE, compass about 65°, across the crossing to
the Mitsui corner. Frame the whole height of the building with the columned
corner just right of centre, 四条通 running off to the right edge, and the LAQUE
corner at the left edge. Camera-9 reference:
`…/surface/source/rank-70.jpg`. Nothing stands in front of the corner.

**EN (52 words)**
> Look across 四条烏丸 at the far corner. A tall pale wall, ruled into squares and dotted with small dark windows in tidy rows. Then, low on the corner, the grid breaks off and a curved front of tall columns takes over, as if a smaller, older building had been tucked into the corner.

**ZH**
> 隔着四条烏丸望向对面的街角：浅色的墙面被划成一格一格，嵌满小小的深色窗，排得整整齐齐。可到了底下几层，格子忽然断开，换成一段弧形的立面，几根高高的柱子立在那里——像是有一栋更小、更老的房子，被塞进了墙角。

| Factual phrase | Source |
| --- | --- |
| 四条烏丸 (the crossing's name, as written) | Intersection sign visible in `…/surface/source/rank-70.jpg` (pole left of centre, about x 620–670, y 1095–1135) and `rank-71.jpg` (about x 410–490, y 1045–1095). Also the bus-stop name 四条烏丸 in `city-packs/kyoto-shijo/places.json` → `kyoto-shijo-bus-shijo-karasuma-F`. |
| "the far corner" is Kyoto Mitsui Building | `city-packs/kyoto-shijo/places.json` → `kyoto-shijo-bldg-mitsui` (OSM way 205732558, lat 35.004094 / lng 135.760073, north-east of the crossing); "MITSUI BUILDING" lettering visible near the roofline in `rank-70.jpg` (about x 890–960, y 850) |
| pale wall ruled into squares, small dark windows in rows | Visible in `rank-70.jpg` (x 330–1190, y 800–1370); `experience/docs/facade-references.md` line 145–147 ("pale stone-like cladding … repeated individual dark rectangular windows") |
| curved front of tall columns, low on the corner | Visible in `rank-70.jpg` (x 885–1095, y 1025–1370); facade-references.md line 147 ("chamfered intersection corner containing a curved classical columned feature"); modelled in `experience/public/render-study/intersection-day.png` (left building) |
| "as if a smaller, older building…" | Figurative. The underlying fact is supported: the 1984 building took in part of the 1914 Mitsui Bank Kyoto branch ([TANIHATA gallery](https://tanihata.co.jp/contents/gallery/post_1603): 「以前は旧・三井銀行京都支店の建物が建っており大正３年に建てられました」「古い建物の一部分を組込む形で…建てられました」). Only secondary sources say the corner is that part (see Candidate B and Open issue 1). |

**Visible.** Points at the columned corner front and the window grid above it.
- Photo: `experience/evidence/realism-01/connector-surface-review/package/surface/source/rank-70.jpg`
  (corner x 885–1095, y 1025–1370), from SD panorama
  `experience/evidence/realism-01/connector-source-intake/selection/8fa8dca2-39b0-4a49-9a2f-f61fe86354e7-sd.jpg`
  (corner about x 1840–1905, y 425–530).
- 3D: `experience/public/render-study/intersection-day.png` and
  `experience/public/perspectives/mitsui-rhythm.jpg` (curved niche with columns
  under a window grid).
- Surface: window grid plus top of the corner front in `surface-1280.png`.
- The remark gives no column or floor count. The photograph shows four shafts,
  the 3D model two.

---

## Candidate B: "Street history" (someone who knows the street's past)

**Capture position 71.** The closest of the four. View ENE, compass about 63°,
straight at the columned corner, which fills the middle third of the frame.
Camera-9 reference: `…/surface/source/rank-71.jpg`. A cement-mixer truck sits
just right of the corner's base (about x 1030–1280, y 1265–1420). If it
distracts, rank 70 works with the same text.

**EN (55 words)**
> The columns on that corner are older than the building around them. When the present block went up in 1984, it took in part of the Mitsui Bank's Kyoto branch, built here in 1914. Pre-war city works turned both streets into avenues: shops spread along 四条通, and 烏丸通 filled with banks and finance houses.

**ZH**
> 那个街角的几根柱子，比包着它们的这栋楼更老。1984 年现在这栋楼建成时，把 1914 年建在这里的三井银行京都支店留下了一部分，砌进了新楼。战前的城市改造把这两条路都拓成了大道：四条通两旁铺开了商店，烏丸通上则立满了银行等金融机构的大楼。

| Factual phrase | Source |
| --- | --- |
| the columns on that corner are older than the building around them | **Secondary sources only.** [Into the World](https://into-the-world.com/kyoto-mitsui-building/): 「1984年の建て替え時に、交差点に面したビルのコーナー部分に旧建物の一部を取り込むことで、ファサード保存されています。」 [gipsypapa blog, 2012-08-30](https://gipsypapa.exblog.jp/18398949/): 「…新築されたこのビルのコーナ－部分に、一部分が組み込まれて、いわゆるファサード保存されたもの」. Neither cites a primary source (Open issue 1). |
| the present block went up in 1984 | [Muromachi Building, 京都三井ビル](https://tm.muromachi.jp/estate/detail/kyoto-mitsui/): 竣工「1984年9月」; OSM `start_date 1984-09` in `city-packs/kyoto-shijo/places.json` line 23 |
| took in part of the Mitsui Bank's Kyoto branch | [TANIHATA gallery](https://tanihata.co.jp/contents/gallery/post_1603): 「古い建物の一部分を組込む形で地下１階地上８階建てのビルとして建てられました」 |
| built here in 1914 | Same page: 「以前は旧・三井銀行京都支店の建物が建っており大正３年に建てられました」 (大正3年 = 1914); [THE GOLD ONLINE, 円満字洋介, from 『京都・大阪・神戸 名建築さんぽマップ』](https://gentosha-go.com/articles/-/57925), photo caption 「京都三井ビル（旧三井銀行 京都支店）1914年」 |
| pre-war city works turned both streets into avenues | Same article: 「都市改造で生まれたふたつの大通りの交差点にこの京都三井ビルは建っている」「戦前の都市改造で拡幅された四条通り」 |
| shops spread along 四条通, 烏丸通 filled with banks and finance houses | Same article: 「四条通りへは商業系建物が展開するのに対して、烏丸通りへは主に金融系建物が建ち並んだ」 |

**Visible.** Points at the columned corner, then at the two streets.
- Photo: `…/surface/source/rank-71.jpg` (corner x 835–1050, y 1000–1360;
  四条通 running east at right, x 1150–1400; 烏丸通 running north at left,
  x 0–300). SD panorama:
  `experience/evidence/realism-01/connector-source-intake/selection/6bcac3e5-738b-4e35-9e46-b00819b4ead1-sd.jpg`.
- 3D: same model corner as A. The 3D model does not show bank signs, and the
  remark does not ask the viewer to see any.

**Safe fallback** if the lead does not accept blog sources for the first
sentence (every phrase below rests on TANIHATA, Muromachi and the guidebook
excerpt):
> This corner block went up in 1984 where the Mitsui Bank's 1914 Kyoto branch stood, and took in part of the old bank. Pre-war city works turned both streets into avenues: shops spread along 四条通, and 烏丸通 filled with banks and finance houses.
>
> 这栋转角大楼建于 1984 年，原址是 1914 年的三井银行京都支店，新楼把老银行的一部分留了下来。战前的城市改造把这两条路都拓成了大道：四条通两旁铺开了商店，烏丸通上则立满了银行等金融机构的大楼。

---

## Candidate C: "Read the address" (someone attentive to small everyday details)

**Capture position 68.** The widest of the four. View ENE, compass about 69°:
the Mitsui corner left of centre, with 四条通 running away to the right under
its long pavement canopy. The canopy is visible in the photo (about x
1170–1330, y 1250–1290) and modelled in 3D along Mitsui's 四条通 face.
Camera-9 reference: `…/surface/source/rank-68.jpg`. A parked delivery truck
fills the lower left (x 0–340) and does not cover Mitsui. Rank 70 also works.

**EN (55 words)**
> Kyoto addresses still read like walking directions. The building across the crossing gives its address as 四条通烏丸東入: on 四条通, heading east from 烏丸. Its neighbourhood, 長刀鉾町, shares its name with the Gion Matsuri float that always leads the procession, and during the festival that float stands on 四条通, the street running off to the right.

**ZH**
> 京都的地址，读起来至今还像在指路。对面这栋楼的地址写作「四条通烏丸東入」，意思是沿着四条通、从烏丸往东走进去。町名「長刀鉾町」和祇园祭上那座不用抽签、总在巡行中打头阵的鉾同名；祭礼期间，長刀鉾就立在右手边这条四条通上。

| Factual phrase | Source |
| --- | --- |
| Kyoto addresses still read like walking directions | [Keihan, 京都ツウのススメ 第104回「京の通り名」](https://www.keihan.co.jp/navi/kyoto_tsu/tsu201612.html): 「京都では、住所も町名ではなく通りの名前で表し、北へ向かうことを「上る」…東へ向かうことを「東入」…と言います」「この呼び方は京都独特の文化として今も残ります」 |
| the building across gives its address as 四条通烏丸東入 | [Muromachi Building, 京都三井ビル](https://tm.muromachi.jp/estate/detail/kyoto-mitsui/): 所在地「京都府京都市下京区四条通烏丸東入長刀鉾町8」 |
| 東入 = heading east from 烏丸 | Keihan page above: 「東へ向かうことを「東入（ひがしいる）」」 |
| neighbourhood 長刀鉾町 | Muromachi address above; OSM `addr:quarter 長刀鉾町` in `city-packs/kyoto-shijo/places.json` line 23 |
| shares its name with the float | [Kyoto Shimbun, 各山鉾の紹介: 長刀鉾](https://p.kyoto-np.jp/kp/koto/gion/yamahoko_profile.php?n=1): 所在地「京都市下京区四条通烏丸東入長刀鉾町」 |
| always leads the procession (不用抽签、打头阵) | Same page: 「「くじとらず」の名があるように、山鉾巡行の先頭を受け持つ鉾」; [Kyoto City Tourism Association, 祇園祭 観覧ガイド](https://ja.kyoto.travel/event/major/gion/letsgo.php): 前祭 order table lists 長刀鉾 first, 「くじ取らず」 |
| during the festival the float stands on 四条通 | Kyoto City Tourism Association page above: 「長刀鉾・月鉾・函谷鉾などが建つ四条通」 |

**Visible.** Points at the Mitsui building (the address) and 四条通 running east
to its right. The float itself is not visible: the photographs are from
February and the 3D model has none, so the remark only says it stands there
during the festival.
- Photo: `…/surface/source/rank-68.jpg` (corner x 940–1100, y 1045–1345;
  四条通 and its canopy x 1150–1420, y 1100–1330). SD panorama:
  `experience/evidence/realism-01/connector-source-intake/selection/4c9a43fe-f3a7-4ee6-8d2e-eb3c330e2444-sd.jpg`.
- 3D: `experience/public/render-study/intersection-day.png` (Mitsui left,
  四条通 receding east, canopy along Mitsui's frontage).

---

## Checked and left out

| Item | Why it was cut |
| --- | --- |
| Architect of the 1914 bank | Sources conflict: 鈴木禎次 ([gentosha](https://gentosha-go.com/articles/-/57925)) vs 長谷部竹腰建築事務所 ([gipsypapa](https://gipsypapa.exblog.jp/18398949/)). |
| "Eight floors" | Sourced (Muromachi 地上8階; OSM levels=8). Cut because the 3D model's window rows and the visible rows in the photo may not read as eight, and a count invites checking. |
| Ionic order of the columns | Only a blog claims it, and the capitals are not legible at 1520² resolution. |
| 長刀鉾 named for the great naginata on its top, by 三条小鍛冶宗近 | Sourced (Kyoto Shimbun) but cut for length. Can replace the last clause of C. |
| Procession starts at 四条烏丸 | Sourced ([kyoto.travel](https://ja.kyoto.travel/event/major/gion/letsgo.php), gentosha). Cut because it is route and schedule detail that has changed over the decades, and it is not visible. |
| 京都ダイヤビル / former Mitsubishi Bank (1925) corner | Out of frame in the camera-9 views from 68–71. Only a sliver shows at the panoramas' far left. |
| Audible signals and tactile paving at the east crossing (OSM node 2737069286) | Sourced, but the actual tone is unknown and the paving is not clearly visible in the photographs. |
| 四条烏丸 / 四条通り street signs, "MITSUI BUILDING" lettering | Visible in the photos and the surface but absent from the 3D street model, so they fail "visible in both arms" as pointers. A uses 四条烏丸 only as a place name. |
| Hills at the east end of 四条通 | Visible in the photos (rank-70 about x 1370–1440, y 1230–1250) but not in 3D; naming them 東山 was not sourced. |
| Bare street trees, crowds waiting at the corner | Visible in the February photos only. 3D trees are authored and there are no people. |

## Recommendation

**Candidate A (position 70)** fits a 30-minute formative test best:

- **Readable and visible.** It is about 15 seconds to read, and almost every
  phrase is checkable by looking. It directs the eye from the window grid to
  the corner, which is the "borrow someone's eyes" move the test measures.
- **Matched across arms.** The corner is unobstructed at rank 70, modelled in
  3D, and partly covered by the captured surface. Its claims hold in both arms.
- **Lowest-risk history.** Its only history is figurative, so the open
  sourcing question about the corner touches it least.

**Candidate C** is the best sourced and the most "local", but it asks for
reading more than looking. **Candidate B** is the richest; use it, or its safe
fallback, if the user wants history.

## Open issues

1. **Is the columned corner the retained 1914 fabric?** Only two blogs say so.
   The TANIHATA supplier page says "part" was incorporated without saying
   which. facade-references.md also notes that photographs cannot establish
   original vs rebuilt fabric. No primary source was found: no Kyoto City
   heritage record, owner history or architectural survey. This affects B's
   first sentence (use the fallback) and the figurative clause in A.
2. **Capture position vs GPS.** The photographs show the camera on or next to
   the west crosswalk over 四条通 (x ≈ −27.8). The GPS values are about 8 m
   further east, against a declared 4 m accuracy. The declared `view:azimuth`
   is 270° (in each `<id>.json.gz` → `properties`). Mitsui's footprint bearing
   puts the image centre nearer 277°, and the sun's position suggests about
   285°. The bearings above come from the footprint. Place the 3D camera by
   eye against the photo.
3. **Captured surface coverage.** The default surface view shows the top of the
   corner front, not the lower columns. Frame the "look closer" moment on the
   window grid and the corner's cornice, or accept the partial corner (D7:
   empty areas should not be the first impression).
4. **Chinese naming.** The drafts keep 烏丸 as written, per the brief. The
   current UI writes 乌丸 and 京都钻石大厦 (`experience/src/content/perspectives.js`,
   `kyoto.js`). Pick one convention before shipping.
5. **Festival tense (C).** "During the festival… stands on 四条通" is a
   long-standing annual practice, not a fixed fact. No date is given.
6. **Rights.** The web pages were paraphrased and quoted only as evidence. No
   text or images from them belong in the product.

## Sources (read 2 Dec 2026)

- Muromachi Building, 京都三井ビル: https://tm.muromachi.jp/estate/detail/kyoto-mitsui/
- TANIHATA gallery, 京都三井ビルディング (Jan 2020): https://tanihata.co.jp/contents/gallery/post_1603
- THE GOLD ONLINE, 円満字洋介, 「京都の中心市街地である鉾町を横断してみる」: https://gentosha-go.com/articles/-/57925
- Into the World (blog), 京都三井ビルディング: https://into-the-world.com/kyoto-mitsui-building/
- gipsypapa (blog), 京都三井ビル, 2012-08-30: https://gipsypapa.exblog.jp/18398949/
- Keihan, 京都ツウのススメ 第104回「京の通り名」: https://www.keihan.co.jp/navi/kyoto_tsu/tsu201612.html
- Kyoto Shimbun, 各山鉾の紹介 (長刀鉾): https://p.kyoto-np.jp/kp/koto/gion/yamahoko_profile.php?n=1
- 京都観光Navi (Kyoto City Tourism Association), 祇園祭 観覧ガイド: https://ja.kyoto.travel/event/major/gion/letsgo.php
- Repo: `city-packs/kyoto-shijo/places.json`, `experience/docs/facade-references.md`,
  `experience/public/content-evidence/street-context.json`, `experience/src/content/kyoto.js`,
  `experience/src/content/perspectives.js`, Panoramax records under
  `experience/evidence/realism-01/connector-source-intake/selection/`.

Scratch crops used for checking are in `artifacts/realism-01/value-test/crops/` (git-ignored).
