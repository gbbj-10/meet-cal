# -*- coding: utf-8 -*-
"""/iljin/ — 오늘의 일진.

날마다 내용이 바뀌는 유일한 페이지입니다. 같은 사람이 내일 또 올 이유를 만드는 곳이라
따로 뒀습니다. 운세 API 를 쓰지 않고 만세력을 직접 계산합니다.

날짜가 바뀌는 문제를 두 겹으로 막습니다.
  1) 빌드할 때 오늘 일진을 HTML 에 **미리 박아 둡니다** — 크롤러와 자바스크립트가
     막힌 사람이 보는 내용이고, 깃허브 액션이 매일 새벽에 다시 빌드합니다.
  2) 브라우저에서 방문자의 오늘 날짜로 **다시 계산해 덮어씁니다** — 빌드가 하루 밀려도
     화면에 보이는 값은 언제나 맞습니다.

일주(日柱)는 60갑자가 하루에 하나씩 도는 것이라 자정에 바뀝니다.
계산 기준일은 data/saju-calculator.js 와 같습니다 (1900-02-20 = 갑자일, 2026-12-31 고침 — 예전 1900-01-31 은 실제 갑진일).
"""
import brand
import coupang   # 애드센스 칸 → 쿠팡파트너스 배너 (2026-10-25)
import datetime
import html

SITE_ROOT = 'https://meetcal.co.kr'

GAN = ['갑', '을', '병', '정', '무', '기', '경', '신', '임', '계']
ZHI = ['자', '축', '인', '묘', '진', '사', '오', '미', '신', '유', '술', '해']
GANH = '甲乙丙丁戊己庚辛壬癸'
ZHIH = '子丑寅卯辰巳午未申酉戌亥'
GANE = ['목', '목', '화', '화', '토', '토', '금', '금', '수', '수']
ZHIE = ['수', '토', '목', '목', '토', '화', '화', '토', '금', '금', '토', '수']
HJ = {'목': '木', '화': '火', '토': '土', '금': '金', '수': '水'}
COL = {'목': '#4fb95f', '화': '#e8483c', '토': '#ffd93d', '금': '#8e9bb0', '수': '#3f8fe0'}
BASE = datetime.date(1900, 2, 20)          # 갑자일 (1900-01-31 은 갑진일)
WD = ['월', '화', '수', '목', '금', '토', '일']


def pillar(d):
    """그 날의 (천간 인덱스, 지지 인덱스). 기준일에서 며칠 지났는지 세면 끝이다."""
    n = (d - BASE).days
    return n % 10, n % 12


def kst_today():
    """빌드는 UTC 에서 돌 수 있으므로 한국 날짜를 직접 만든다."""
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()


def week_rows(today):
    rows = ''
    for i in range(7):
        d = today + datetime.timedelta(days=i)
        a, b = pillar(d)
        cls = ' class="now"' if i == 0 else ''
        rows += ('<tr' + cls + '>'
                 f'<td>{d.month}/{d.day} <span class="wd">{WD[d.weekday()]}</span></td>'
                 f'<td class="gz">{GANH[a]}{ZHIH[b]}</td>'
                 f'<td>{GAN[a]}{ZHI[b]}</td>'
                 f'<td><i style="background:{COL[GANE[a]]}">{HJ[GANE[a]]}</i>'
                 f'<i style="background:{COL[ZHIE[b]]}">{HJ[ZHIE[b]]}</i></td></tr>')
    return rows


def render(ga_snippet, ad_client, ad_slot):
    today = kst_today()
    gi, zi = pillar(today)
    ge, ze = GANE[gi], ZHIE[zi]

    desc = (f'오늘({today.month}월 {today.day}일)의 일진은 {GAN[gi]}{ZHI[zi]}'
            f'({GANH[gi]}{ZHIH[zi]}), 천간은 {ge} 지지는 {ze}입니다. '
            '운세 API 없이 만세력을 직접 계산해 매일 갱신합니다.')

    page = PAGE
    for k, v in (
        ('__MARK__', brand.MARK), ('__HEAD__', brand.HEAD), ('__MKCSS__', brand.CSS),
        ('__ROOT__', SITE_ROOT),
        ('__DESC__', html.escape(desc, quote=True)),
        ('__GA__', ga_snippet),
        ('__ADCLIENT__', ad_client),
        ('__ADSLOT__', ad_slot),
        ('__DATE__', f'{today.year}년 {today.month}월 {today.day}일 {WD[today.weekday()]}요일'),
        ('__GH__', GANH[gi]), ('__ZH__', ZHIH[zi]),
        ('__GK__', GAN[gi]), ('__ZK__', ZHI[zi]),
        ('__GE__', ge), ('__ZE__', ze),
        ('__GEH__', HJ[ge]), ('__ZEH__', HJ[ze]),
        ('__GCOL__', COL[ge]), ('__ZCOL__', COL[ze]),
        ('__ROWS__', week_rows(today)),
    ):
        page = page.replace(k, v)
    return coupang.swap(page)


