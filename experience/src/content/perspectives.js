// R27 价值测试内容：三段短评均由 AI 导览撰写（决定 D11、D15–D17），不是旅行者投稿或到访记录。
// 短评与事实行只使用已核对的来源：OpenStreetMap、物业管理方页面、日本建筑学会 1998 年保存要望书、
// 京都市《京町家のいろは》，以及 Panoramax 授权照片（Irvin Chen / Panoramax Taiwan，CC BY-SA 4.0）。
// 顺序（D14）：先单独呈现三井转角（短评 A），之后才可能提供横道与钻石大厦两段。
// 位置、视线与 mapPin 暂沿用旧的阅读点；与照片视点对齐的相机由 K5 处理（D18）。
const l = (en, zh) => ({ en, zh });

export const PERSPECTIVE_CHAPTER = {
  id: 'kyoto-looking-closer',
  version: 2,
  title: l('Across the street, look again', '隔着一条街，再看一眼'),
  intro: l(
    'Start with one building at Shijō–Karasuma and a short note from an AI guide.',
    '从四条乌丸的一栋楼看起，读一段 AI 导览写下的短评。',
  ),
  author: l('Written by an AI guide', '由 AI 导览撰写'),
  sample: true,
};

const panoramax = (id, collection, date) => ({
  label: `Panoramax · Irvin Chen / Panoramax Taiwan · ${date} · CC BY-SA 4.0`,
  url: `https://api.panoramax.xyz/api/collections/${collection}/items/${id}`,
});
const osmMitsui = { label: 'OpenStreetMap · Kyoto Mitsui Building', url: 'https://www.openstreetmap.org/way/205732558' };
const osmDaiya = { label: 'OpenStreetMap · Kyoto Daiya Building', url: 'https://www.openstreetmap.org/way/205732536' };

