#!/usr/bin/env python3
"""
PUB — 블로그 빌드
  content/draft/*.md  →  content/posts/*.html  +  content/blog.html  +  content/index.json  +  sitemap.xml
재현: python3 build.py            (content/ 폴더 기준 상대경로)
"""
import brand
import os, re, json, html, datetime, sys
import markdown, yaml
import coupang   # 애드센스 승인 전까지 광고 칸 = 쿠팡파트너스 배너 (2026-10-25)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # content/
DRAFT, POSTS = os.path.join(ROOT,'draft'), os.path.join(ROOT,'posts')
SITE = {
    'name':  '사주 이야기',
    'tagline': '사주를 직접 계산해서 씁니다',
    'base':  'https://meetcal.co.kr/ohaeng',   # GitHub Pages 가 www→apex 로 리다이렉트하므로 non-www 가 정본
    'author':'포포즈',                     # 글·계산 표기 (2026-11-03 — 소개 페이지의 운영자와 같은 이름)
    'about': 'https://meetcal.co.kr/about/',
    'ga':    'G-HMSZVTTJMB',              # meetcal.co.kr GA4 속성 (2026-09-19 생성)
}
# 애드센스 — 승인 전에는 on=False (자리표시자만 보입니다)
ADS = {
    'on':     True,
    'client': 'ca-pub-6266949069255809',   # 2026-07 대화에서 확인한 게시자 ID
    'slot':   '6974474591',                # 그때 만든 디스플레이 광고 단위
}

def ad_unit():
    """계산 결과가 나온 뒤 결과 블록 맨 아래에 한 번 노출되는 광고.
       프리롤(결과를 보려면 광고를 먼저 봐야 하는 형태)은 애드센스 게재위치 정책 위반이라
       결과를 모두 보여준 다음, 게임 CTA 아래에 충분한 간격을 두고 배치합니다."""
    if coupang.ON and coupang.BLOG:      # 블로그 글은 재심사 기간 동안 쿠팡 배너를 끈다 (2026-11-03)
        return coupang.unit()
    if not ADS['on']:
        return ('<div class="cadph">광고 자리<br>'
                '<span>애드센스 승인 후 이 자리에 노출됩니다</span></div>')
    return (f'<ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{ADS["client"]}" data-ad-slot="{ADS["slot"]}" '
            f'data-ad-format="auto" data-full-width-responsive="true"></ins>')
DISCLAIMER = ('이 글은 전통 오행 이론과 직접 계산한 통계를 정리한 것입니다. '
              '운세는 검증된 과학이 아니며, 재미와 참고를 위한 콘텐츠입니다. '
              '중요한 결정은 스스로 판단하세요.')

