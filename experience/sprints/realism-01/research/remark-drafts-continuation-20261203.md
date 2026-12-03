# R27 continuation remarks: `arrive` and `daiya-rhythm`

Drafted 3 December 2026 by a delegated subagent (decisions D14, D15). Both
remarks carry the label **"Written by an AI guide" / "由 AI 导览撰写"**, like
remark A. Web sources were read on 3 December 2026. Scratch views and crops are
in `artifacts/realism-01/value-test/cont/` (git-ignored).

## Selected · 3 December 2026

The user selected **AR-2** for `arrive` (D16) and **D-1** for `daiya-rhythm` (D17).
The 3D camera for both moments **matches the photograph's viewpoint** at the
crossing (licensed panorama `c76c8058`), as for remark A (D18). Chinese text writes
organisation names in **Simplified** form (三菱银行, 日本建筑学会); place names
quoted from addresses keep their written form (長刀鉾町) (D19). No words change from
the drafts below.

**`arrive` · EN (final)**
> That crossing doesn't take you out of the neighbourhood: the two buildings at either end give the same name in their addresses, Naginataboko-chō. It's an old Kyoto pattern. After the Ōnin War of the late 1400s, a chō grew from the two rows of houses facing each other across one street, so the street was its middle, not its edge.

**`arrive` · ZH (final)**
> 走过这条斑马线，你其实没有走出这个街坊：两头的两栋楼，地址里写着同一个町名——長刀鉾町。这是老京都的格局：十五世纪后期应仁之乱以后，隔着一条街、面对面的两排人家结成一个"町"。街道不是町的边界，而是它的正中间。

**`daiya-rhythm` · EN (final)**
> In 1925 the Mitsubishi Bank finished its Kyoto branch on this corner: granite walls, two columns on the front. In 1998 the Architectural Institute of Japan asked the bank to find a way to keep the building on site. Today's block dates from 2007. Look at its corner: a pale classical front, two columns again, glass straight above.

**`daiya-rhythm` · ZH (final)**
> 1925 年，三菱银行把京都分行盖在了这个街角：外墙贴着花岗岩，正面立着两根柱子。1998 年，日本建筑学会专门写信给银行，请它设法把这栋楼原地保留下来。你眼前这栋楼是 2007 年落成的。再看它的转角：一段浅色的古典立面，又是两根柱子，上面直接接着玻璃。

The moments' invitation and fact lines in `experience/src/content/perspectives.js`
still frame the old studio remarks; R27-B/C rewrites them to match.

Delivery-lead checks of the two selected candidates, done before showing them:

| Claim | Checked against | Result |
| --- | --- | --- |
| Both buildings' addresses name 長刀鉾町 | `city-packs/kyoto-shijo/places.json`, OSM `addr:quarter` for Mitsui (line 72) and Daiya (line 143) | Holds |
| After the Ōnin War, a *chō* formed from the houses on both sides of a street (両側町) | Kyoto City, 『京町家のいろは』, p. 5 (応仁・文明の乱) and p. 23 (両側町) | Holds |
| Mitsubishi Bank Kyoto branch completed 1925, granite walls | Architectural Institute of Japan, 21 Oct 1998: 「大正…１４年１１月に竣工」「外壁には花崗岩を張り」 | Holds |
| "two columns on the front" (1925 building) | Same document: 「正面の２本の柱が示す古典的な重厚さ」. The ten pilasters it also lists are a separate feature. | Holds |
| 1998 request to keep the building on site | Same document: 「現地での保存活用のための方途をご検討いただけますよう」 | Holds |
| Today's building completed 2007 | OSM `start_date 2007-10` in `places.json` | Holds |
| Pale classical front, two columns, glass straight above | Licensed panorama `c76c8058` (tracked, CC BY-SA 4.0), viewed | Holds |

Sequence assumed (D14): participants see remark A (Mitsui corner, position 70)
first, then the page offers these two moments. Neither remark repeats A's
observation (the window grid, the curved columned corner). Two candidates (AR-1,
D-3) make a short callback to Mitsui and are flagged.

## Photo coverage: the Daiya building IS covered

