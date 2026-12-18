# -*- coding: utf-8 -*-
"""サイトの全ページを作り直すスクリプト。
使い方:  python _tools/build.py   （サイトのフォルダで実行）
文章を直すときはこのファイルの中身を書き換えてから実行する。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://okinawa-lrmi.github.io/'
ORG = 'おきなわ長寿復興・医療イノベーション研究所'
ORG_WBR = 'おきなわ長寿復興・<wbr>医療イノベーション<wbr>研究所'  # 見出し用（折り返し位置つき）
ORG_FULL = '一般社団法人 ' + ORG
ZIP = '〒901-2214'
ADDR = '沖縄県宜野湾市我如古4-4-2 613'
TEL = '080-6485-5626'
MAIL = 'okinawa.lrmi@gmail.com'
DESC = ORG + 'では沖縄県における次世代の地域医療に関する事業、調査、政策提言、MICE事業を行っています。'


def enc(t):
    """迷惑メール対策としてメールアドレスを文字参照に変える"""
    return ''.join('&#%d;' % ord(c) for c in t)


MAIL_E = enc(MAIL)
MAILTO = enc('mailto:' + MAIL)
TEL_HREF = 'tel:' + TEL.replace('-', '')

# リンク欄・リンクページを出すかどうか（今は中身がないので隠している。True にすると復活する）
SHOW_LINKS = False

NAV = [
    ('index.html', 'トップページ'),
    ('facilities.html', '研究所案内'),
    ('plan.html', '受託案件'),
    ('news.html', '新着情報'),
    ('link.html', 'リンク'),
    ('contact.html', 'お問合せ'),
]

if not SHOW_LINKS:
    NAV = [n for n in NAV if n[0] != 'link.html']

# 新着情報（新しいものを上に書く）
# （日付, 表示用の日付, ページのファイル名, 見出し, 本文HTML）
NEWS = [
    ('2026-11-15', '2026.11.15', '20261115.html', 'Webサイトをリニューアルしました。',
     '<p>おきなわ長寿復興・医療イノベーション研究所のWebサイトをリニューアルしました。</p>'),
    ('2016-02-24', '2016.02.24', '20150320.html', '「医療情報利用推進セミナー」を開催します。',
     '<p>詳しくは<a href="content/files/20160224-075621.pdf">こちら</a>（PDF）</p>'),
    ('2015-03-19', '2015.03.19', '20150319.html', 'ウェブサイトを公開しました。',
     '<p>おきなわ長寿復興・医療イノベーション研究所のウェブサイトを公開しました。</p>'),
]

LINKS = [
    ('http://ganju-with-you.com/', 'がんじゅー With You　共同企業体',
     '情報通信技術を利用・活用することによって、高齢者の効率的な健康管理の実現、健康意識の改善、離島生活における不安の軽減が実現するかを検証しています。'),
    ('http://www.yuima-ru.med.u-ryukyu.ac.jp/', 'ゆい健康プロジェクト（健康行動実践モデル実証事業）',
     '学童と高齢者への食に対する情報提供と食事介入で地域の健康行動を向上させ、生活習慣病改善で沖縄県民の健康と長寿を促進することを目標としております。'),
]

FONTS = ('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;1,500'
         '&amp;family=Shippori+Mincho:wght@500;700&amp;display=swap')


# Google Search Console の所有確認コード（発行されたら content の値をここに入れる）
GOOGLE_VERIFY = ''
VERIFY = ('<meta name="google-site-verification" content="%s">\n' % GOOGLE_VERIFY) if GOOGLE_VERIFY else ''

# 検索エンジン向けの法人情報
ORG_JSONLD = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Organization","name":"%s","alternateName":"%s","url":"%s","logo":"%sassets/img/favicon.png","image":"%sassets/img/keyvisual.jpg","description":"%s","foundingDate":"2014-07-01","telephone":"+81-80-6485-5626","address":{"@type":"PostalAddress","postalCode":"901-2214","addressRegion":"沖縄県","addressLocality":"宜野湾市","streetAddress":"我如古4-4-2 613","addressCountry":"JP"}}
</script>
""" % (ORG_FULL, ORG, BASE, BASE, BASE, DESC)

PAGES = []   # サイトマップ用に、作ったページのアドレスを集める