def read_md(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    meta, body = yaml.safe_load(m.group(1)), m.group(2)
    md = markdown.Markdown(extensions=['tables','fenced_code','attr_list'])
    return meta, md.convert(body)

CSS = """
:root{--ink:#e9eef6;--mut:#96a3b6;--dim:#6b7789;--line:#242d3d;--bg:#0d1119;--soft:#151b26;
      --pan:#151b26;--acc:#5b9bf0;--mok:#4fb95f;--hwa:#e8483c;--to:#ffd93d;--geum:#8e9bb0;--su:#3f8fe0}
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
header.site{border-bottom:1px solid var(--line);padding:15px 0;margin-bottom:34px}
header.site .wrap{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header.site .nm{font-weight:800;font-size:19px;color:var(--ink);text-decoration:none;
  letter-spacing:-.02em;display:flex;align-items:center;gap:9px}
header.site .tl{font-size:12.5px;color:var(--dim);margin-left:-4px}
header.site .tl a{color:var(--dim);text-decoration:none}
header.site .tl a:hover{color:var(--mut)}
header.site nav{margin-left:auto;display:flex;gap:14px;flex-wrap:wrap}
header.site nav a{font-size:14px;font-weight:600;color:var(--mut);text-decoration:none}
header.site nav a:hover{color:var(--ink)}
header.site nav a.hl{color:var(--to)}
h1{font-size:30px;line-height:1.35;letter-spacing:-.02em;margin:0 0 14px}
h2{font-size:22px;letter-spacing:-.015em;margin:44px 0 12px;padding-top:6px}
h3{font-size:18px;margin:28px 0 8px}
p{margin:0 0 18px}
.meta{color:var(--dim);font-size:14px;margin-bottom:28px;padding-bottom:22px;border-bottom:1px solid var(--line)}
.lead{font-size:18px;color:var(--mut)}
img{max-width:100%;height:auto;display:block;margin:26px auto;border:1px solid var(--line);border-radius:10px}
table{width:100%;border-collapse:collapse;margin:22px 0;font-size:15px;display:block;overflow-x:auto}
th,td{border-bottom:1px solid var(--line);padding:10px 12px;text-align:left;white-space:nowrap}
th{background:var(--soft);font-weight:700;font-size:14px;color:var(--mut)}
blockquote{margin:24px 0;padding:14px 18px;background:var(--soft);border-left:3px solid var(--acc);
  border-radius:0 8px 8px 0;color:var(--mut)}
blockquote p{margin:0}
pre{background:#080c12;color:#dfe7f2;padding:16px 18px;border-radius:10px;overflow-x:auto;
  font-size:14px;line-height:1.7}
code{font-family:ui-monospace,Menlo,Consolas,monospace}
ul,ol{margin:0 0 18px;padding-left:22px}
li{margin-bottom:8px}
hr{border:0;border-top:1px solid var(--line);margin:40px 0}
.cta{margin:36px 0;padding:22px;border-radius:14px;border:1px solid #2c3d57;
  background:linear-gradient(135deg,#161e2e,#111722);text-align:center}
.cta .t{font-size:19px;font-weight:800;margin-bottom:6px;letter-spacing:-.01em}
.cta .s{font-size:14px;color:var(--mut);margin-bottom:16px}
.cta a{display:inline-block;background:var(--acc);color:#08101c;text-decoration:none;
  font-weight:700;padding:13px 26px;border-radius:10px;font-size:16px}
.disc{font-size:13px;color:var(--dim);background:var(--soft);padding:14px 16px;border-radius:9px;line-height:1.7}
.related{margin:40px 0 0;padding-top:24px;border-top:1px solid var(--line)}
.related .h{font-size:14px;color:var(--dim);margin-bottom:12px}
.related a{display:block;padding:12px 0;text-decoration:none;color:var(--ink);font-weight:600;
  border-bottom:1px solid var(--line);font-size:16px}
.related a:last-child{border-bottom:0}
footer.site{margin-top:56px;padding:26px 0 44px;border-top:1px solid var(--line);
  color:var(--dim);font-size:13px}
footer.site nav{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:12px}
footer.site nav a{font-size:13.5px;font-weight:600;color:var(--mut);text-decoration:none}
/* 글 안 계산기 */
.calc{margin:32px 0;padding:24px 22px;border:1px solid #2c3d57;border-radius:16px;
  background:linear-gradient(135deg,#161e2e,#111722)}
.calc .ct{font-size:20px;font-weight:800;letter-spacing:-.01em;margin-bottom:6px}
.calc .cs{font-size:13.5px;color:var(--mut);line-height:1.65;margin-bottom:18px}
.crow{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:8px;margin-bottom:12px}
.crow label{display:block;font-size:12px;color:var(--dim)}
.crow input{display:block;width:100%;margin-top:5px;padding:12px 10px;border:1px solid #2b3546;
  border-radius:9px;font-size:17px;font-family:inherit;text-align:center;background:var(--pan);color:var(--ink)}
.crow input:disabled{background:#1e2635;color:#4d5769}
.cchk{display:flex;align-items:center;gap:8px;font-size:13.5px;color:var(--mut);margin-bottom:16px}
.calc button{width:100%;padding:14px;border:0;border-radius:10px;background:var(--acc);color:#08101c;
  font-size:16px;font-weight:700;font-family:inherit;cursor:pointer}
.cout{margin-top:20px;padding-top:20px;border-top:1px solid #242d3d}
.cerr{font-size:14px;color:#ff6b5e}
.chead{font-size:17px;margin-bottom:14px}
.cbig{display:flex;align-items:center;gap:12px;margin-bottom:18px}
.cdir{font-size:26px;font-weight:800;color:#fff;padding:10px 22px;border-radius:12px;letter-spacing:-.01em}
.cdd{font-size:13px;color:var(--dim)}
.cgrid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px}
.cgrid>div{background:var(--pan);border:1px solid #242d3d;border-radius:10px;padding:11px 13px}
.cgrid .cwide{grid-column:1/-1}
.cgrid .ck{display:block;font-size:12px;color:var(--dim);margin-bottom:4px}
.cgrid .cv{font-size:15px;font-weight:600}
.cbars{background:var(--pan);border:1px solid #242d3d;border-radius:10px;padding:14px}
.cad{margin-top:40px;padding-top:20px;border-top:1px dashed #2b3546}
.lgen{display:flex;gap:8px;margin-bottom:16px}
.lgen button{flex:1;padding:11px;border:1px solid #2b3546;border-radius:9px;background:var(--pan);
  font:inherit;font-size:14px;font-weight:700;color:var(--mut);cursor:pointer}
.lgen button.on{background:var(--acc);border-color:var(--acc);color:#08101c}
.lrow{display:flex;gap:10px;margin-bottom:12px}
.lrow label{flex:1;display:flex;flex-direction:column;gap:5px;font-size:12px;color:var(--mut)}
.lrow input,.lrow select{width:100%;padding:11px 10px;border:1px solid #2b3546;border-radius:9px;
  font:inherit;font-size:15px;background:var(--pan);color:var(--ink)}
.ltbl{display:table;width:100%;border-collapse:collapse;margin:14px 0 4px;font-size:14px;
  background:var(--pan);border:1px solid #242d3d;border-radius:10px;overflow:hidden}
.ltbl th{width:34%;background:#1b2230;font-size:12.5px;color:var(--mut);font-weight:700;
  padding:10px;text-align:left;border-bottom:0;white-space:nowrap}
.ltbl td{padding:10px;border-top:1px solid #1e2635;border-bottom:0;font-weight:700;white-space:normal}
.ltag{display:inline-block;margin-left:6px;font-size:11.5px;font-weight:700;color:var(--acc);
  background:#1b2740;border-radius:5px;padding:2px 7px;vertical-align:1px}
.cadl{font-size:11px;letter-spacing:.06em;color:var(--dim);margin-bottom:8px}
/* 광고가 안 채워지면 빈 상자가 남지 않게 통째로 접는다 */
.cad:has(ins[data-ad-status="unfilled"]){display:none}
.cad ins.adsbygoogle[data-ad-status="unfilled"]{display:none}
.cadph{border:1px dashed #2b3546;border-radius:10px;background:#131a26;color:var(--dim);
  text-align:center;padding:34px 16px;font-size:13.5px;line-height:1.7}
.cadph span{font-size:12px;color:#6b7789}
.ctie{display:table;width:100%;border-collapse:collapse;margin:14px 0 4px;font-size:13.5px;background:var(--pan);
  border:1px solid #242d3d;border-radius:10px;overflow:hidden}
.ctie th{background:#1b2230;font-size:12px;color:var(--mut);font-weight:700;padding:8px 10px;text-align:left}
.ctie td{padding:9px 10px;border-top:1px solid #1e2635;border-bottom:0;white-space:normal}
.ctie th{border-bottom:0}
.cbig .cdir{margin-right:8px}
.cbh{font-size:12px;color:var(--dim);margin-bottom:10px}
.cb{display:flex;align-items:center;gap:10px;margin-bottom:7px}
.cb:last-child{margin-bottom:0}
.cbl{width:22px;font-size:14px;font-weight:700;color:var(--mut)}
.cbt{flex:1;height:10px;background:#1e2635;border-radius:5px;overflow:hidden}
.cbt i{display:block;height:100%;border-radius:5px}
.cbv{width:42px;text-align:right;font-size:13.5px;color:var(--mut)}
.cnote{margin-top:12px;font-size:13px;color:var(--dim)}
.cgame{display:block;margin-top:16px;text-align:center;background:#1b2740;color:#e9eef6;
  text-decoration:none;font-weight:700;padding:13px;border-radius:10px;font-size:15px}
@media(max-width:480px){.crow{grid-template-columns:1.3fr 1fr 1fr 1fr}.cgrid{grid-template-columns:1fr}}
/* 목록 */
.card{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);
  border-radius:14px;overflow:hidden;margin-bottom:18px;transition:border-color .15s}
.card:hover{border-color:#39455c}
.card img{margin:0;border:0;border-radius:0;border-bottom:1px solid var(--line)}
.card .bd{padding:18px 20px}
.card .t{font-size:19px;font-weight:800;letter-spacing:-.015em;line-height:1.4;margin-bottom:8px}
.card .d{font-size:14.5px;color:var(--mut);line-height:1.65;margin-bottom:10px}
.card .m{font-size:12.5px;color:var(--dim)}
.intro{margin-bottom:32px;padding:20px;background:var(--soft);border-radius:12px;font-size:15px;color:var(--mut)}
@media(max-width:560px){h1{font-size:25px}h2{font-size:20px}body{font-size:16px}
  header.site .tl{display:none}
  header.site nav{margin-left:0;width:100%;gap:13px;row-gap:6px}
  header.site nav a{font-size:13.5px}}
"""

CALC = """
<div class="calc" id="calc">
  <div class="ct">내 방향은 어디일까</div>
  <div class="cs">생년월일시를 넣으면 가장 약한 오행과 그에 맞는 방향이 바로 나옵니다.<br>
    입력값은 <b>브라우저 안에서만</b> 계산되고 어디로도 전송되지 않습니다.</div>
  <div class="crow">
    <label>년<input id="cy" type="number" inputmode="numeric" placeholder="1991" min="1900" max="2100"></label>
    <label>월<input id="cm" type="number" inputmode="numeric" placeholder="3" min="1" max="12"></label>
    <label>일<input id="cd" type="number" inputmode="numeric" placeholder="17" min="1" max="31"></label>
    <label>시<input id="ch" type="number" inputmode="numeric" placeholder="5" min="0" max="23"></label>
  </div>
  <label class="cchk"><input id="cnk" type="checkbox"> 태어난 시각을 모릅니다 (시주를 빼고 여섯 글자로 계산)</label>
  <button id="cgo" type="button">내 방향 보기</button>
  <div id="cout" class="cout" hidden></div>
  <div id="cad" class="cad" hidden><div class="cadl">광고</div><!--AD_UNIT--></div>
</div>
<script src="../data/saju-calculator.js"></script>
<script>
(function(){
  var DIR={목:{d:'동(東)',c:'청록',src:'수(水)',act:'배우기 · 기르기 · 아침 산책 · 새로 시작하기'},
           화:{d:'남(南)',c:'붉은색',src:'목(木)',act:'사람 만나기 · 표현하기 · 햇빛 쬐기'},
           토:{d:'중앙',  c:'황토색',src:'화(火)',act:'정리하기 · 요리 · 흙 만지기 · 루틴 만들기'},
           금:{d:'서(西)',c:'흰색·금속',src:'토(土)',act:'마무리하기 · 규칙 정하기 · 버리기 · 악기'},
           수:{d:'북(北)',c:'검정·남색',src:'금(金)',act:'쉬기 · 읽기 · 물가 가기 · 혼자 생각하기'}};
  var COL={목:'#4fb95f',화:'#e8483c',토:'#ffd93d',금:'#8e9bb0',수:'#3f8fe0'};
  var EL=['목','화','토','금','수'];
  var $=function(id){return document.getElementById(id)};
  $('cnk').addEventListener('change',function(){ $('ch').disabled=this.checked; });
  $('cgo').addEventListener('click',function(){
    var y=+$('cy').value, m=+$('cm').value, d=+$('cd').value;
    var nk=$('cnk').checked, h=nk?null:+$('ch').value;
    var out=$('cout'); out.hidden=false;
    if(!y||!m||!d||y<1900||y>2100||m<1||m>12||d<1||d>31||(!nk&&($('ch').value===''||h<0||h>23))){
      out.innerHTML='<div class="cerr">생년월일을 정확히 넣어 주세요. 시각을 모르면 아래를 체크하시면 됩니다.</div>';
      return;
    }
    var r;
    try{ r=calculateSaju({year:y,month:m,day:d,hour:h}); }
    catch(e){ out.innerHTML='<div class="cerr">계산에 실패했습니다. 날짜를 다시 확인해 주세요.</div>'; return; }
    var weak=EL.reduce(function(a,b){return r.elementRatio[a]<=r.elementRatio[b]?a:b});
    var tie=EL.filter(function(e){return e!==weak&&r.elementRatio[e]===r.elementRatio[weak]});
    var info=DIR[weak], c=COL[weak];
    var bars=EL.map(function(e){
      return '<div class="cb"><span class="cbl">'+e+'</span>'+
        '<span class="cbt"><i style="width:'+Math.max(2,r.elementRatio[e])+'%;background:'+COL[e]+'"></i></span>'+
        '<span class="cbv">'+r.elementRatio[e]+'%</span></div>';
    }).join('');
    var all=[weak].concat(tie), head, mid;
    if(tie.length){
      head='<div class="chead">가장 약한 오행이 <b>'+all.length+'개</b> 공동 최저입니다 '+
           '<span class="czero">(각 '+r.elementRatio[weak]+'%)</span></div>';
      mid='<div class="cbig">'+all.map(function(e){
            return '<span class="cdir" style="background:'+COL[e]+'">'+DIR[e].d+'</span>';
          }).join('')+'<span class="cdd">추천 방향 후보</span></div>'+
          '<table class="ctie"><tr><th>오행</th><th>방향</th><th>색</th><th>해 볼 만한 것</th></tr>'+
          all.map(function(e){
            return '<tr><td><b style="color:'+COL[e]+'">'+e+'</b></td><td>'+DIR[e].d+
                   '</td><td>'+DIR[e].c+'</td><td>'+DIR[e].act+'</td></tr>';
          }).join('')+'</table>';
    } else {
      head='<div class="chead">가장 약한 오행은 <b style="color:'+c+'">'+weak+'</b>'+
           (r.elementRatio[weak]===0?' <span class="czero">(0%)</span>':'')+'</div>';
      mid='<div class="cbig"><span class="cdir" style="background:'+c+'">'+info.d+'</span>'+
            '<span class="cdd">추천 방향</span></div>'+
          '<div class="cgrid">'+
            '<div><span class="ck">채워 주는 오행</span><span class="cv">'+info.src+'</span></div>'+
            '<div><span class="ck">어울리는 색</span><span class="cv">'+info.c+'</span></div>'+
            '<div class="cwide"><span class="ck">해 볼 만한 것</span><span class="cv">'+info.act+'</span></div>'+
          '</div>';
    }
    out.innerHTML = head + mid +
      '<div class="cbars"><div class="cbh">내 오행 비율 · '+r.pillars.year+' '+r.pillars.month+' '+r.pillars.day+
        (r.pillars.hour?' '+r.pillars.hour:'')+'</div>'+bars+'</div>'+
      (tie.length&&nk?'<div class="cnote">시주 두 글자가 비어서 공동 최저가 나왔습니다. <a href="taeeonan-sigak.html">태어난 시각을 찾으면</a> 대개 하나로 좁혀집니다.</div>':
       tie.length?'<div class="cnote">여덟 글자를 다 채워도 공동 최저인 경우입니다. 위 후보 중 끌리는 쪽을 보셔도 됩니다.</div>':'')+
      (nk&&!tie.length?'<div class="cnote">시주를 뺀 여섯 글자로 계산했습니다. 시각을 알면 결과가 달라질 수 있어요.</div>':'')+
      '<a class="cgame" href="/" data-cta="calc">이 오행으로 캐릭터 만들어 보기</a>';
    var ad=$('cad');
    if(ad&&ad.hidden){
      ad.hidden=false;
      if(ad.querySelector('ins.adsbygoogle')){
        try{(window.adsbygoogle=window.adsbygoogle||[]).push({});}catch(e){}
      }
    }
    if(window.gtag) gtag('event','calc_run',{weak:weak,time_known:!nk});
  });
})();
</script>
"""

LOVECALC = """
<div class="calc lovecalc" id="lcalc">
  <div class="ct">나는 어떤 이성을 만날 수 있을까</div>
  <div class="cs">조건을 넣으면 대한민국 통계 기준으로 만날 수 있는 이성의 조건이 나옵니다.<br>
    입력값은 <b>브라우저 안에서만</b> 계산되고 어디로도 전송되지 않습니다.</div>

  <div class="lgen">
    <button type="button" id="lg-m" class="on">남성으로 입력</button>
    <button type="button" id="lg-f">여성으로 입력</button>
  </div>

  <div class="lrow">
    <label>나이<input id="l-age" type="number" inputmode="numeric" value="30" min="20" max="60"></label>
    <label>학력<select id="l-edu">
      <option value="30">고졸</option><option value="45">초대졸</option>
      <option value="60" selected>대졸</option><option value="80">석사졸</option>
      <option value="100">박사졸</option></select></label>
  </div>
  <div class="lrow">
    <label>연봉 (만원)<input id="l-sal" type="number" inputmode="numeric" value="4000" min="0" max="30000" step="100"></label>
    <label>보유 자산 (만원, 빚은 -)<input id="l-ast" type="number" inputmode="numeric" value="3000" min="-30000" max="1000000" step="100"></label>
  </div>
  <div class="lrow">
    <label>키 (cm)<input id="l-ht" type="number" inputmode="numeric" value="175" min="140" max="210"></label>
    <label>체중 (kg)<input id="l-wt" type="number" inputmode="numeric" value="70" min="30" max="200"></label>
  </div>

  <button id="lgo" type="button">내 조건 계산하기</button>
  <div id="lout" class="cout" hidden></div>
  <div id="lad" class="cad" hidden><div class="cadl">광고</div><!--AD_UNIT--></div>
</div>
<script src="../data/meetcal-core.js?v=2"></script>
<script>
(function(){
  var $=function(id){return document.getElementById(id)};
  var G='male';
  var BODY_MID=60;            // 신체 항목은 본 계산기에서만 — 여기서는 중간값 고정
  if(!window.MeetCal||!(MeetCal.version>=2)){ $('lgo').disabled=true; return; }


  function setG(g){ G=g;
    $('lg-m').classList.toggle('on',g==='male');
    $('lg-f').classList.toggle('on',g==='female');
    $('l-ht').value = g==='male' ? 175 : 162;
    $('l-wt').value = g==='male' ? 70  : 53;
  }
  $('lg-m').addEventListener('click',function(){setG('male')});
  $('lg-f').addEventListener('click',function(){setG('female')});

  $('lgo').addEventListener('click',function(){
    var age=+$('l-age').value, sal=+$('l-sal').value, ast=+$('l-ast').value;
    var ht=+$('l-ht').value, wt=+$('l-wt').value, edu=+$('l-edu').value;
    var out=$('lout'); out.hidden=false;
    if(!(age>=20&&age<=60)||!(ht>=140&&ht<=210)||!(wt>=30&&wt<=200)||!(sal>=0)){
      out.innerHTML='<div class="cerr">나이 20~60세, 키 140~210cm, 체중 30~200kg 범위로 넣어 주세요.</div>';
      return;
    }
    var r=MeetCal.calc({gender:G,age:age,eduVal:edu,salary:sal,asset:ast,
                        height:ht,weight:wt,bodyVal:BODY_MID});
    var p=r.partner, pgLabel = r.partnerGender==='female' ? '여성' : '남성';
    out.innerHTML =
      '<div class="chead">만날 수 있는 <b>'+pgLabel+'</b>의 조건</div>'+
      '<table class="ltbl">'+
        '<tr><th>나이</th><td>'+p.pAge+'</td></tr>'+
        '<tr><th>연봉</th><td>'+p.pSal.l+' <span class="ltag">'+MeetCal.salJob(p.pSal.v)+'</span></td></tr>'+
        '<tr><th>보유 자산</th><td>'+p.pAst.l+'</td></tr>'+
        '<tr><th>학력</th><td>'+p.pEdu+'</td></tr>'+
        '<tr><th>키</th><td>'+p.pHt+'</td></tr>'+
        '<tr><th>체중</th><td>'+p.pWt+'</td></tr>'+
      '</table>'+
      '<div class="cnote">신체 조건까지 넣고 항목을 고정해 다시 계산해 보시려면 '+
        '<a href="/love/" data-cta="lovecalc_full">본 계산기</a>를 쓰시면 됩니다.</div>';
    var ad=$('lad');
    if(ad&&ad.hidden){
      ad.hidden=false;
      if(ad.querySelector('ins.adsbygoogle')){
        try{(window.adsbygoogle=window.adsbygoogle||[]).push({});}catch(e){}
      }
    }
    if(window.gtag) gtag('event','lovecalc_run',{gender:G,age:age});
  });
  setG('male');
})();
</script>
"""

def head(title, desc, canon, img=None, article=False, meta=None):
    ga = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={SITE['ga']}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('js',new Date());gtag('config','{SITE['ga']}');</script>"""
    ld = ''
    if article and meta:
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context":"https://schema.org","@type":"Article",
            "headline":meta['title'],"description":meta['desc'],
            "datePublished":str(meta['date']),"dateModified":str(meta.get('updated') or meta['date']),
            "author":{"@type":"Organization","name":SITE['author'],"url":SITE['about']},
            "publisher":{"@type":"Organization","name":SITE['author'],"url":SITE['about']},
            "image":f"{SITE['base']}/{meta['image']}",
            "mainEntityOfPage":canon}, ensure_ascii=False) + '</script>'
    og = f'<meta property="og:image" content="{SITE["base"]}/{img}">' if img else ''
    ads = (f'<script async crossorigin="anonymous" '
           f'src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS["client"]}"></script>'
           if ADS['on'] else '')
    return f"""<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0d1119">
<meta name="color-scheme" content="dark">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:site_name" content="포포즈">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
{og}
{ld}
{ga}
{ads}
<style>{CSS}</style>
<style>{brand.CSS}</style>{('<style>'+AFF_CSS+'</style>') if (meta or {}).get('affiliate') else ''}
{brand.HEAD}
</head><body>
<header class="site"><div class="wrap">
  <a class="nm" href="/">{brand.MARK}포포즈</a>
  <span class="tl"><a href="blog.html">{SITE['name']}</a></span>
  <nav>
    <a href="/map/" data-cta="nav_map">선택목록</a><a class="hl" href="blog.html" data-cta="nav_blog">사주 이야기</a><span data-fp-chip></span>
  </nav>
</div></header>"""

FOOT = f"""<footer class="site"><div class="wrap">
  <b style="color:var(--mut)">포포즈</b> · 오행 댕댕이 키우기<br>
  <nav>
    <a href="/">처음으로</a><a href="/map/">선택목록</a><a href="/hunt/">사냥터</a><a href="/gunghap/">궁합소</a><a href="/iljin/">오늘의 기운</a><a href="/ohaeng/">사주 이야기</a><a href="/love/">이성 조건 계산기</a><a href="/about/">소개·문의</a><a href="/privacy/">개인정보처리방침</a>
  </nav>
  {SITE['name']} · 사주 계산은 직접 만든 만세력 엔진을 씁니다.<br>
  글에 쓰인 숫자는 전부 재현 가능한 계산 결과입니다.
</div></footer>
<script>
document.querySelectorAll('[data-cta]').forEach(function(a){{
  a.addEventListener('click',function(){{
    if(window.gtag) gtag('event','cta_click',{{cta:a.dataset.cta,page:location.pathname}});
  }});
}});
</script>
</body></html>"""

def cta(where):
    return f"""<div class="cta">
  <div class="t">내 사주는 어떤 오행일까</div>
  <div class="s">생년월일시만 넣으면 1분 만에 나옵니다. 가입은 필요 없어요.<br>
     캐릭터가 나오면 그대로 사냥터에 들어갈 수 있습니다.</div>
  <a href="/" data-cta="{where}">내 사주 보기</a>
</div>"""

AFF_CSS = """
.aff-disc{font-size:17px;color:var(--ink);border:1px solid #3a4a63;border-radius:10px;
  padding:12px 15px;margin:-12px 0 28px;line-height:1.6}
.aff{margin:0 0 32px;padding:18px 20px;border-radius:12px;background:var(--soft);border:1px solid var(--line)}
.aff .h{font-size:15px;font-weight:700;color:var(--mut);margin-bottom:10px}
.aff ul{list-style:none;margin:0;padding:0}
.aff li{padding:10px 0;border-top:1px solid var(--line)}
.aff li:first-child{border-top:0;padding-top:0}
.aff a{font-weight:700}
.aff .w{display:block;font-size:14px;color:var(--mut);margin-top:2px}
"""

AFF_DISC = '이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.'

def check_aff(meta, fn):
    """affiliate: true 원고 검사. 어기면 빌드를 멈춘다(문구·링크 규칙 위반은 계정 정지 사유)."""
    if not meta.get('affiliate'): return
    prods = meta.get('products') or []
    bad = []
    if not isinstance(prods, list) or not 1 <= len(prods) <= 3:
        bad.append(f'products 는 1~3개여야 합니다 (지금 {len(prods) if isinstance(prods, list) else "목록 아님"})')
    else:
        for i, p in enumerate(prods, 1):
            p = p if isinstance(p, dict) else {}
            for k in ('name', 'url', 'who', 'why'):
                if not str(p.get(k) or '').strip():
                    bad.append(f'{i}번 상품 {k} 비어 있음')
            if str(p.get('url') or '').strip() and not str(p['url']).startswith('https://link.coupang.com/'):
                bad.append(f'{i}번 상품 url 이 쿠팡 단축 링크가 아님: {p["url"]}')
    if bad:
        sys.exit(f'빌드 실패 — {fn} 쿠팡파트너스 규칙 위반:\n  ' + '\n  '.join(bad))

def aff_disc(meta):
    return f'\n  <p class="aff-disc">{AFF_DISC}</p>' if meta.get('affiliate') else ''

def cp_disc(body):
    """쿠팡 배너가 들어간 글(계산기가 있는 글)은 제목 아래에도 대가성 문구 (공정위 지침: 첫 부분)."""
    return f'\n  <p class="aff-disc">{AFF_DISC}</p>' if 'class="cpb"' in body else ''

def aff_block(meta):
    """계산기 CTA 아래·면책 위. 글자 링크만(이미지·위젯·배너 없음)."""
    if not meta.get('affiliate'): return ''
    items = ''.join(
        f'<li><a href="{html.escape(p["url"].strip())}" rel="sponsored nofollow noopener" target="_blank" '
        f'data-cta="aff_{meta["slug"]}_{i}">{html.escape(str(p["name"]).strip())}</a>'
        f'<span class="w">{html.escape(str(p["who"]).strip())} — {html.escape(str(p["why"]).strip())}</span></li>'
        for i, p in enumerate(meta['products'], 1))
    return f'<div class="aff"><div class="h">이 글과 이어지는 물건</div><ul>{items}</ul></div>\n'

# ── 주제 묶음 (2026-11-03) ──────────────────────────────────────────────
# 길잡이(guide.html)와 '같이 읽어 보세요'가 같은 묶음을 쓴다. 새 글은 slug 를 여기에 넣는다.
# 넣지 않아도 제목 낱말로 대강 나뉜다(_topic). 묶음이 바뀌면 길잡이 설명도 같이 본다.
TOPICS = [
    ('basic', '사주 기초 — 여덟 글자와 오행',
     '연·월·일·시 네 기둥이 어떻게 정해지고, 오행이 얼마나 흔하게 나오는지부터 봅니다. 처음이라면 이 묶음이 먼저입니다.',
     ['wolbyeol-ohaeng', 'useh-ohaeng-to', 'buljokhan-ohaeng', 'ttibyeol-ohaeng',
      'taeeonan-sigak', 'yajasi-jojasi', 'iljin-365']),
    ('sinsal', '신살 — 이름은 무섭지만 생각보다 흔한 글자들',
     '도화·역마·괴강처럼 이름이 붙은 글자 조합입니다. 책마다 표가 달라 어느 기준으로 세느냐에 따라 비율이 크게 바뀝니다. 글마다 기준을 나눠 적었습니다.',
     ['dohwasal-bindo', 'idol-saju-dohwa', 'yeokmasal-bindo', 'hwagaesal-bindo',
      'jangseongsal-tteut', 'banansal-tteut', 'mangsinsal-tteut',
      'cheoneul-gwiin', 'cheondeok-woldeok-gwiin', 'hongyeomsal-yeoja', 'hyeonchimsal-2gae',
      'yanginsal-tteut', 'goegangsal-yeoja', 'baekhodaesal-2gae', 'gwimungwansal-2gae']),
    ('sipseong', '재물과 관성 — 십성으로 읽는 사주',
     '일간과 다른 글자의 관계(십성)로 돈·일·관계를 읽는 해석입니다. 해석이 갈리는 부분은 두 가지 이상으로 세어 비교했습니다.',
     ['don-beoneun-saju', 'don-saeneun-saju', 'mugwan-saju', '2027-jeongminyeon-unse', 'jeonggwan-tteut',
      'siksin-tteut', 'sanggwan-tteut', 'pyeonjae-tteut', 'bigyeon-tteut', 'geopjae-tteut', 'jeongjae-tteut', 'pyeongwan-tteut', 'jeongin-tteut', 'pyeonin-tteut']),
    ('match', '궁합과 띠',
     '두 사람의 글자를 함께 보는 궁합, 그리고 띠가 언제 바뀌는지를 다룹니다.',
     ['ohaeng-gunghap', 'ttigunghap-pyo', '2027nyeon-tti-samjae', '2027-sinnyeon-unse']),
    ('etc', '그 밖의 계산', '사주 밖에서 직접 만든 계산기를 뜯어본 글입니다.', ['ki-yeonbong']),
]

def _topic(m):
    for key, _, _, slugs in TOPICS:
        if m['slug'] in slugs:
            return key
    t = m.get('title', '')
    if '살' in t or '귀인' in t: return 'sinsal'
    if '궁합' in t or '띠' in t: return 'match'
    if '재' in t or '관' in t: return 'sipseong'
    return 'basic'

def related(meta, posts, n=3):
    """같은 주제 묶음에서 키워드가 많이 겹치는 글 먼저, 모자라면 다른 묶음의 최신 글.
       (예전엔 모든 글이 '최신 2편'을 똑같이 걸어 글끼리 이어지지 않았다 — 2026-11-03)"""
    me = set(meta.get('keywords') or [])
    words = lambda m: set(w for k in (m.get('keywords') or []) for w in str(k).split())
    mine = set(w for k in me for w in str(k).split())
    others = [m for m, _ in posts if m['slug'] != meta['slug']]
    same = [m for m in others if _topic(m) == _topic(meta)]
    same.sort(key=lambda m: str(m['date']), reverse=True)        # 같은 겹침이면 최근 글 먼저
    same.sort(key=lambda m: -len(words(m) & mine))               # 안정 정렬 — 겹침 많은 순
    pick = same[:n]
    for m in others:
        if len(pick) >= n: break
        if m not in pick: pick.append(m)
    return pick

GUIDE_INTRO = """
<p class="lead">사주 이야기는 사주 풀이를 그대로 옮기지 않고, <b>직접 만든 만세력 엔진으로 세어 본 숫자</b>를 함께 적는 블로그입니다.
처음 오셨다면 아래 순서로 읽으면 덜 헷갈립니다.</p>

<h2 id="read">숫자를 읽는 법</h2>
<ul>
<li><b>26만 건(262,980건)</b>은 1950년 1월 1일부터 2009년 12월 31일까지 모든 날짜를 열두 시진(2시간 칸)으로 나눈 조합 수입니다.
설문이나 실제 인구가 아니라, 모든 날짜와 시진에 똑같이 한 명씩 태어났다고 놓고 센 비율입니다.</li>
<li>같은 계산을 <b>1890~1949년</b>에도 돌려, 숫자가 특정 60년에만 나오는 우연이 아닌지 확인합니다. 두 구간이 다르면 글에 적습니다.</li>
<li>신살처럼 <b>책마다 표가 다른 것</b>은 기준을 나눠 셉니다. 예를 들어 '일주만 보면 10%, 네 기둥 어디든 보면 35%'처럼 기준에 따라 숫자가 몇 배씩 달라집니다.
글 제목의 숫자는 그중 하나일 뿐이니 본문의 기준 설명을 같이 봐 주세요.</li>
<li>숫자는 그 글자가 <b>얼마나 흔한지</b>를 보여 줄 뿐, 성격이나 앞날이 맞는다는 증거가 아닙니다.</li>
</ul>

<h2 id="terms">자주 나오는 말</h2>
<ul>
<li><b>사주·팔자</b> — 태어난 연·월·일·시의 네 기둥(사주). 기둥마다 천간 하나와 지지 하나가 있어 모두 여덟 글자(팔자)입니다.</li>
<li><b>천간</b> — 갑·을·병·정·무·기·경·신·임·계, 열 글자. <b>지지</b> — 자·축·인·묘·진·사·오·미·신·유·술·해, 열두 글자(띠와 같은 순서).</li>
<li><b>오행</b> — 목·화·토·금·수. 천간은 갑을=목, 병정=화, 무기=토, 경신=금, 임계=수이고,
지지는 인묘=목, 사오=화, 신유=금, 해자=수, 진술축미=토입니다.</li>
<li><b>일간</b> — 태어난 날 기둥의 천간. 풀이에서는 '나'로 봅니다.</li>
<li><b>절기</b> — 사주의 달은 양력 1일이 아니라 입춘·경칩 같은 절기가 바뀌는 시각에 넘어가고, 해는 입춘에 바뀝니다. 그래서 1월생·2월 초생은 띠가 앞 해 것일 수 있습니다.</li>
<li><b>시진</b> — 하루를 두 시간씩 열두 칸으로 나눈 것. 밤 11시~새벽 1시가 자시입니다. 밤 11시대를 어느 날로 볼지는 풀이마다 달라 <a href="yajasi-jojasi.html">야자시 글</a>에 따로 정리했습니다.</li>
<li><b>신살</b> — 특정 글자 조합에 붙인 이름(도화살·역마살·천을귀인 등). 길하다·흉하다는 이름과 달리, 세어 보면 열 명 중 서너 명이 가진 것이 많습니다.</li>
<li><b>십성</b> — 일간과 다른 글자의 오행 관계를 열 가지(비견·겁재·식신·상관·편재·정재·편관·정관·편인·정인)로 나눈 것. 재물·직업 풀이에 씁니다.</li>
</ul>
"""

GUIDE_METHOD = """
<h2 id="method">계산 방법과 한계</h2>
<ul>
<li><b>엔진</b> — 운세 API 를 쓰지 않고 직접 만든 만세력 엔진으로 계산합니다. 첫 화면의 캐릭터 계산과 글의 통계가 같은 엔진을 씁니다.</li>
<li><b>절기</b> — 달이 바뀌는 시각(절입)은 태양 황경을 천문 근사식(Meeus, <i>Astronomical Algorithms</i>)으로 계산합니다.
근사식이라 몇 분 차이가 납니다. 예를 들어 2026년 한로는 우주항공청 월력요항을 인용한 보도에서 10월 8일 15시 29분, 엔진은 15시 30분입니다.
절입 시각 몇 분 안에 태어났다면 월주가 바뀔 수 있으니 공식 만세력과 한 번 더 대조해 보세요.</li>
<li><b>시각</b> — 입력한 시각을 한국 표준시 그대로 씁니다. 경도 보정(약 30분)과 1987·1988년 서머타임 보정은 하지 않습니다. 밤 11시대는 자시로 보되 날짜(일주)는 그날 그대로 둡니다.</li>
<li><b>일주</b> — 1900년 2월 20일을 갑자일로 놓고 날짜 차이로 셉니다(2000년 1월 1일 무오일과 맞춰 확인).</li>
<li><b>표본</b> — 1950~2009년 모든 날짜 × 열두 시진. 실제 출생은 달·시간마다 고르지 않으므로, 실제 인구 비율과는 조금 다를 수 있습니다.</li>
<li><b>표가 갈리는 신살</b> — 글마다 어떤 표를 썼는지, 다른 표로 세면 어떻게 달라지는지 같이 적습니다.</li>
</ul>
<p>숫자가 틀렸거나 다른 기준으로 세어 보고 싶다면 <a href="/about/#contact">문의 양식</a>으로 알려 주세요. 확인해서 글을 고치고 고친 날짜를 적습니다.</p>
"""

def guide_html(posts):
    """사주 이야기 길잡이 — 주제별 목록 + 용어 + 계산 방법. 글이 늘면 목록만 자동으로 늘어난다."""
    groups = {k: [] for k, *_ in TOPICS}
    for m, _ in posts:
        groups.setdefault(_topic(m), []).append(m)
    sec = ''
    for key, name, desc, slugs in TOPICS:
        ms = groups.get(key) or []
        if not ms: continue
        order = {s: i for i, s in enumerate(slugs)}
        ms = sorted(ms, key=lambda m: order.get(m['slug'], 999))
        items = ''.join(f'<li><a href="{m["slug"]}.html">{html.escape(m["title"])}</a></li>' for m in ms)
        sec += f'<h3 id="t-{key}">{html.escape(name)}</h3>\n<p>{html.escape(desc)}</p>\n<ul>{items}</ul>\n'
    toc = ''.join(f'<a href="#t-{k}">{html.escape(n.split(" — ")[0])}</a> · ' for k, n, *_ in TOPICS if groups.get(k))
    return f"""<h1>사주 이야기 길잡이</h1>
<div class="meta">글·계산 <a href="/about/">{SITE['author']}</a> · 글이 올라올 때마다 목록이 함께 늘어납니다</div>
{GUIDE_INTRO}
<h2 id="topics">주제별로 읽기</h2>
<p>{toc}<a href="#method">계산 방법</a></p>
{sec}
{GUIDE_METHOD}"""


def kst_today():
    """한국 날짜. 발행 예정일이 오늘보다 뒤인 초안은 건너뛴다."""
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()


def build():
    posts, waiting = [], []
    today = kst_today()
    for fn in sorted(os.listdir(DRAFT)):
        if not fn.endswith('.md'): continue
        meta, body = read_md(os.path.join(DRAFT, fn))
        check_aff(meta, fn)
        try:
            when = datetime.date.fromisoformat(str(meta['date'])[:10])
        except (ValueError, KeyError):
            when = today
        if when > today:
            waiting.append((str(when), meta.get('slug', fn)))
            continue
        posts.append((meta, body))
    if waiting:
        print('  발행 대기 — 날짜가 되면 자동으로 올라갑니다:')
        for when, slug in sorted(waiting):
            print(f'    {when}  {slug}')
    posts.sort(key=lambda p: str(p[0]['date']), reverse=True)

    os.makedirs(POSTS, exist_ok=True)
    for meta, body in posts:
        slug = meta['slug']
        canon = f"{SITE['base']}/posts/{slug}.html"
        # 본문 이미지 경로를 상위로 (posts/ 안에서 실행되므로)
        body = body.replace('src="img/', 'src="../img/')
        calc = CALC.replace('<!--AD_UNIT-->', ad_unit())
        body = body.replace('<p>{{CALC}}</p>', calc).replace('{{CALC}}', calc)
        love = LOVECALC.replace('<!--AD_UNIT-->', ad_unit())
        body = body.replace('<p>{{LOVECALC}}</p>', love).replace('{{LOVECALC}}', love)
        # 링크: 같은 폴더 안이라 그대로
        # 계산기 유도는 글당 한 번 (2026-11-03 — 예전엔 중간·끝 CTA + 글 안 계산기로 2~3번).
        # 글 안에 계산기(CALC·LOVECALC)가 있으면 그것이 유도이고, 없을 때만 끝에 CTA 상자를 둔다.
        has_tool = 'id="calc"' in body or 'class="calc"' in body
        endcta = '' if has_tool else cta('end')
        rel = related(meta, posts)
        relhtml = ''
        if rel:
            relhtml = '<div class="related"><div class="h">같이 읽어 보세요</div>' + \
                ''.join(f'<a href="{m["slug"]}.html">{html.escape(m["title"])}</a>' for m in rel) + \
                '<a href="guide.html">사주 이야기 길잡이 — 주제별 목록과 계산 방법</a></div>'
        upd = f" · 고친 날 {meta['updated']}" if meta.get('updated') else ''
        page = head(meta['title'], meta['desc'], canon, meta.get('image'), True, meta) + f"""
<main class="wrap">
<article>
  <h1>{html.escape(meta['title'])}</h1>
  <div class="meta">{meta['date']}{upd} · 글·계산 <a href="/about/">{SITE['author']}</a> · <a href="guide.html#method">계산 방법</a></div>{aff_disc(meta) or cp_disc(body)}
  {body}
</article>
{endcta}
{aff_block(meta)}<p class="disc">{DISCLAIMER}</p>
{relhtml}
</main>""" + FOOT
        open(os.path.join(POSTS, slug+'.html'), 'w', encoding='utf-8').write(page)

    # 목록
    cards = ''.join(f"""<a class="card" href="posts/{m['slug']}.html">
  <img src="{m['image']}" alt="{html.escape(m['title'])}">
  <div class="bd"><div class="t">{html.escape(m['title'])}</div>
  <div class="d">{html.escape(m['desc'])}</div>
  <div class="m">{m['date']}</div></div></a>""" for m,_ in posts)
    idx = head(f"{SITE['name']} — {SITE['tagline']}",
               '사주 만세력을 직접 계산해 오행 통계를 씁니다. 262,980건을 세어 본 결과들.',
               f"{SITE['base']}/blog.html", 'img/og-ohaeng.png') + f"""
<main class="wrap">
  <h1>{SITE['name']}</h1>
  <div class="intro">사주 여덟 글자를 <b>직접 계산해서</b> 씁니다.
  글에 나오는 숫자는 전부 재현 가능한 계산 결과이고, 계산 방법과 한계도 같이 적습니다.<br>
  처음이라면 <a href="posts/guide.html">길잡이</a>에서 용어와 숫자 읽는 법, 주제별 목록부터 보세요.</div>
  {cards}
</main>""" + FOOT
    open(os.path.join(ROOT,'blog.html'),'w',encoding='utf-8').write(idx)

    # 길잡이 (2026-11-03) — posts/guide.html → 배포에선 /ohaeng/guide.html
    gcanon = f"{SITE['base']}/posts/guide.html"
    gpage = head('사주 이야기 길잡이 — 용어·숫자 읽는 법·주제별 목록',
                 '사주 이야기 블로그를 처음 읽는 분을 위한 안내. 천간·지지·오행·절기 같은 용어, 26만 건 통계를 읽는 법, 계산 방법과 한계, 주제별 글 목록.',
                 gcanon, 'img/og-ohaeng.png') + f"""
<main class="wrap">
<article>
{guide_html(posts)}
</article>
{cta('guide')}
<p class="disc">{DISCLAIMER}</p>
</main>""" + FOOT
    open(os.path.join(POSTS, 'guide.html'), 'w', encoding='utf-8').write(gpage)

    # index.json (중복·카니발 방지 기준)
    json.dump([{ 'slug':m['slug'],'title':m['title'],'keywords':m['keywords'],
                 'date':str(m['date']),'data':'data/result.json'} for m,_ in posts],
              open(os.path.join(ROOT,'index.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)

    # sitemap
    # lastmod = 글의 updated:(있으면) 또는 date: — 빌드한 날이 아니다(2026-10-18, 블로그팀 10/07 요청)
    pdt = lambda m: str(m.get('updated') or m['date'])[:10]
    newest = max((pdt(m) for m,_ in posts), default=str(today))
    urls = [(f"{SITE['base']}/blog.html", newest)] + [(f"{SITE['base']}/posts/{m['slug']}.html", pdt(m)) for m,_ in posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n'
    open(os.path.join(ROOT,'sitemap.xml'),'w',encoding='utf-8').write(sm)
    open(os.path.join(ROOT,'robots.txt'),'w',encoding='utf-8').write(
        f"User-agent: *\nAllow: /\nSitemap: {SITE['base']}/sitemap.xml\n")
    print(f"빌드 완료: {len(posts)}편")
    for m,_ in posts: print('  posts/'+m['slug']+'.html')
    return posts          # deploy.py 가 루트 허브의 글 카드를 채우는 데 씁니다

if __name__ == '__main__':
    build()
