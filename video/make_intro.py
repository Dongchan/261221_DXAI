# 1분 소개 영상을 만든다: 한 장 설명의 흐름대로 카드와 실제 화면 시연을 이어 녹화한다(소리 없음, 자막).
# 실행: python video/make_intro.py   (로컬 서버 http://127.0.0.1:8765 가 떠 있어야 한다)
import os, sys, time, glob, shutil, subprocess, tempfile
from playwright.sync_api import sync_playwright
import imageio_ffmpeg
URL = "http://127.0.0.1:8765/index.html"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eoreotsyu_intro.mp4")
TMP = tempfile.mkdtemp(prefix="eoreotsyu_")
CSS = """
#vcard{position:fixed;inset:0;z-index:99999;display:flex;flex-direction:column;justify-content:center;padding:0 90px;font-family:'IBM Plex Sans KR','Malgun Gothic',sans-serif;transition:opacity .45s;opacity:0;pointer-events:none}
#vcard.on{opacity:1}
#vcard h1{font-family:'Do Hyeon','Malgun Gothic',sans-serif;font-weight:400;font-size:120px;margin:0;line-height:1.05;color:inherit}
#vcard h2{font-family:'Do Hyeon','Malgun Gothic',sans-serif;font-weight:400;font-size:54px;margin:0 0 22px;line-height:1.2}
#vcard p{font-size:30px;line-height:1.5;margin:8px 0}
#vcard .sm{font-size:21px;opacity:.85}
#vcard .big{font-family:'Do Hyeon',sans-serif;font-size:64px}
#vcard li{font-size:29px;line-height:1.55;margin:6px 0}
#vcard ul,#vcard ol{margin:0;padding-left:34px}
#vcap{position:fixed;left:0;right:0;bottom:0;z-index:99998;background:rgba(43,47,51,.94);color:#fff;font:700 27px/1.4 'IBM Plex Sans KR','Malgun Gothic',sans-serif;padding:16px 40px;text-align:center;transition:opacity .3s;opacity:0}
#vcap.on{opacity:1}
#vping{position:fixed;z-index:99997;width:54px;height:54px;border-radius:50%;border:5px solid #f2b705;background:rgba(242,183,5,.25);transform:translate(-50%,-50%) scale(.3);opacity:0;transition:transform .5s,opacity .5s;pointer-events:none}
#vping.on{transform:translate(-50%,-50%) scale(1);opacity:1}
"""
JS = """
(css)=>{const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
 for(const id of ['vcard','vcap','vping']){const d=document.createElement('div');d.id=id;document.body.appendChild(d)}
 window.vcard=(html,bg,fg)=>{const c=document.getElementById('vcard');if(html==null){c.classList.remove('on');return}c.style.background=bg||'#fff';c.style.color=fg||'#2b2f33';c.innerHTML=html;c.classList.add('on')};
 window.vcap=(t)=>{const c=document.getElementById('vcap');if(!t){c.classList.remove('on');return}c.textContent=t;c.classList.add('on')};
 window.vclick=(sel)=>{const el=document.querySelector(sel);if(!el)return false;const r=el.getBoundingClientRect(),p=document.getElementById('vping');p.style.left=(r.left+r.width/2)+'px';p.style.top=(r.top+r.height/2)+'px';p.classList.add('on');setTimeout(()=>{el.click();p.classList.remove('on')},550);return true};
 window.vscroll=(sel,off)=>{const el=sel?document.querySelector(sel):null;window.scrollTo({top:el?el.getBoundingClientRect().top+window.scrollY-(off||0):0,behavior:'smooth'})};
}
"""
GREEN, RED = "#0b6e4f", "#c8102e"
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=TMP, record_video_size={"width": 1280, "height": 720}, locale="ko-KR")
    t0 = time.time()
    page = ctx.new_page()
    page.goto(URL); page.wait_for_selector(".plate"); page.wait_for_timeout(1500)
    page.evaluate(JS, CSS)
    W = page.wait_for_timeout
    card = lambda h, bg=None, fg=None: page.evaluate("([h,b,f])=>vcard(h,b,f)", [h, bg, fg])
    cap = lambda t: page.evaluate("(t)=>vcap(t)", t)
    click = lambda s: page.evaluate("(s)=>vclick(s)", s)
    scroll = lambda s=None, off=0: page.evaluate("([s,o])=>vscroll(s,o)", [s, off])
    # A. 인트로 (5초)
    card("<h1>얼었슈!</h1><p style='font-size:40px;margin-top:18px'>길은 얼었어도, 대전의 하루는 따뜻하게</p><p class='sm' style='margin-top:26px'>대전 × AI 120분 해커톤 · 팀 직빵</p>", GREEN, "#fff")
    t_intro = time.time(); W(5000)
    # B. 문제 (9초)
    card("<h2>이런 출퇴근길, 겪어 보셨나요?</h2><p>겨울 아침, 정류장에서 기다리던 버스가 오지 않습니다.</p><p>길이 얼어 이 정류장을 건너뛴다는 안내는<br>버스조합 게시판의 <b>긴 글</b>로 올라와 있었습니다.</p><p style='margin-top:22px'>지난겨울 대전의 결빙 미운행 공지 <span class='big'>11</span>번<br>가장 심했던 2월 24일 12시, 버스가 건너뛴 정류장 <span class='big'>약 100</span>곳</p>")
    W(9000)
    # C. 데이터 (5초)
    card("<h2>공공데이터를 모아 분석합니다</h2><ul><li>결빙 미운행 공지 11건 · 대전버스운송사업조합</li><li>노선별 정류장·배차간격 · 대전광역시</li><li>정류장별 승차(합성데이터) · 국토교통부</li><li>시간별 날씨와 고도 · Open-Meteo</li></ul>")
    W(5000)
    # D. AI의 역할 (8초)
    card("<h2>AI는 어떤 역할을 할까요?</h2><ol><li><b>공지를 확인합니다.</b> 긴 글을 정류장 목록으로 풀고 줄임말과 오타를 바로잡습니다.</li><li><b>길이 미끄러워질 조건을 판단합니다.</b> 지난겨울 공지가 난 11일 가운데 8일을 짚었습니다. 공지가 없던 9일에도 경보가 나왔습니다.</li><li><b>따뜻함을 전합니다.</b> 같은 정보를 영어로 옮깁니다.</li></ol><p class='sm' style='margin-top:20px'>지금은 Claude가 만들 때 판단한 결과를 담았습니다. 실제 서비스에서는 로컬 LLM 등으로 실시간 예측할 수 있습니다.</p>")
    W(8000)
    # E. 실제 화면 (25초)
    card(None); cap("오늘 대전은 얼지 않았습니다. 그래서 지난겨울 가장 심했던 날로 보여 드립니다."); W(2600)
    click('[data-m="replay"]'); W(900); cap("2026년 2월 24일 12시: 버스가 서지 않는 정류장 104곳, 노선 19개"); W(5100)
    click('[data-ex]'); W(900); scroll('#grid', 60); cap("충남대산학연 108번은 서지 않습니다. 가까운 충남대학교·다솔아파트 정류장에서 탑니다."); W(3600)
    scroll('#detail', 20); W(2500)
    scroll(); W(700); click('[data-t="drive"]'); W(900); cap("운전자에게는 결빙으로 사고 위험이 높아질 수 있는 구역 17곳을 알려 줍니다(AI 예측)."); W(2500)
    click('.plate [data-top]'); W(800); scroll('#detail', 20); W(1600)
    scroll(); W(600); click('[data-l="en"]'); cap("한국어가 낯선 시민도 같은 정보를 영어로 봅니다."); W(1900)
    # F. 맺음 (8초)
    cap(None)
    card("<h2>이렇게 편해집니다</h2><ul><li><b>버스를 타는 분:</b> 내 정류장에 버스가 서는지, 안 서면 어디서 타는지 바로 압니다.</li><li><b>운전하는 분:</b> 지금 날씨에서 조심할 구간을 미리 봅니다.</li><li><b>유학생과 이주배경 시민:</b> 같은 정보를 영어로 봅니다.</li></ul><p style='margin-top:24px;font-size:34px'><b>https://dxai-eoreotsyu-1221.web.app</b></p><p class='sm'>얼음이 있다고 단정하지 않고, 얼 가능성을 알려 드립니다. 판단 기준은 한 겨울의 자료로 만들었습니다.<br>출처: 대전버스운송사업조합, 대전광역시·국토교통부(공공데이터포털), Open-Meteo, OpenStreetMap, Leaflet · 만든 도구: Claude Code</p>", GREEN, "#fff")
    W(8500)
    tail = time.time() - t_intro   # 인트로가 뜬 때부터 끝까지의 길이
    ctx.close(); b.close()
webm = glob.glob(os.path.join(TMP, "*.webm"))[0]
ff = imageio_ffmpeg.get_ffmpeg_exe()
# 녹화는 페이지가 뜬 뒤에 시작되므로, 앞이 아니라 끝에서부터 거꾸로 재어 자른다.
mkv = os.path.join(TMP, "full.mkv")
subprocess.run([ff, "-y", "-loglevel", "error", "-i", webm, "-c", "copy", mkv], check=True)
import re
info = subprocess.run([ff, "-i", mkv], capture_output=True, text=True).stderr
h, m, sec = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
D = int(h) * 3600 + int(m) * 60 + float(sec)
ss = max(0.0, D - tail)
subprocess.run([ff, "-y", "-loglevel", "error", "-ss", "%.2f" % ss, "-i", mkv, "-t", "60", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-r", "25", "-movflags", "+faststart", OUT], check=True)
print("video %.1fs, tail %.1fs, cut from %.2fs, out %s, %.1f MB" % (D, tail, ss, OUT, os.path.getsize(OUT) / 1e6))
shutil.rmtree(TMP, ignore_errors=True)