export const MOMENTS = [
  {
    id: 'mitsui-rhythm',
    title: l('The spaces between the windows', '窗与窗之间'),
    invitation: l(
      'Look across the crossing to the far corner. Take in the whole building before you read the note.',
      '望向路口对面的转角。先把整栋楼看一遍，再读这段短评。',
    ),
    remark: l(
      'Look across Shijō–Karasuma at the far corner. A tall pale wall, ruled into squares and dotted with small dark windows in tidy rows. Then, low on the corner, the grid breaks off and a curved front of tall columns takes over, as if a smaller, older building had been tucked into the corner.',
      '隔着四条乌丸望向对面的街角：浅色的墙面被划成一格一格，嵌满小小的深色窗，排得整整齐齐。可到了底下几层，格子忽然断开，换成一段弧形的立面，几根高高的柱子立在那里——像是有一栋更小、更老的房子，被塞进了墙角。',
    ),
    fact: l(
      'The Kyoto Mitsui Building was completed in September 1984, according to its building manager and OpenStreetMap. The guide wrote the note from the licensed street photograph credited below; the view on this page is not that photograph.',
      '据物业管理方与 OpenStreetMap，京都三井大厦于 1984 年 9 月竣工。导览根据下方署名的授权街景照片写下这段短评；本页的画面并不是那张照片。',
    ),
    position: { x: 24.7, y: -18.5 },
    lookAt: { x: 20, y: 6.5, height: 11 },
    camera: { azimuth: -0.4, polar: 1.05, distance: 36 },
    mapPin: { x: 119, y: 109 },
    image: 'perspectives/mitsui-rhythm.jpg',
    imageAlt: l(
      'Illustrated view across Shijō toward Mitsui’s pale walls, separate dark windows and curved corner.',
      '隔着四条通看三井大厦的场景示意图：浅色墙面、独立深色窗格与弧形转角。',
    ),
    sources: [
      panoramax('8fa8dca2-39b0-4a49-9a2f-f61fe86354e7', 'cf65c61d-2a42-452d-8095-a1daee44e6a9', '17 Feb 2026'),
      { label: 'Muromachi Building · Kyoto Mitsui Building', url: 'https://tm.muromachi.jp/estate/detail/kyoto-mitsui/' },
      osmMitsui,
    ],
  },
  {
    id: 'arrive',
    title: l('One street, two sides', '一条街，两侧风景'),
    invitation: l(
      'Look along the crossing that joins the two buildings on either side of Shijō Street.',
      '看看这条斑马线：它连起四条通两侧的两栋楼。',
    ),
    remark: l(
      'That crossing doesn’t take you out of the neighbourhood: the two buildings at either end give the same name in their addresses, Naginataboko-chō. It’s an old Kyoto pattern. After the Ōnin War of the late 1400s, a chō grew from the two rows of houses facing each other across one street, so the street was its middle, not its edge.',
      '走过这条斑马线，你其实没有走出这个街坊：两头的两栋楼，地址里写着同一个町名——長刀鉾町。这是老京都的格局：十五世纪后期应仁之乱以后，隔着一条街、面对面的两排人家结成一个“町”。街道不是町的边界，而是它的正中间。',
    ),
    fact: l(
      'OpenStreetMap and both building managers give the same quarter, Naginataboko-chō, in the addresses of the Kyoto Mitsui and Kyoto Daiya buildings. Kyoto City’s machiya guide describes the ryōgawa-machi: houses on both sides of one street forming a single chō.',
      'OpenStreetMap 与两栋楼的物业管理方都把京都三井大厦和京都钻石大厦的地址写在同一个町：長刀鉾町。京都市的町家指南介绍了“両側町”：一条街两侧的人家共同组成一个町。',
    ),
    position: { x: 20.721, y: 2.33 },
    lookAt: { x: 20.721, y: -8.99, height: 4 },
    camera: { azimuth: 3.361593, polar: 1.05, distance: 32 },
    mapPin: { x: 70, y: 56 },
    image: 'perspectives/arrive.jpg',
    imageAlt: l(
      'Illustrated Kyoto street scene looking across the crossing toward the opposite building.',
      '京都街景的场景示意图：沿横道望向街对面的建筑。',
    ),
    sources: [
      panoramax('c76c8058-9bb1-48dc-9ac9-8b5a17deaa4e', '8f84abce-001a-4cb7-97f1-2b99b0aa27f1', '19 Feb 2026'),
      osmMitsui,
      osmDaiya,
      { label: 'Kyoto City · 京町家のいろは (PDF)', url: 'https://kyomachiya.city.kyoto.lg.jp/wp-content/uploads/2022/01/iroha.pdf' },
      { label: 'OpenStreetMap · crossing', url: 'https://www.openstreetmap.org/node/2737069286' },
    ],
  },
  {
    id: 'daiya-rhythm',
    title: l('Two columns, again', '又是两根柱子'),
    invitation: l(
      'Look across at the Daiya building’s corner, low down where it meets the street.',
      '望向钻石大厦的转角，看看它贴近街面的那一段。',
    ),
    remark: l(
      'In 1925 the Mitsubishi Bank finished its Kyoto branch on this corner: granite walls, two columns on the front. In 1998 the Architectural Institute of Japan asked the bank to find a way to keep the building on site. Today’s block dates from 2007. Look at its corner: a pale classical front, two columns again, glass straight above.',
      '1925 年，三菱银行把京都分行盖在了这个街角：外墙贴着花岗岩，正面立着两根柱子。1998 年，日本建筑学会专门写信给银行，请它设法把这栋楼原地保留下来。你眼前这栋楼是 2007 年落成的。再看它的转角：一段浅色的古典立面，又是两根柱子，上面直接接着玻璃。',
    ),
    fact: l(
      'The Architectural Institute of Japan’s 1998 request records the bank’s completion in November 1925, its granite facing and its two front columns. The present Kyoto Daiya Building was completed in October 2007, according to its building manager and OpenStreetMap.',
      '日本建筑学会 1998 年的保存要望书记载：该银行于 1925 年 11 月竣工，外墙贴花岗岩，正面有两根柱子。据物业管理方与 OpenStreetMap，现在的京都钻石大厦于 2007 年 10 月竣工。',
    ),
    position: { x: 23.8, y: 2.1 },
    lookAt: { x: 17, y: -22, height: 10 },
    camera: { azimuth: 3.541593, polar: 1.05, distance: 36 },
    mapPin: { x: 109, y: 56 },
    image: 'perspectives/daiya-rhythm.jpg',
    imageAlt: l(
      'Illustrated view across Shijō toward Daiya’s vertical façade pattern and intersection corner.',
      '隔着四条通看钻石大厦的场景示意图：竖向立面纹理与路口转角。',
    ),
    sources: [
      panoramax('c76c8058-9bb1-48dc-9ac9-8b5a17deaa4e', '8f84abce-001a-4cb7-97f1-2b99b0aa27f1', '19 Feb 2026'),
      { label: 'Architectural Institute of Japan · preservation request · 1998', url: 'https://www.aij.or.jp/scripts/request/document/981021.htm' },
      { label: 'Chitose · Kyoto Daiya Building', url: 'https://www.chitosenet.co.jp/corporation/buildings/kyoto/' },
      osmDaiya,
    ],
  },
];