def build_sitemap():
    import datetime
    today = datetime.date.today().isoformat()
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in PAGES:
        xml += '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, today)
    xml += '</urlset>\n'
    write('sitemap.xml', xml)
    write('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % BASE)


def head(title, desc, path):
    full = ORG_FULL if not title else title + '｜' + ORG_FULL
    url = BASE + ('' if path == 'index.html' else path)
    PAGES.append(url)
    return """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(full)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="website">
<meta property="og:locale" content="ja_JP">
<meta property="og:site_name" content="%(org)s">
<meta property="og:title" content="%(full)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta property="og:image" content="%(base)sassets/img/keyvisual.jpg">
<meta name="twitter:card" content="summary_large_image">
%(extra)s<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="%(fonts)s">
<link rel="stylesheet" href="assets/css/style.css">
</head>
""" % dict(full=full, desc=desc or DESC, url=url, org=ORG_FULL, base=BASE, fonts=FONTS,
           extra=(VERIFY + ORG_JSONLD) if path == 'index.html' else '')


def header(current, home=False):
    items = ''.join('<li><a href="%s"%s>%s</a></li>\n' % (h, ' aria-current="page"' if h == current else '', t)
                    for h, t in NAV)
    return """<body%s>
<header class="hd">
<div class="wrap">
<a class="brand" href="index.html"><small>一般社団法人</small><strong>%s</strong></a>
<button class="menu-btn" type="button" aria-controls="nav" aria-expanded="false">Menu</button>
<nav aria-label="メインメニュー">
<ul class="nav" id="nav">
%s</ul>
</nav>
</div>
</header>
""" % (' class="home"' if home else '', ORG_WBR, items)


def footer():
    return """<footer class="ft">
<div class="wrap">
<address><b>%s</b><span>%s %s</span><span>TEL：<a href="%s">%s</a></span><span>MAIL：<a href="%s">%s</a></span></address>
<p class="copy">Copyright &copy; %s. All rights reserved.</p>
</div>
</footer>
<script src="assets/js/site.js"></script>
</body>
</html>
""" % (ORG_FULL, ZIP, ADDR, TEL_HREF, TEL, MAILTO, MAIL_E, ORG_FULL)


def page(path, title, en, desc, body, crumbs=None):
    c = '<li><a href="index.html">トップページ</a></li>'
    for h, t in (crumbs or []):
        c += '<li><a href="%s">%s</a></li>' % (h, t)
    c += '<li>%s</li>' % title
    cur = crumbs[0][0] if crumbs else path
    html = head(title, desc, path) + header(cur) + '''<main>
<div class="wrap">
<ul class="crumbs">%s</ul>
<div class="page-hd">
<p class="en">%s</p>
<h1>%s</h1>
</div>
</div>
<div class="wrap page">
<div class="prose">
%s
</div>
</div>
</main>
''' % (c, en, title, body) + footer()
    write(path, html)


def write(path, html):
    with io.open(os.path.join(ROOT, path), 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    print('作成:', path)


def news_items(items):
    return ''.join('<li><time datetime="%s">%s</time><a href="%s">%s</a></li>\n' % n[:4] for n in items)


# ---------- トップページ ----------
def build_index():
    html = head('', DESC, 'index.html') + header('index.html', home=True) + """<main>
<section class="hero">
<div class="wrap">
<picture>
<source srcset="assets/img/keyvisual.webp" type="image/webp">
<img class="hero-art" src="assets/img/keyvisual.jpg" alt="気根を垂らしたガジュマルの大樹と、根元からのぞくキジムナー、ハイビスカス、遠くに島の見える海を描いた線画" width="1512" height="926">
</picture>
<div class="hero-text">
<p class="hero-sub">Okinawa LRMI</p>
<h1 class="hero-main"><span>沖縄県における</span><span>次世代の地域医療に関する</span><span>事業、調査、政策提言、</span><span>MICE事業を行っています。</span></h1>
<div class="hero-cta">
<a class="more" href="facilities.html">研究所案内</a>
<figure class="qr"><img src="assets/img/qr.svg" alt="このサイトのQRコード" width="80" height="80"><figcaption>スマートフォンで<br>ご覧いただけます</figcaption></figure>
</div>
</div>
</div>
</section>

<section class="newsbar">
<div class="wrap">
<div class="newsbar-hd">
<h2><span class="en">News</span><span class="ja">新着情報</span></h2>
<a class="more" href="news.html">すべて表示</a>
</div>
<ul class="news">
%s</ul>
<a class="more" href="news.html">すべて表示</a>
</div>
</section>
</main>
""" % news_items(NEWS[:3]) + footer()
    write('index.html', html)


# ---------- 研究所案内 ----------
# 所属・実績は Desktop の「所属調べ（2026年12月）.xlsx」から転載（2026-12-18）
AFF = {
    '牧野浩隆': '元沖縄県副知事',
    '大屋祐輔': '元 琉球大学 理事・副学長／元 琉球大学病院 病院長',
    '田名毅': '沖縄県医師会 会長',
    '又吉哲太郎': '沖縄大学 健康栄養学部 教授／学校法人新島学園 沖縄調理師専門学校 理事長',
    '玉城信光': '医療法人那覇西会 会長',
    '宮里達也': '北部地区医師会病院（前 沖縄県医師会 副会長）',
    '崎間敦': '琉球大学 保健管理センター 所長・教授',
    '東上里康司': '医療法人HSR 名嘉村クリニック',
    '横田勝彦': '兵庫医科大学 脳神経外科・災害救急医学講座 特別招聘教授',
    '岩淵成志': '琉球大学病院 心臓血管低侵襲治療センター 特命教授',
    '梅村武寛': '琉球大学大学院医学研究科 救急医学講座 教授',
    '奥村耕一郎': '琉球大学病院 シミュレーションセンター 特命教授',
    '白井こころ': '大阪大学大学院医学系研究科 特任准教授',
    '等々力英美': '琉球大学 医学部 客員研究員',
    '末吉未央': '元 琉球大学 秘書／株式会社沖縄コングレ MICEディレクター',
    '樽川智亜希': '株式会社沖縄コングレ MICEディレクター／雑誌・書籍編集者',
}

CAREER = [
    ('大屋祐輔', [(None, [
        '第43回日本高血圧学会総会 会長（2021年10月、沖縄）',
        '第28回日本心臓リハビリテーション学会学術集会 会長（2022年6月、沖縄コンベンションセンター）',
        '第112回日本循環器学会九州地方会 代表（2012年6月、沖縄コンベンションセンター）',
        '第55回全国大学保健管理研究集会 運営副委員長（2017年11月、沖縄コンベンションセンター）'])]),
    ('崎間敦', [(None, [
        '第43回日本高血圧学会総会（2021）・第55回全国大学保健管理研究集会（2017）・第25回日本健康教育学会（2016） 学会事務局長'])]),
    ('岩淵成志', [(None, [
        'ストラクチャークラブ・ジャパン ライブデモンストレーション2026 会長（2026年12月18〜19日、沖縄コンベンションセンター）',
        '第13回ストラクチャークラブ・ジャパン九州支部会 当番世話人（2024年6月22日、沖縄県医師会館）',
        '第38回日本心血管インターベンション治療学会（2025年1月、熊本）YIA審査員'])]),
    ('梅村武寛', [(None, [
        '日本集中治療医学会 第9回九州支部学術集会 会長（2025年6月14日、沖縄県市町村自治会館）',
        '第31回日本救急医学会九州地方会 副会長'])]),
    ('等々力英美', [(None, [
        '第17回九州農村医学会 学会長（2007年6月、沖縄県男女共同参画センター てぃるる）'])]),
    ('末吉未央', [
        ('琉球大学 秘書時代（主催担当）', [
            '第30回日本高血圧学会総会',
            '第43回日本高血圧学会総会',
            '第28回日本心臓リハビリテーション学会学術集会',
            '内科学会地方会、循環器学会九州地方会、日本リハビリテーション学会九州地方会、日本神経内科学会九州地方会（主担当）']),
        ('沖縄コングレ（主担当）', [
            '第20回日本クリティカルケア看護学会',
            '第61回日本外科学会九州地方会',
            '第28回日本IVF学会／第23回日本生殖看護学会',
            '第30回OPCAB学会',
            '東京HOCM IN OKINAWA',
            '第73回日本実験動物学会',
            '日本超音波医学会第36回九州地方会',
            '第31回日本救急医学会九州地方会',
            '第22回日仏整形外科学会'])]),
    ('樽川智亜希', [(None, [
        'G7広島サミット（第49回先進国首脳会議、2023年5月、広島）運営',
        '第24回日本RNA学会年会（2023年7月、那覇文化芸術劇場なはーと）主担当ディレクター',
        'ISDEIV2023 第30回真空中の放電と絶縁に関する国際シンポジウム（2023年6月、沖縄県市町村自治会館）演題担当ディレクター',
        'SWIM 2027 第29回塩水侵入国際会議（2027年6月、沖縄コンベンションセンター）主担当ディレクター',
        'ICEPE-ST 2027 第8回電力機器・開閉技術国際会議（2027年5〜6月、新潟コンベンションセンター）演題担当ディレクター',
        'ほか多数'])]),
]


def who(name):
    a = AFF.get(name)
    return name + ('<small>%s</small>' % a if a else '')


def people(rows):
    return '<ul class="people">\n' + ''.join('<li><span>%s</span><b>%s</b></li>\n' % (r, who(n)) for r, n in rows) + '</ul>'


def career():
    out = []
    for name, groups in CAREER:
        g = ''
        for title, items in groups:
            if title:
                g += '<p>%s</p>\n' % title
            g += '<ul>\n' + ''.join('<li>%s</li>\n' % i for i in items) + '</ul>\n'
        out.append('<div class="career-one"><h3>%s</h3>\n%s</div>' % (name, g))
    return '<div class="career">\n' + '\n'.join(out) + '\n</div>'


def build_facilities():
    officers = people([('業務執行理事', '大屋祐輔'), ('監事', '田名毅'), ('監事', '又吉哲太郎'),
                       ('理事', '玉城信光'), ('理事', '宮里達也')])
    members = people([('設立時社員', '崎間敦'), ('設立時社員', '東上里康司'), ('設立時社員', '又吉哲太郎'),
                      ('設立時社員', '横田勝彦'), ('社員', '岩淵成志'), ('社員', '梅村武寛'), ('社員', '奥村耕一郎'),
                      ('社員', '白井こころ'), ('社員', '等々力英美')])
    staff = people([('総務', '末吉未央'), ('システム・コーディネーター', '樽川智亜希')]).replace('class="people"', 'class="people people-wide"')
    body = '''<h2>代表挨拶</h2>
<p>一般社団法人おきなわ長寿復興・医療イノベーション研究所の理事を代表して、一言ご挨拶と本研究所開設の趣旨についてお話しいたします。</p>
<p>本研究所は、医療分野でのイノベーションとなる新技術の開発支援を通して、沖縄県の地域産業振興に貢献するという目的のもとに設立されました。</p>
<p>これまで、全国1位を誇ってきた男性の平均寿命が1990年に5位となり95年に4位、2000年に26位へ後退したいわゆる26ショックに続き、今年2月には女性の平均寿命も全国1位の座から陥落するという事態を迎え、県民の健康水準の低下が大きな社会的関心を集めているところです。県民の保健衛生の低下は、県民自身の生活はもちろんのこと、医療機関における業務負担の増大や、これまで健康長寿県のポジティブイメージの恩恵を被ってきた観光産業や食品産業への影響も懸念されます。</p>
<p>また、沖縄県の健康問題は日本本土を先取りしていると言われており、現在沖縄県が直面している医療課題は将来本土が直面するものと考えられます。そこで、沖縄県の医療をモデルに、将来の日本の医療を変えるような、新しい技術、サービスを開発していく。そして、（いつの日か、）再び長寿日本一を奪還する。そうした取り組みを県内の医療者、企業、大学、自治体、さらには中央官庁も一体となって支援していこうと考えております。</p>
<p>私は、医療分野においては専門ではありませんが、経験を生かして、これまで行政や産業界での経験を生かして、取り組む所存です。</p>
<p>ご助言、ご協力を頂けますようよろしくお願い申し上げます。</p>

<h2>事業内容</h2>
<ul class="list">
<li>地域医療情報に関する調査事業</li>
<li>離島医療における調査事業</li>
<li>医療機器開発に関する調査支援事業</li>
<li>地域医療における研究報告会・講習会の開催</li>
<li>医・工連携による地域産官学連携推進事業</li>
<li>関係省庁との情報交換と連携推進事業</li>
<li>ホームページやソーシャル・ネットワーキング・サービスによる情報配信</li>
<li>その他この法人の目的を達成するために必要な事業</li>
</ul>

<h2>研究所概要</h2>
<dl class="outline">
<div><dt>会社名</dt><dd>%s</dd></div>
<div><dt>代表理事</dt><dd><ul class="people"><li><b>牧野浩隆<small>元沖縄県副知事</small></b></li></ul></dd></div>
<div><dt>所在地</dt><dd>%s<br>%s</dd></div>
<div><dt>設立</dt><dd>2014年7月1日</dd></div>
<div><dt>資本金</dt><dd>0円</dd></div>
<div><dt>役員</dt><dd>
%s
</dd></div>
<div><dt>社員</dt><dd>
%s
</dd></div>
<div><dt>事務局</dt><dd>
%s
</dd></div>
<div><dt>学会運営の実績</dt><dd>
%s
</dd></div>
</dl>''' % (ORG_FULL, ZIP, ADDR, officers, members, staff, career())
    page('facilities.html', '研究所案内', 'About',
         ORG + 'の事業内容など、研究所のご案内をしています。', body)


# ---------- 受託案件 ----------
def build_plan():
    # 新しい案件を上に書く
    rows = [
        ('琉球歴史文化コンテンツ創出支援事業 / 御冠船ダイニング～日本遺産「守礼の心」でもてなす、琉球官邸料理を現代に再解釈する体験型コンテンツ創出事業～（令和8年～継続中）', []),
        ('遠隔医療連携構築支援事業 / 沖縄急性期疾患診療ネットワーク　次世代連携拡張事業（令和6年～継続中）', []),
        ('実験及び研究開発',
         ['Cutting Ballon評価試験（平成30年度）', 'ステント通過性評価試験（平成29年度）', 'ステント押し込み試験（平成29年度）']),
        ('医療データを用いた冠動脈の解析プログラム開発研究（平成29年度）',
         ['（理化学研究所共同研究）＊特許出願中']),
        ('血管モデルを利用するための製造技術の開発とその応用についての研究（平成29年度）',
         ['（理化学研究所共同研究）＊特許出願中']),
        ('心臓血管モデルの貸出及び心臓血管モデルを利用したワークショップの開催',
         ['（平成29年度）年5回開催', '（平成28年度）年3回開催']),
        ('再生医療サミット（平成28年度）', []),
        ('沖縄医療産業競争力強化事業（平成27年度～平成29年度）', []),
        ('再生医療・細胞治療の臨床応用に向けた共同研究体制事業（平成27年度）', []),
        ('健康情報コンサルティング（平成26年度）（沖縄県市町村職員組合検診データ解析）', []),
        ('医療情報プロジェクトコンサルティング（平成26年度）', []),
        ('ICT利活用した離島高齢者見守り実証事業　がんじゅーWithYouプロジェクト（平成26～平成28年度）', []),
        ('地域新成長創出促進事業/沖縄医工連携等創出ネットワーク形成事業（平成25年度）', []),
    ]
    li = ''
    for t, sub in rows:
        s = ('\n<ul>\n' + ''.join('<li>%s</li>\n' % x for x in sub) + '</ul>\n') if sub else ''
        li += '<li>%s%s</li>\n' % (t, s)
    page('plan.html', '受託案件', 'Projects',
         ORG + 'がこれまでに受託した事業・研究開発の一覧です。', '<ul class="list">\n%s</ul>' % li)


# ---------- 新着情報 ----------
def build_news():
    page('news.html', '新着情報', 'News',
         ORG + 'の新着情報を一覧でご覧いただけます。', '<ul class="news">\n%s</ul>' % news_items(NEWS))
    back = '\n<p class="back"><a class="more" href="news.html">新着情報一覧</a></p>'
    for iso, shown, path, title, body in NEWS:
        page(path, title, 'News', title, '<p class="post-date">%s</p>\n%s' % (shown, body) + back,
             [('news.html', '新着情報')])


# ---------- リンク ----------
def build_link():
    li = ''.join('<li><a href="%s">%s</a><p>%s</p><small>%s</small></li>\n' % (u, t, d, u) for u, t, d in LINKS)
    page('link.html', 'リンク', 'Links', ORG + 'のおすすめサイトをご紹介します。',
         '<ul class="linklist">\n%s</ul>' % li)


# ---------- お問合せ ----------
def build_contact():
    body = '''<p>ご質問、お問合せは、お電話またはメールにてお気軽にお問い合わせ下さい。</p>
<dl class="contact">
<div><dt>住所</dt><dd class="addr">%s<br>%s</dd></div>
<div><dt>お電話</dt><dd><a href="%s">%s</a></dd></div>
<div><dt>メール</dt><dd><a href="%s">%s</a></dd></div>
</dl>''' % (ZIP, ADDR, TEL_HREF, TEL, MAILTO, MAIL_E)
    page('contact.html', 'お問合せ', 'Contact',
         'お電話かメールで、' + ORG + 'へのお問合せいただけます。', body)


if __name__ == '__main__':
    build_index()
    build_facilities()
    build_plan()
    build_news()
    if SHOW_LINKS:
        build_link()
    build_contact()
    build_sitemap()