PAGE = r"""<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0d1119">
__HEAD__
<meta name="color-scheme" content="dark">
<title>오늘의 기운 — 오늘의 일진을 매일 계산해 올립니다 | 포포즈</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="__ROOT__/iljin/">
<meta property="og:type" content="website">
<meta property="og:title" content="오늘의 기운">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="__ROOT__/iljin/">
<meta property="og:image" content="__ROOT__/ohaeng/img/og-ohaeng.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="__ROOT__/ohaeng/img/og-ohaeng.png">
__GA__
<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=__ADCLIENT__"></script>
<style>
:root{--ink:#e9eef6;--mut:#96a3b6;--dim:#6b7789;--line:#242d3d;--bg:#0d1119;--soft:#151b26;
      --pan:#151b26;--acc:#5b9bf0}
::selection{background:#1e3a5f;color:#e9eef6}
::-webkit-scrollbar{width:11px;height:11px}
::-webkit-scrollbar-track{background:#0d1119}
::-webkit-scrollbar-thumb{background:#2b3546;border-radius:6px}
input,select,textarea,button{color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);line-height:1.75;
 font-family:"Pretendard","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
 font-size:17px;word-break:keep-all;overflow-wrap:break-word}
a{color:var(--acc)}
.wrap{max-width:720px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);padding:16px 0}
header.site .wrap{display:flex;align-items:center;gap:14px}
header.site .nm{font-weight:800;font-size:19px;color:var(--ink);text-decoration:none;
  letter-spacing:-.02em;display:flex;align-items:center;gap:9px}
__MKCSS__
header.site .tl{font-size:12.5px;color:var(--dim);margin-left:-4px}
header.site nav{margin-left:auto;display:flex;gap:15px;flex-wrap:wrap}
header.site nav a{font-size:14.5px;color:var(--mut);text-decoration:none}
header.site nav a[aria-current]{color:var(--ink);font-weight:700}
header.site nav a.hl{color:var(--to);font-weight:700}

.dt{margin:34px 0 4px;text-align:center;color:var(--mut);font-size:15px}
h1{font-size:28px;margin:0 0 20px;text-align:center;letter-spacing:-.02em}
.card{border:1px solid var(--line);border-radius:18px;background:var(--soft);
  padding:24px 20px 22px;text-align:center}
.gzrow{display:flex;justify-content:center;gap:12px}
.gzc{background:var(--pan);border:1px solid var(--line);border-radius:14px;
  padding:14px 10px 12px;width:132px}
.gzc .k{font-size:11.5px;letter-spacing:.06em;color:var(--dim)}
.gzc .hj{font-size:54px;line-height:1.1;font-weight:700;margin:2px 0 0;
  font-family:"Noto Serif KR","Apple SD Gothic Neo",serif}
.gzc .kr{font-size:14px;color:var(--mut)}
.gzc .el{display:inline-block;margin-top:7px;padding:2px 10px;border-radius:11px;
  font-size:12.5px;font-weight:700;color:#fff}
.line{margin:18px 0 0;font-size:16.5px;font-weight:700}
.sub{margin:6px 0 0;color:var(--mut);font-size:14.5px;line-height:1.7}

h2{font-size:20px;margin:48px 0 8px;letter-spacing:-.01em}
h2 + p.lead{margin:0 0 16px;color:var(--mut);font-size:14.5px}

.tool{border:1px solid var(--line);border-radius:16px;padding:20px 18px 22px;background:var(--soft)}
.frow{display:flex;gap:8px;flex-wrap:wrap}
.frow .f{flex:1 1 92px;min-width:0}
.frow .f span{display:block;font-size:12.5px;color:var(--dim);margin-bottom:5px}
.tool input,.tool select{width:100%;padding:11px 10px;border:1px solid #2b3546;border-radius:9px;
  background:var(--pan);color:var(--ink);font:inherit;font-size:16px}
.go{width:100%;margin-top:14px;padding:15px;border:0;border-radius:11px;background:var(--acc);
  color:#08101c;font:inherit;font-size:16.5px;font-weight:700;cursor:pointer}
.go:hover{background:#7db1f6}
.me{display:flex;align-items:center;gap:15px;margin-top:20px;padding:15px;
  border:1px solid var(--line);border-radius:14px;background:var(--pan)}
.me img{width:82px;height:82px;object-fit:contain;flex:none}
.me .k{font-size:12.5px;color:var(--dim);letter-spacing:.04em}
.me .t{font-size:18px;font-weight:800;margin:2px 0 3px}
.me .d{font-size:14px;color:var(--mut);line-height:1.65}
.rel{margin-top:12px;border:1px solid var(--line);border-radius:13px;background:var(--pan);
  padding:14px 16px}
.rel .h{display:flex;align-items:center;gap:8px;font-weight:700;font-size:15.5px}
.rel .h i{font-style:normal;width:22px;height:22px;border-radius:50%;color:#fff;
  display:grid;place-items:center;font-size:13px;font-weight:800;flex:none;
  font-family:"Noto Serif KR",serif}
.rel .b{margin:7px 0 0;font-size:14.5px;color:var(--mut);line-height:1.72}
.rel .tag{font-size:12.5px;color:var(--dim);margin-left:auto;font-weight:400}

.cad{margin:30px 0 8px;padding-top:16px;border-top:1px dashed #2b3546}
.cad-l{font-size:11px;letter-spacing:.06em;color:var(--dim);margin-bottom:8px}
.cad:has(ins[data-ad-status="unfilled"]){display:none}
.cad ins.adsbygoogle[data-ad-status="unfilled"]{display:none}

table.wk{width:100%;border-collapse:collapse;font-size:15px}
table.wk th,table.wk td{padding:10px 8px;border-bottom:1px solid var(--line);text-align:left}
table.wk th{font-size:12.5px;color:var(--dim);font-weight:600;letter-spacing:.03em}
table.wk td.gz{font-family:"Noto Serif KR",serif;font-size:19px;font-weight:700}
table.wk .wd{color:var(--dim);font-size:13px}
table.wk tr.now td{background:#151f2e;font-weight:700}
table.wk i{font-style:normal;display:inline-grid;place-items:center;width:22px;height:22px;
  border-radius:50%;color:#fff;font-size:12px;font-weight:700;margin-right:4px;
  font-family:"Noto Serif KR",serif}

.note{margin-top:14px;padding:13px 15px;border-left:3px solid var(--acc);background:#151f2e;
  border-radius:0 9px 9px 0;font-size:14.5px;line-height:1.72}
.how{font-size:14.5px;color:var(--mut);line-height:1.8}
.tile{display:block;margin-top:12px;padding:16px 18px;border:1px solid var(--line);
  border-radius:13px;text-decoration:none;color:inherit;background:var(--soft)}
.tile .k{display:block;font-size:12px;color:var(--dim);letter-spacing:.04em}
.tile .t{display:block;font-weight:700;margin-top:3px;font-size:16.5px}
.tile .d{display:block;font-size:13.5px;color:var(--mut);margin-top:3px}
.disc{margin-top:40px;font-size:13px;color:var(--dim);line-height:1.7}
footer.site{margin-top:44px;border-top:1px solid var(--line);padding:22px 0 40px;
  font-size:13px;color:var(--dim)}
footer.site a{color:var(--mut);text-decoration:none;margin-right:14px}
@media(max-width:560px){header.site .tl{display:none}}
@media(max-width:430px){
  h1{font-size:24px} .gzc{width:calc(50% - 6px)} .gzc .hj{font-size:46px}
  .me img{width:68px;height:68px}
}
</style>
</head><body>

<header class="site"><div class="wrap">
  <a class="nm" href="/">__MARK__포포즈</a><span class="tl">오행 댕댕이 키우기</span>
  <nav><a href="/map/">선택목록</a><a href="/ohaeng/">사주 이야기</a><span data-fp-chip></span></nav>
</div></header>

<main class="wrap">
  <p class="dt" id="dt">__DATE__</p>
  <h1>오늘의 기운</h1>

  <div class="card">
    <div class="gzrow">
      <div class="gzc"><div class="k">천간</div><div class="hj" id="gh">__GH__</div>
        <div class="kr" id="gk">__GK__</div>
        <span class="el" id="gel" style="background:__GCOL__">__GE__ __GEH__</span></div>
      <div class="gzc"><div class="k">지지</div><div class="hj" id="zh">__ZH__</div>
        <div class="kr" id="zk">__ZK__</div>
        <span class="el" id="zel" style="background:__ZCOL__">__ZE__ __ZEH__</span></div>
    </div>
    <p class="line" id="line"></p>
    <p class="sub">일주(日柱)는 60갑자가 하루에 하나씩 도는 것입니다. 자정에 바뀝니다.</p>
  </div>

  <h2>오늘 기운이 나와 맞나</h2>
  <p class="lead">생년월일을 넣으면 내 오행과 오늘 기운의 관계를 짚어 드립니다.</p>
  <div class="tool">
    <div class="frow">
      <label class="f"><span>연도</span><input type="number" id="y" min="1900" max="2100" value="1995" inputmode="numeric"></label>
      <label class="f"><span>월</span><select id="m"></select></label>
      <label class="f"><span>일</span><select id="d"></select></label>
      <label class="f"><span>태어난 시각</span><select id="h"></select></label>
    </div>
    <button class="go" id="go">오늘 나와 맞는지 보기</button>

    <div id="out" hidden>
      <div class="me">
        <img id="me-img" alt="" width="82" height="82">
        <div><div class="k">내 대표 속성</div>
          <div class="t" id="me-t"></div><div class="d" id="me-d"></div></div>
      </div>
      <div id="rels"></div>
      <div class="note">전통 해석에서 상생(生)과 상극(剋)을 어떻게 보는지 옮긴 것입니다.
        맞고 틀림을 가리는 통계가 아닙니다.</div>
      <div class="cad">
        <div class="cad-l">광고</div>
        <ins class="adsbygoogle" style="display:block"
             data-ad-client="__ADCLIENT__" data-ad-slot="__ADSLOT__"
             data-ad-format="auto" data-full-width-responsive="true"></ins>
      </div>
    </div>
  </div>

  <h2>앞으로 7일</h2>
  <p class="lead">같은 방식으로 미리 계산해 둔 것입니다.</p>
  <table class="wk"><thead><tr><th>날짜</th><th>기운</th><th>읽기</th><th>오행</th></tr></thead>
  <tbody id="wk">__ROWS__</tbody></table>

  <h2>어떻게 계산했나</h2>
  <p class="how">갑·을·병·정… 열 개의 천간과 자·축·인·묘… 열두 개의 지지를 짝지으면
  60가지가 나옵니다. 이 60갑자가 하루에 하나씩 순서대로 돕니다. 그래서 어느 하루의 일진을
  알면 그 앞뒤 모든 날을 셈으로 구할 수 있습니다. 이 페이지는 <b>1900년 2월 20일을 갑자일</b>로
  두고 거기서 며칠이 지났는지 세는 방식으로 계산합니다 — 사이트의 사주 계산기와 같은
  기준입니다. 운세 API 를 부르지 않고 직접 셉니다.</p>

  <a class="tile" href="/" data-cta="iljin_to_hub">
    <span class="k">사주각</span><span class="t">내 오행 캐릭터 생성</span>
    <span class="d">생년월일시로 사주 여덟 글자와 내 속성을 봅니다 &rarr;</span></a>
  <a class="tile" href="/ohaeng/" data-cta="iljin_to_blog">
    <span class="k">십간의 기록</span><span class="t">사주 이야기</span>
    <span class="d">26만 명분을 직접 세어 본 오행 통계 &rarr;</span></a>

  <p class="disc">사주 해석은 통계적 사실이 아니라 전통 해석입니다. 재미로 봐 주세요.
  일진 자체는 계산 결과라 누가 세어도 같습니다.</p>
</main>

<footer class="site"><div class="wrap">
  <a href="/">처음으로</a><a href="/map/">선택목록</a><a href="/hunt/">사냥터</a><a href="/gunghap/">궁합소</a><a href="/ohaeng/">사주 이야기</a><a href="/love/">이성 조건 계산기</a><a href="/about/">소개·문의</a><a href="/privacy/">개인정보처리방침</a>
</div></footer>

<script src="/ohaeng/data/saju-calculator.js"></script>
<script>
(function(){
var $=function(i){return document.getElementById(i)};
var _GAN=['갑','을','병','정','무','기','경','신','임','계'];
var _ZHI=['자','축','인','묘','진','사','오','미','신','유','술','해'];
var _GANH='甲乙丙丁戊己庚辛壬癸', _ZHIH='子丑寅卯辰巳午未申酉戌亥';
var _GANE=['목','목','화','화','토','토','금','금','수','수'];
var _ZHIE=['수','토','목','목','토','화','화','토','금','금','토','수'];
var HJ={'목':'木','화':'火','토':'土','금':'金','수':'水'};
var COL={'목':'#4fb95f','화':'#e8483c','토':'#ffd93d','금':'#8e9bb0','수':'#3f8fe0'};
var IMG={'목':'mok','화':'hwa','토':'to','금':'geum','수':'su'};
var WD=['일','월','화','수','목','금','토'];
var SENSE={'목':'뻗어 나가는','화':'퍼지는','토':'받치는','금':'거두는','수':'흐르는'};
var SAY={'목':'시작하고 벌이는 쪽','화':'드러내고 표현하는 쪽','토':'머물고 버티는 쪽',
         '금':'끊고 정리하는 쪽','수':'모으고 궁리하는 쪽'};
var SAENG={'목':'화','화':'토','토':'금','금':'수','수':'목'};   // 무엇을 생하는가
var GEUK ={'목':'토','토':'수','수':'화','화':'금','금':'목'};   // 무엇을 극하는가
var BASE=Date.UTC(1900,1,20);

function pillarOf(dt){
  var n=Math.floor((Date.UTC(dt.getFullYear(),dt.getMonth(),dt.getDate())-BASE)/86400000);
  return [((n%10)+10)%10, ((n%12)+12)%12];
}
function rel(today, mine){
  if(today===mine)
    return ['비화(比和)','같은 기운입니다. 하던 대로 밀고 나가기 좋은 날로 봅니다.'];
  if(SAENG[today]===mine)
    return ['오늘이 나를 생함','오늘 기운이 나를 돕는 쪽입니다. 배우고 받아들이는 일에 좋다고 봅니다.'];
  if(SAENG[mine]===today)
    return ['내가 오늘을 생함','내 기운이 밖으로 나가는 쪽입니다. 만들고 표현하는 일에 좋고, 체력은 아끼라고 봅니다.'];
  if(GEUK[today]===mine)
    return ['오늘이 나를 극함','오늘 기운이 나를 누르는 쪽입니다. 새로 벌이기보다 지키는 편이 낫다고 봅니다.'];
  return ['내가 오늘을 극함','내가 오늘 기운을 누르는 쪽입니다. 밀어붙여 얻는 일에 좋다고 봅니다.'];
}

// ── 오늘 일진을 방문자의 날짜로 다시 계산해 덮어쓴다 ──
// 일진은 한국 자정에 바뀐다. 보는 사람이 어느 나라에 있든 한국 날짜로 계산한다.
function kstNow(){
  var t=new Date();
  var k=new Date(t.getTime()+t.getTimezoneOffset()*60000+9*3600000);
  return new Date(k.getFullYear(), k.getMonth(), k.getDate());
}
var now=kstNow(), P=pillarOf(now);
var GE=_GANE[P[0]], ZE=_ZHIE[P[1]];
try{
  $('dt').textContent=now.getFullYear()+'년 '+(now.getMonth()+1)+'월 '+now.getDate()+'일 '+
    WD[now.getDay()]+'요일';
  $('gh').textContent=_GANH[P[0]]; $('gk').textContent=_GAN[P[0]];
  $('zh').textContent=_ZHIH[P[1]]; $('zk').textContent=_ZHI[P[1]];
  $('gel').textContent=GE+' '+HJ[GE]; $('gel').style.background=COL[GE];
  $('zel').textContent=ZE+' '+HJ[ZE]; $('zel').style.background=COL[ZE];
  var rows='';
  for(var i=0;i<7;i++){
    var d=new Date(now.getFullYear(),now.getMonth(),now.getDate()+i), q=pillarOf(d);
    var ae=_GANE[q[0]], be=_ZHIE[q[1]];
    rows+='<tr'+(i===0?' class="now"':'')+'><td>'+(d.getMonth()+1)+'/'+d.getDate()+
      ' <span class="wd">'+WD[d.getDay()]+'</span></td><td class="gz">'+_GANH[q[0]]+_ZHIH[q[1]]+
      '</td><td>'+_GAN[q[0]]+_ZHI[q[1]]+'</td><td><i style="background:'+COL[ae]+'">'+HJ[ae]+
      '</i><i style="background:'+COL[be]+'">'+HJ[be]+'</i></td></tr>';
  }
  $('wk').innerHTML=rows;
}catch(e){}

$('line').textContent = (GE===ZE)
  ? GE+'('+HJ[GE]+')이 겹친 날 — '+SENSE[GE]+' 기운이 두 배입니다'
  : GE+'('+HJ[GE]+')와 '+ZE+'('+HJ[ZE]+')의 날 — '+SENSE[GE]+' 기운 위에 '+SENSE[ZE]+' 기운';

// ── 입력칸 ──
var m=$('m'), d=$('d'), h=$('h'), y=$('y');
for(var i=1;i<=12;i++) m.add(new Option(i+'월', i));
h.add(new Option('모름',''));
for(var i=0;i<24;i++) h.add(new Option((i<10?'0':'')+i+':00~'+(i<10?'0':'')+i+':59', i));
function fillDays(){
  var keep=+d.value||1, n=new Date(+y.value||2000, +m.value, 0).getDate();
  d.innerHTML='';
  for(var i=1;i<=n;i++) d.add(new Option(i+'일', i));
  d.value=Math.min(keep,n);
}
m.addEventListener('change',fillDays); y.addEventListener('change',fillDays);
m.value=9; fillDays(); d.value=15;

$('go').addEventListener('click', function(){
  var yy=+y.value, mm=+m.value, dd=+d.value, hh=(h.value===''?null:+h.value);
  if(!(yy>=1900&&yy<=2100)){ alert('연도를 1900~2100 사이로 넣어 주세요.'); y.focus(); return; }
  var r;
  try{ r=calculateSaju({year:yy,month:mm,day:dd,hour:hh}); }
  catch(e){ alert('계산 중 문제가 생겼습니다. 날짜를 확인해 주세요.'); return; }

  var er=r.elementRatio, all=['목','화','토','금','수'];
  var top=Math.max.apply(null, all.map(function(e){return er[e]||0}));
  var tied=all.filter(function(e){return (er[e]||0)===top});
  var mine=tied[0];
  $('me-img').src='/ohaeng/img/char-'+IMG[mine]+'.png';
  $('me-img').alt=mine+' 속성 캐릭터';
  $('me-t').textContent=(tied.length>1 ? tied.join('·') : mine)+' 속성 ('+
    (tied.length>1?'각 ':'')+top+'%)';
  $('me-d').textContent=SAY[mine]+'에 가깝습니다.'+
    (tied.length>1?' 같은 비율이 여럿이라 첫 번째를 기준으로 봅니다.':'')+
    (r.timeKnown?'':' 태어난 시각을 넣으면 달라질 수 있습니다.');

  var out='';
  [['천간', GE], ['지지', ZE]].forEach(function(p){
    var k=rel(p[1], mine);
    out+='<div class="rel"><div class="h"><i style="background:'+COL[p[1]]+'">'+HJ[p[1]]+
      '</i>'+p[0]+' '+p[1]+' &rarr; 내 '+mine+'<span class="tag">'+k[0]+'</span></div>'+
      '<p class="b">'+k[1]+'</p></div>';
  });
  $('rels').innerHTML=out;
  $('out').hidden=false;
  try{ (adsbygoogle=window.adsbygoogle||[]).push({}); }catch(e){}
  if(window.gtag) gtag('event','iljin_match',{mine:mine, gan:GE, zhi:ZE, time_known:r.timeKnown});
  $('out').scrollIntoView({behavior:'smooth', block:'nearest'});
});

document.addEventListener('click', function(e){
  var a=e.target.closest? e.target.closest('[data-cta]'):null;
  if(a&&window.gtag) gtag('event','cta_click',{where:a.getAttribute('data-cta')});
});
})();
</script>
</body></html>
"""