A previous pass found Daiya out of frame in the camera-9 views of ranks 68–71.
Three other licensed panoramas **already in the repo** show it clearly. All are
**Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0** (`properties.license`
`CC-BY-SA-4.0` and `providers[0].name` in each `<id>.json.gz`). All are Insta360
ONE RS equirectangular images, 2048×1024 SD.

| Photo (SD file in repo) | Collection · rank | Capture (UTC) | GPS → scene x, y (m)* | Daiya corner** | East crossing*** |
| --- | --- | --- | --- | --- | --- |
| `experience/evidence/realism-01/connector-rig-review/package/records/c76c8058-9bb1-48dc-9ac9-8b5a17deaa4e-sd.jpg` | `8f84abce-001a-4cb7-97f1-2b99b0aa27f1` · 58 | 2026-02-19 00:26:52 | −4.5, −0.8 | 143°, 29.7 m | 108°, 26.5 m |
| `experience/evidence/realism-01/connector-surface-sources/holdout/b01f572f-460f-4a30-b004-9b1a676825b6-sd.jpg` | `cf65c61d-2a42-452d-8095-a1daee44e6a9` · 72 | 2026-02-17 02:18:23 | −3.4, −12.4 | 125°, 20.7 m | 82°, 24.4 m |
| `experience/evidence/realism-01/connector-rig-review/package/records/a0d6710e-11e7-4d0e-8a7c-05dec8bf3c25-sd.jpg` | `8f84abce-001a-4cb7-97f1-2b99b0aa27f1` · 59 | 2026-02-19 00:26:57 | −4.5, −30.5 | 71°, 19.0 m | 49°, 33.2 m |

\* Same projection as remark A: `experience/public/content-evidence/street-context.json` → `projection`.
\*\* Target: Daiya chamfer midpoint (13.56, −24.41), `street-context.json` → `buildings[id=daiya].chamfer`.
\*\*\* OSM node 2737069286 (20.72, −8.88), `street-context.json` → `crossings[osmId=465069430]`.

Rights records: `connector-rig-review/manifest.json` and
`connector-surface-sources/manifest.json` → `rights` ("CC BY-SA 4.0, Irvin Chen /
Panoramax Taiwan"). Identical SD copies of c76c8058 and a0d6710e also sit in
`connector-surface-release/`, `connector-surface-review/`, `free-connector-board/`
and `free-connector-next/`.

- **c76c8058** is the cleanest view. It was taken from the car roof in the
  middle of the crossing, under overcast light. Reproject at pitch +10…+12° to
  keep the car roof and a taxi out of frame. The compass heading at SD column
  x is about 183° + 0.176·x (fitted on the two corners, ±4°). The declared
  `view:azimuth` (180) is the driving direction, not the image centre.
- **b01f572f** is closer, but sun flare washes out Daiya's upper Karasuma face.
  The corner front is readable.
- **a0d6710e** shows Daiya's Karasuma face: the arch row and the ribs. The
  corner front is hidden behind a signal pole.
- **No licensed record stands on Shijō east of Karasuma.** None of the 3,076
  audited records falls within x 3…120 m, y −30…12 m. The photo arm therefore
  sees both moments from the crossing, 25–30 m west of their 3D positions.

**3D camera, two options.**
- **K. Keep the moments' current 3D cameras.** The subjects are visible in
  `experience/public/perspectives/arrive.jpg` and `daiya-rhythm.jpg`
  (coordinates below). Only the vantage differs from the photo.
- **M. Match the photo, as was done for remark A (proposed change, user to
  approve).** Put the shared-look camera at c76c8058's position (−4.5, −0.8).
  - `arrive`: look toward the east crossing (20.7, −8.9) at about 4 m, with a
    wide field.
  - `daiya-rhythm`: look at the Daiya chamfer (13.6, −24.4) at about 6–8 m.

  The position is outside `playableBounds`, so use a fixed camera or the
  "look closer" jump (D7). The declared GPS accuracy is 4 m.
  `experience/public/render-study/intersection-day.png` (camera −22, −9, 18 m
  high, looking east) already shows what such a camera sees: both corners,
  the crossing, both canopies and the Karasuma arches.

All six remarks below work under both options.

---

# Moment `arrive` ("One street, two sides")

3D position (20.72, 2.33): the north end of the east crossing (OSM node
4600871814). The camera looks south across Shijō at Daiya's Shijō front.
Photo arm: c76c8058 reprojected with the column 1640 at the centre (about 111°),
pitch +10°, horizontal FOV 85°. Scratch view:
`artifacts/realism-01/value-test/cont/v-c76-arrive.jpg`. It shows Mitsui's corner
at the left, the east crossing, Daiya's ribbed Shijō front with its long canopy,
and Daiya's corner at the right.

## AR-1: "Upright lines" (a curious first-timer)

**EN (49 words)**
> Find the long front that faces Mitsui across Shijō. After Mitsui's small windows, this one is all upright lines: pale ribs climbing from the canopy, with tall strips of glass between them. Then drop your eye to the canopy itself, one long pale roof held out over the pavement.

**ZH**
> 找到隔着四条通、正对三井的那一长排楼面。看过三井一格一格的小窗，这一面全是竖线：浅色的竖肋从雨棚上方一路往上爬，中间夹着一条条细长的玻璃。再把视线放低，看那道雨棚——浅浅的一长条，从楼前伸出来，罩在人行道上方。

| Factual phrase | Source |
| --- | --- |
| the front facing Mitsui across Shijō is Daiya's | `city-packs/kyoto-shijo/places.json` → `kyoto-shijo-bldg-daiya` (line 78; lat 35.003232, south of the crossing) and `kyoto-shijo-bldg-mitsui` (line 3; lat 35.004094, north) |
| pale ribs, tall strips of glass between them | `experience/docs/facade-references.md` line 155 ("Pale vertical ribs surround tall dark glazing strips"); line 166 ("Daiya's Shijō face has the vertical stone/glass pattern"); visible in both arms (below) |
| a long pale canopy held out over the pavement | Visible in both arms; facade-references.md line 159 (Daiya close-up: "a warm curved soffit") |
| "After Mitsui's small windows" | Callback to remark A, not a new claim. **Optional:** it can be dropped if no references to A are wanted. |

**Visible**
- 3D (K): `arrive.jpg` (1440×900): ribs and glass x 385–880, y 0–290; canopy x 365–880, y 280–355.
- 3D (M): `render-study/intersection-day.png` (1200×750): Daiya Shijō face x 690–850, y 40–520, with its canopy at the base.
- Photo: c76c8058 SD: Daiya Shijō ribs x 1665–1788, y 286–486; canopy x 1559–1758, y 486–516; Mitsui's windows x 1378–1505, y 304–558.
- Limits: the glass reads blue (sky) in the photo and dark in 3D. The remark says only "glass".

## AR-2: "One neighbourhood, both kerbs" (street history) · recommended

**EN (59 words)**
> That crossing doesn't take you out of the neighbourhood: the two buildings at either end give the same name in their addresses, Naginataboko-chō. It's an old Kyoto pattern. After the Ōnin War of the late 1400s, a chō grew from the two rows of houses facing each other across one street, so the street was its middle, not its edge.

**ZH**
> 走过这条斑马线，你其实没有走出这个街坊：两头的两栋楼，地址里写着同一个町名——長刀鉾町。这是老京都的格局：十五世纪后期应仁之乱以后，隔着一条街、面对面的两排人家结成一个"町"。街道不是町的边界，而是它的正中间。

| Factual phrase | Source |
| --- | --- |
| the crossing links the two buildings | `street-context.json` → `crossings[osmId=465069430]`: path from (20.72, 2.33), Mitsui's Shijō front, to (20.81, −17.53), Daiya's, with `markings zebra` and `crossing traffic_signals`; `perspectives.js` `arrive` invitation |
| both addresses name Naginataboko-chō (長刀鉾町) | `places.json` line 23 (Mitsui, OSM `addr:quarter 長刀鉾町`) and line 98 (Daiya, same tag); lines 72 and 143 (`addressProvenance`). Primary: [Muromachi Building, 京都三井ビル](https://tm.muromachi.jp/estate/detail/kyoto-mitsui/) 「長刀鉾町8」; [Chitose, 京都ダイヤビル](https://www.chitosenet.co.jp/corporation/buildings/kyoto/) 「四条通烏丸東入　長刀鉾町10番地」 |
| after the Ōnin War (1467–77), a chō formed from the two rows of houses facing each other across a street | Kyoto City, 『京町家のいろは』 (publisher 京都市都市計画局 まち再生・創造推進室), [PDF](https://kyomachiya.city.kyoto.lg.jp/wp-content/uploads/2022/01/iroha.pdf), p. 5: 「応仁・文明の乱（1467～1477年）後の復興の中で、町は道路を挟む両側の家々で構成される両側町というコミュニティを形成していきました。」 |
| the street was its middle, not its edge | Same, p. 23: 「「町」の単位は、現在では通りに「囲まれた」空間となっていることが多いのですが、京都のような古いまちでは、通りを「挟んだ」両側の家々が「町」の単位になります。これを「両側町」と呼びます。」 |

The remark does not say that Naginataboko-chō itself dates from that period.
It says the pattern is old and that both addresses share the name, which the
records show.

**Visible**
- 3D (K): `arrive.jpg`: zebra crossing x 575–800, y 450–830; the far side (Daiya) at the top; the near kerb with the traveller x 0–720, y 680–900.
- 3D (M): `intersection-day.png`: crossing x 440–705, y 515–540, between Mitsui (left) and Daiya (right).
- Photo: c76c8058 SD: crossing stripes x 1535–1632, y 541–555; Mitsui x 1378–1505, y 304–558; Daiya x 1665–1898, y 286–538.
- The crossing is small in the photo (about 26 m away). The two facing fronts carry the point.

## AR-3: "Room to walk" (attention to everyday detail)

**EN (55 words)**
> Notice how much room the pavements have here. It wasn't always so. By October 2015 the city had cut Shijō from four traffic lanes to two, from this crossing east for just over a kilometre, and given the space to people on foot. In places the pavement came out up to twice as wide as before.

**ZH**
> 留意一下，这里的人行道有多宽敞。以前可不是这样：到 2015 年 10 月，市里把四条通从这个路口往东一千一百多米的一段，由四条车道收成两条，腾出的地方都给了走路的人；最宽处，人行道比原来宽了差不多一倍。

| Factual phrase | Source |
| --- | --- |
| four lanes to two, from Shijō–Karasuma east, about 1,120 m, road width unchanged | Kyoto City, 資料４「四条通の歩道拡幅について」, 第7回「歩いて楽しいまちなか戦略」推進会議, [PDF](https://www.city.kyoto.lg.jp/tokei/cmsfiles/contents/0000249/249761/04.pdf) p. 2: 「四条通（烏丸通～川端通間）で…４車線を２車線化し歩道を拡幅」「区域：四条烏丸～四条川端 約1,120ｍ」 |
| up to twice as wide | Same, p. 4: 「歩道の幅が最大で約２倍に拡大」 |
| completed by October 2015 | Kyoto City, 建設局決算の概要 (FY2015), [PDF](https://www.city.kyoto.lg.jp/gyozai/cmsfiles/contents/0000203/203701/2709.pdf): 「歩道拡幅工事の完了（平成 27 年 10 月）」 |
| gave the space to people on foot | Kyoto City press release, 2014-11-04, [PDF](https://www.city.kyoto.lg.jp/kotsu/cmsfiles/contents/0000176/176029/shijyoukakuhuku.pdf): 「歩道側車線のスペースを活用し，歩道を拡幅します」 |

**Visible**
- 3D (K): `arrive.jpg`: north pavement x 0–720, y 680–900; south pavement under the canopy x 365–880, y 280–420. The 3D road at the crossing has a single dashed centre line, so one lane each way, consistent with the change.
- 3D (M): `intersection-day.png`: both pavements and canopies along Shijō east (Mitsui side x 360–500, y 365–550).
- Photo: c76c8058 SD: south pavement under the canopy x 1560–1767, y 516–542.
- **Weakness:** 3D pavement widths are authored (facade-references.md, "display widths remain explicit authored choices"). Neither arm lets a viewer judge a change in width. Not recommended.

## Recommendation · `arrive`

**AR-2.** It suits the moment's title and invitation, which both ask the viewer
to find the crossing. It points at things visible in both arms: the crossing
and the two facing fronts. It repeats no façade observation from A or from the
Daiya moment. Every fact rests on Kyoto City publications, the building
managers' pages or repo OSM records.
**AR-1** is the alternative if the user wants every remark to be about looking,
like A. Drop its Mitsui clause if callbacks are unwanted.

---

# Moment `daiya-rhythm` ("A different rhythm")

3D position (23.8, 2.1), looking SSW at Daiya's corner (17, −22, 10 m).
Photo arm: c76c8058 reprojected with the column 1825 at the centre (about 144°),
pitch +12°, horizontal FOV 60°. Scratch view:
`artifacts/realism-01/value-test/cont/v-c76-daiya.jpg`. Closer alternative:
b01f572f with column 1800, pitch +14°, FOV 70°
(`cont/v-b01-daiya.jpg`). Both show the corner front with two round columns, a
cornice, an arched door at the foot, a clipped hedge, glass above, and ribbed
glass walls on both sides.

## D-1: "Two columns again" (street history) · recommended

**EN (58 words)**
> In 1925 the Mitsubishi Bank finished its Kyoto branch on this corner: granite walls, two columns on the front. In 1998 the Architectural Institute of Japan asked the bank to find a way to keep the building on site. Today's block dates from 2007. Look at its corner: a pale classical front, two columns again, glass straight above.

**ZH**
> 1925 年，三菱银行把京都分行盖在了这个街角：外墙贴着花岗岩，正面立着两根柱子。1998 年，日本建筑学会专门写信给银行，请它设法把这栋楼原地保留下来。你眼前这栋楼是 2007 年落成的。再看它的转角：一段浅色的古典立面，又是两根柱子，上面直接接着玻璃。

| Factual phrase | Source |
| --- | --- |
| Mitsubishi Bank Kyoto branch, finished 1925 | Architectural Institute of Japan (日本建築学会), 「東京三菱銀行京都支店の保存に関する要望書」 and 見解, 21 Oct 1998, [page](https://www.aij.or.jp/scripts/request/document/981021.htm): 「大正１３年３月に起工し，１４年１１月に竣工した，鉄筋コンクリート造３階建て」. Also [Mitsubishi Jisho Sekkei, 130th anniversary, 第6章](https://www.mjd.co.jp/130th/mukashiima06.html): 「三菱銀行京都支店（大正14年竣工）」 |
| on this corner | AIJ (same): 「四条烏丸の交差点の一角を占め」. Two OSM history boards stand at Daiya's chamfer: `places.json` → `kyoto-shijo-hist-bank-sign-1` (line 195, 旧三菱銀行京都支店の歴史継承, scene ≈ 16.5, −23.0) and `-sign-2` (line 245, 旧三菱銀行京都支店, ≈ 12.0, −27.6). Secondary: [THE GOLD ONLINE / 円満字洋介 guidebook excerpt](https://gentosha-go.com/articles/-/57925), caption 「京都ダイヤビル（旧三菱銀行 京都支店）1925年 桜井小太郎 京都市下京区四条通烏丸南東角」 |
| granite walls | AIJ: 「外壁には花崗岩を張り」 |
| two columns on the front | AIJ: 「正面の２本の柱が示す古典的な重厚さ」 |
| 1998, the institute asked the bank to find a way to keep it on site | AIJ letter to the bank's president: 「現地での保存活用のための方途をご検討いただけますようお願い申しあげる」 |
| today's block dates from 2007 | [Chitose, 京都ダイヤビル](https://www.chitosenet.co.jp/corporation/buildings/kyoto/): 竣工「2007年10月」; OSM `start_date 2007-10`, `places.json` line 98 |
| pale classical front, two columns, glass straight above | Visible (below); facade-references.md line 157 ("A classical columned feature occupies the intersection corner"), line 166 (planar feature on the northwest-facing diagonal) |

The remark does **not** say that the present corner keeps 1925 material
(Open issue 1). "Two columns again" states two things that are each sourced:
the old front had two columns, and the corner shows two columns now.

**Visible**
- 3D (K): `daiya-rhythm.jpg` (1440×900): entablature x 760–975, y 285–345; two columns x 780–925, y 340–600; arched door x 790–890, y 585–690; glass above x 765–980, y 0–280.
- 3D (M): `intersection-day.png`: corner front x 838–995, y 300–595; columns x 843–955, y 325–520.
- Photo: c76c8058 SD: corner front x 1780–1892, y 347–538; two columns x 1813–1866, y 377–463; glass above y 290–347. b01f572f SD: columns x 1714–1796, y 302–430.
- Both arms show exactly two round columns.

## D-2: "Read it from the ground up" (attention to everyday detail)

**EN (51 words)**
> Read this corner from the ground up: a clipped hedge, an arched door, two round columns, a heavy ledge across their tops. Right above the ledge, glass takes over. To either side, pale ribs climb the glass walls, plain and upright; only this narrow middle piece, facing the crossing, has columns.

**ZH**
> 从地面往上读这个转角：一道修剪整齐的绿篱，一扇拱门，两根圆柱，柱顶压着一道厚重的檐口。檐口一过，上面就全是玻璃。两侧的玻璃墙上，浅色竖肋一根根往上走，素素净净；只有正对路口的这窄窄一段，立着柱子。

| Factual phrase | Source |
| --- | --- |
| hedge in front of the corner | OSM hedge way 907059199, `street-context.json` → `hedges[0]` (path x 5.8–15.6, y −24.2…−14.6, along the chamfer); visible in both arms |
| arched door, two round columns, ledge, glass above | Visible in both arms; facade-references.md lines 155–157 |
| pale ribs on either side | facade-references.md line 155; visible on the Shijō face (left) and the Karasuma face (right) in both arms |
| the corner piece faces the crossing | `street-context.json` → `buildings[id=daiya].chamfer.outwardNormal` (−0.745, 0.667), which faces northwest toward the intersection |

**Visible**
- 3D (K): `daiya-rhythm.jpg`: hedge x 655–1000, y 760–890; door, columns and entablature as in D-1; Shijō ribs x 150–670, y 0–600; Karasuma ribs x 980–1150.
- Photo: c76c8058 SD: hedge x 1820–1906, y 516–534; arched door x 1831–1857, y 485–520; Shijō ribs x 1671–1762, y 314–475; Karasuma ribs from x 1900. b01f572f SD: door x 1728–1776, y 466–545; hedge x 1630–1757, y 520–555.
- The street tree is left out on purpose: it is bare in the February photos and in leaf in 3D.

## D-3: "A different answer" (a curious first-timer) · callback flagged

**EN (57 words)**
> Across Shijō from Mitsui, a second corner, and a different answer. No curve here: a flat pale front faces the crossing head-on. Two round columns, an arched door at their feet, a clipped hedge in front. Then, above a heavy ledge, nothing but glass, as if the old style had been cut off along one clean line.

**ZH**
> 隔着四条通，与三井相对的另一个转角，给出的是另一种答案。这里没有弧线：一段平平的浅色立面，正面朝着路口。两根圆柱并排站着，脚下一扇拱门，前面一道修剪整齐的绿篱。厚重的檐口往上，就只剩玻璃，像老样式在一条干净的线上被裁断了。

| Factual phrase | Source |
| --- | --- |
| across Shijō from Mitsui | `places.json` lines 3 and 78 (north and south of Shijō); gentosha excerpt 「三井の南向かい、東南角」 (secondary) |
| flat front facing the crossing | `street-context.json` Daiya chamfer, planar (facade-references.md line 166, "planar classical feature") |
| columns, door, hedge, ledge, glass | Visible; as in D-2 |
| "No curve here" | **Contrasts with A's curved corner.** It does not restate A, but it refers to A's observation. The user should confirm this is acceptable (rule 5). |

**Visible:** same coordinates as D-2.

## Recommendation · `daiya-rhythm`

**D-1.** It adds what neither A nor `arrive` gives: a dated story of the
corner, from primary sources (AIJ 1998, Mitsubishi Jisho Sekkei, the building
manager). It still ends in looking: "two columns again" sends the eye to
something both arms show identically. It avoids A's observation and the
unverified preservation claim.
**D-2** is the pure-looking fallback if the user prefers no history.

Suggested sequence: **A → AR-2 → D-1**. That is a first look, then a local
idea about the street, then the history of one corner.

---

## Checked and left out

| Item | Why it was cut |
| --- | --- |
| The Daiya corner **is** (or keeps) the 1925 façade | Secondary only: [into-the-world](https://into-the-world.com/kyoto-daiya-building/) 「旧建物の一部を取り込むことで、ファサード保存」; [建築パース.com](https://kenchiku-pers.com/photo/kyoto_daiya_building/) 「交差点側のファサード部分は保存」; [a blog quoting the on-site panel](https://manrayist.hateblo.jp/entry/2022/01/29/060000). The guidebook author warns 「壁面保存といってもほとんどが作り直し」 ([gentosha](https://gentosha-go.com/articles/-/57925)). No primary source found. |
| Architect 桜井小太郎 | Sourced (AIJ, MJD), but AIJ says the design began in 三菱合資会社地所部 and Sakurai's own office took it over. A one-name credit oversimplifies, and there was no room for the nuance. |
| Ten pilasters with Ionic capitals (1925) | Sourced (AIJ). Cut for length, and they cannot be checked against today's building. |
| 1925 and 2007 contractor (竹中工務店); 2007 building has B1/8F | Sourced (AIJ, Chitose). Not visible; a floor count invites checking. |
| Text of the two OSM history boards | Only the board names are recorded. A plaque may show in b01f572f (about x 1790–1810, y 512–520) but cannot be read, and it is not in 3D. |
| Preserved marble wainscot, photos and drawings on display | Interior claim (gentosha). Excluded by rule. |
| MUFG Kyoto branch, ATM, exchange counter at Daiya | Tenants and hours change (`public/content-evidence/operator-facts.json`). Excluded. |
| The Saki Matsuri procession starts at Shijō–Karasuma (Chitose page) | Schedule detail; not visible in February photos or 3D. |
| Terrace bus stops, 2005 counts (7,000 walkers vs 2,200 in cars) | Sourced (Kyoto City). Bus stops are not modelled; the count was taken at 四条堺町, not here. |
| Audible signal and tactile paving at the east crossing (OSM node 2737069286) | Still not visible: the crossing is 24–33 m from every licensed photo. |
| Karasuma-side arch row | Visible in all three photos and `intersection-day.png` (x 1025–1175, y 540–620), but not in `daiya-rhythm.jpg`. Usable only with camera option M. |
| "Shijō means Fourth Street" (Heian-kyō numbering) | No primary source found in this pass. |
| Daiya "completed 2010" (tenant blog) | Conflicts with Chitose and OSM (2007-10). 2007 used. |

## Open issues

1. **Is any 1925 fabric in Daiya's corner?** This is unverified (see above).
   D-1 is written to stay true either way. A primary source would let a later
   remark say "kept" or "rebuilt": the text of the on-site 歴史継承 board, an
   owner's or MUFG history page, or an architectural survey.
2. **"On this corner" for the 1925 bank.** AIJ says only "a corner of
   Shijō–Karasuma". The south-east corner rests on the OSM board names (repo),
   AIJ's account of a rebuild of the same branch, and the guidebook (secondary).
3. **Viewpoint gap.** No licensed photo exists from Shijō east of Karasuma.
   Option M, moving the 3D camera to c76c8058's position, is a **proposed
   change** to the two moments' camera positions and needs the user's approval.
   Option K keeps the cameras and accepts different vantages in the two arms.
4. **Photo artefacts.** c76c8058 shows the camera car's roof and a taxi at low
   pitch. b01f572f has sun flare over Daiya's upper Karasuma face. The photos
   date from February (bare tree), and the remarks avoid the tree.
5. **Chinese naming.** 長刀鉾町 is kept as written, as an official place name.
   三菱银行 and 日本建筑学会 are written as Chinese descriptive names. Under a
   strict reading of the rule they would be 三菱銀行 and 日本建築学会. The ZH
   remarks do not name either building, which avoids the existing 京都钻石大厦 /
   京都ダイヤビル inconsistency.
6. **Callbacks to Mitsui** (AR-1, D-3) assume participants saw A first (D14).
7. **Page copy.** The two moments' `invitation` and `fact` lines in
   `experience/src/content/perspectives.js` still frame the old studio
   remarks ("Follow the pale ribs upward…", "small loop"). They were not edited
   and may need aligning with the chosen remarks.
8. **New evidence bearing on remark A.** In 1998 AIJ wrote that historic
   buildings nearby had been torn down, naming 「三井銀行京都支店（現三井ビルディング）」
   among them. This is the first primary statement found on the Mitsui bank's
   fate. It does not rule out a reused fragment (TANIHATA: 「一部分を組込む」),
   but it weakens the earlier Candidate B's "columns older than the building".
   A's figurative "as if" is unaffected.
9. **AIJ page access.** The AIJ site answers plain HTTP clients with a WAF
   challenge. It was read through headless Chromium on 3 Dec 2026; the
   DOM copy is at `artifacts/realism-01/value-test/cont/web/aij-981021.dom.html`.
10. **Rights.** Reprojected crops of the CC BY-SA 4.0 panoramas are
    adaptations. Credit Irvin Chen / Panoramax Taiwan, state the change
    (reprojection and crop), and share alike. Web pages are cited as evidence
    only; none of their text or images belongs in the product.

## Sources (read 3 Dec 2026)

- 日本建築学会, 東京三菱銀行京都支店の保存に関する要望書 / 見解 (1998-10-21): https://www.aij.or.jp/scripts/request/document/981021.htm
- 三菱地所設計, 130TH ANNIVERSARY 第6章 大正の丸の内 桜井小太郎の時代: https://www.mjd.co.jp/130th/mukashiima06.html
- 千歳コーポレーション, 京都ダイヤビル: https://www.chitosenet.co.jp/corporation/buildings/kyoto/
- 室町建物, 京都三井ビル: https://tm.muromachi.jp/estate/detail/kyoto-mitsui/
- 京都市都市計画局, 『京町家のいろは』: https://kyomachiya.city.kyoto.lg.jp/wp-content/uploads/2022/01/iroha.pdf
- 京都市, 資料４ 四条通の歩道拡幅について: https://www.city.kyoto.lg.jp/tokei/cmsfiles/contents/0000249/249761/04.pdf
- 京都市, 四条通歩道拡幅工事の着手について (2014-11-04): https://www.city.kyoto.lg.jp/kotsu/cmsfiles/contents/0000176/176029/shijyoukakuhuku.pdf
- 京都市建設局, 決算の概要 (平成27年度): https://www.city.kyoto.lg.jp/gyozai/cmsfiles/contents/0000203/203701/2709.pdf
- Secondary (flagged): THE GOLD ONLINE / 円満字洋介 https://gentosha-go.com/articles/-/57925; into-the-world https://into-the-world.com/kyoto-daiya-building/; 建築パース.com https://kenchiku-pers.com/photo/kyoto_daiya_building/; manrayist blog https://manrayist.hateblo.jp/entry/2022/01/29/060000
- Repo: `city-packs/kyoto-shijo/places.json`, `experience/docs/facade-references.md`,
  `experience/public/content-evidence/street-context.json`, `experience/public/content-evidence/operator-facts.json`,
  `experience/src/content/perspectives.js`, `experience/evidence/realism-01/connector-source-intake/all-records.json.gz`,
  the three SD panoramas and their `.json.gz` records listed above.

Scratch files: `artifacts/realism-01/value-test/cont/`. That folder holds
`v-c76-arrive.jpg`, `v-c76-daiya.jpg`, `v-b01-daiya.jpg`, `v-a0-daiya.jpg`, the
`chk-*.png` coordinate checks, `persp.py` (the reprojection) and `v2p.py`
(view-to-panorama coordinates). Downloaded source PDFs are in `cont/web/`.
