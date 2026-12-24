#!/usr/bin/env python3
"""현대백화점 VIP 공유용 알고케어 프레스티지 보틀 품질 비교 PDF 빌더 (build.py 14종 full 덱 디자인 그대로).

- data/hyundai_prestige.md : 프레스티지 vs 시중 비교 제품 비교표
- 출력: deck_full_현대백화점_프레스티지보틀.html → render.js 로 PDF 변환

(이하 원본 build.py 설명)

- data/notion_bottles.md : Notion 페이지(40d9954b…)에서 추출한 비교표 원문
- 이 파일의 BOTTLES       : 페이지별 히어로 카피·핵심 포인트(노션 특징 문구 요약)
출력: deck.html → render.js 로 PDF 변환
"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
MD = (ROOT / "data" / "hyundai_prestige.md").read_text(encoding="utf-8")

# ---------------------------------------------------------------- 표 파싱
def parse_tables(md):
    """'## 제목' 단위로 첫 번째 '| 구분' 표를 리스트로 반환."""
    out = {}
    for sec in re.split(r"\n(?=## )", md):
        m = re.match(r"## (.+)", sec)
        if not m:
            continue
        lines = [l for l in sec.splitlines() if l.startswith("| ")]
        if not lines:
            continue
        rows = []
        for l in lines:
            cells = [c.strip() for c in l.strip().strip("|").split(" | ")]
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        out[m.group(1).strip()] = rows
    return out

TABLES = parse_tables(MD)

def tbl(prefix):
    for k, v in TABLES.items():
        if k.startswith(prefix):
            return v
    raise KeyError(prefix)

LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

def cell_html(text):
    t = html.escape(text)
    t = LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', t)
    t = t.replace(" / ", "<br>")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\{(.+?)\}", r'<span class="cs">\1</span>', t)   # {문구}: 작은 글씨 보조 설명
    t = re.sub(r"(?<=\w)·(?=\w)", "·<wbr>", t)   # 균주 코드 등 긴 ·연결 문자열이 셀 밖으로 넘치지 않게 줄바꿈 허용
    return t

# ------------------------------------------------- 공식 제품명(위키 정본 기준)
OFFICIAL = {
    "알고케어 오메가3": "알고케어 뉴트리션 장용성 초임계 rTG 오메가3",
    "알고케어 프로바이오틱스": "알고케어 뉴트리션 프로바이오틱스",
    "알고케어 멜라토닌": "알고케어 뉴트리션 멜라토닌",
    "알고케어 코큐텐": "알고케어 뉴트리션 장용성 코큐텐",
    "알고케어 루테인지아잔틴": "알고케어 뉴트리션 장용성 루테인지아잔틴",
    "알고케어 시너지마그네슘": "알고케어 시너지 마그네슘",
    "알고케어 밀크씨슬": "알고케어 뉴트리션 밀크씨슬",
    "알고케어 바나바": "알고케어 뉴트리션 바나바",
    "알고케어 홍경천&테아닌": "알고케어 뉴트리션 홍경천&테아닌",
    "알고케어 멀티비타민미네랄": "알고케어 뉴트리션 멀티비타민미네랄",
    "알고케어 비타민D": "알고케어 뉴트리션 비타민D3",
    "알고케어 칼슘&마그네슘": "알고케어 뉴트리션 칼슘&마그네슘",
    "알고케어 보스웰리아": "알고케어 뉴트리션 보스웰리아",
    "알고케어 녹차카테킨": "알고케어 뉴트리션 녹차카테킨",
}
# 노션 제품 행이 이미 정식명이면 그대로 통과(OFFICIAL.get(c, c)) — 이중 매핑 없음

PHARMA_LABEL = "시중 비교 제품"

# 표에서 인쇄물에 맞지 않는 행 라벨 정리
ROW_LABEL = {"판매 링크": "판매처"}

# 비교표 원료사 행(알고케어 열)에 원료사 공식 마크를 붙임: 셀 문구에 나오는 원료사만
TABLE_LOGO_KW = [("Polaris", "polaris"), ("일동바이오사이언스", "ildong"),
                 ("Lute-gen", "lutegen"), ("Indena", "indena"), ("Aquamin", "aquamin"), ("아쿠아민", "aquamin"),
                 ("Albion", "albion"), ("Nektium", "nektium"), ("DSM", "dsm"), ("Laila", "laila"), ("Lactium", "lactium"), ("Shoden", "shoden"), ("Pycnogenol", "pycnogenol")]

TABLE_LOGOS_ON = False   # 비교표 원료사 칸 로고 표시 여부 (v3부터 끔)

def table_logos(label, cell):
    if not TABLE_LOGOS_ON or "원료사" not in label:
        return ""
    keys = []
    for kw, k in TABLE_LOGO_KW:
        if kw in cell and k not in keys and k in LOGOS:
            keys.append(k)
    if not keys:
        return ""
    return '<span class="td-logo">' + "".join(
        f'<img src="img/logos/{LOGOS[k][0]}" alt="{html.escape(LOGOS[k][2])}" style="height:{LOGOS[k][1] * .8:.2f}mm">' for k in keys) + "</span>"

# 비교표 칸 평가 표시: 셀 끝에 [[베스트]] [[우수]] [[동급]] [[평범]] [[열위]] [[비교불가]]
RATE = {"베스트": "best", "우수": "good", "동급": "eq", "동일": "eq", "평범": "mid", "보통": "mid", "열위": "low", "비교불가": "na"}
RATE_RE = re.compile(r"\s*\[\[(베스트|우수|동급|동일|평범|보통|열위|비교불가)(?:\|([^\]]+))?\]\]\s*$")  # [[종류|표시 문구]]

def seal_svg():
    """BEST OVERALL 월계관 마크"""
    leaves = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="4.5" ry="9" transform="rotate({r} {x} {y})"/>'
        for x, y, r in [(20, 30, -25), (17, 47, -45), (22, 63, -65), (33, 76, -85),
                        (100, 30, 25), (103, 47, 45), (98, 63, 65), (87, 76, 85)])
    return ('<svg class="seal laurel" viewBox="0 0 120 100" aria-label="BEST OVERALL">'
            '<g fill="none" stroke="#F47B1A" stroke-width="3" stroke-linecap="round">'
            '<path d="M40 85 C18 72 12 45 22 20"/><path d="M80 85 C102 72 108 45 98 20"/></g>'
            f'<g fill="#F47B1A">{leaves}</g>'
            '<text x="60" y="33" font-size="12" font-weight="800" text-anchor="middle" fill="#F47B1A">1</text>'
            '<text x="60" y="52" font-size="16" font-weight="800" text-anchor="middle" fill="#fff" letter-spacing="1.5">BEST</text>'
            '<text x="60" y="66" font-size="9" font-weight="700" text-anchor="middle" fill="#F47B1A" letter-spacing=".6">OVERALL</text></svg>')

SUMMARY_ROWS = ("요약", "종합 평가")   # 결론 행: 표에서 강조

def render_table(rows, dense=False):
    # 글자 수가 매우 많은 표(멀티 8열 등)만 셀 여백을 줄여 자동 맞춤 글자 크기를 확보
    dense = sum(len(c) for r in rows for c in r) > 2600
    group_row, *body = rows
    ncol = len(group_row)
    # 알고케어 계열 열 판정: 그룹 라벨이 '알고케어'로 시작
    kinds = []
    cur = None
    for i, g in enumerate(group_row):
        if i == 0:
            kinds.append("label"); continue
        if g:
            cur = g
        if cur.startswith("알고케어"):
            kinds.append("algo-pre" if "출시 예정" in cur else "algo-base" if "기존 라인업" in cur else "algo")
        elif cur.startswith("GS"):
            kinds.append("gs")
        else:
            kinds.append("pharma")
    # 그룹 헤더(colspan)
    groups = []
    for i, g in enumerate(group_row[1:], start=1):
        if g:
            groups.append([g, 1, kinds[i]])
        else:
            groups[-1][1] += 1
    h = [f'<table class="cmp{" dense" if dense else ""}">']
    h.append('<colgroup><col class="c-label">' + "".join(
        f'<col class="c-{k}">' for k in kinds[1:]) + "</colgroup>")
    h.append("<thead><tr><th class=\"corner\"></th>")
    for g, span, k in groups:
        label = g
        if k.startswith("algo"):
            label = g.replace(" (출시 예정)", "").replace(" (미국 출시 예정)", "").replace(" (기존 라인업)", "")
            pre = "미국 출시 예정" if "미국" in g else ("출시 예정" if "출시 예정" in g else "기존 라인업" if "기존 라인업" in g else "")
            tag = f'<span class="tag">{pre}</span>' if pre else ""
            h.append(f'<th class="grp {k}" colspan="{span}">{html.escape(label)}{tag}</th>')
        else:
            if k == "pharma":
                label = PHARMA_LABEL
            h.append(f'<th class="grp {k}" colspan="{span}">{html.escape(label)}</th>')
    h.append("</tr>")
    # 제품명 행
    prod = body[0]
    h.append('<tr class="prod"><th class="rl">제품</th>')
    for i, c in enumerate(prod[1:], start=1):
        crown = ""
        if c.endswith("[[BEST OVERALL]]"):
            c = c[:-len("[[BEST OVERALL]]")].rstrip()
            crown = seal_svg()
        name = OFFICIAL.get(c, c)
        inner = f'<div class="th-seal"><span>{cell_html(name)}</span>{crown}</div>' if crown else cell_html(name)
        h.append(f'<th class="{kinds[i]}">{inner}</th>')
    h.append("</tr></thead><tbody>")
    for r in body[1:]:
        lab = ROW_LABEL.get(r[0], r[0])
        h.append(f'<tr{" class=\"summary\"" if lab in SUMMARY_ROWS else ""}><th class="rl">{re.sub(r"\{(.+?)\}", r"<span class='cs'>\1</span>", html.escape(lab))}</th>')
        for i, c in enumerate(r[1:], start=1):
            cls = kinds[i]
            plain = re.sub(r"\s+", "", c)
            if plain in ("-", "없음") or plain.startswith("(개발중)"):
                cls += " mute"
            mark = table_logos(lab, c) if kinds[i].startswith("algo") else ""
            badge = ""
            m = RATE_RE.search(c)
            if m:
                c = c[:m.start()].rstrip()
                badge = f'<span class="rate r-{RATE[m.group(1)]}">{html.escape(m.group(2) or m.group(1))}</span>'
            if lab in ("참고",) + SUMMARY_ROWS:
                cls += " note"
            long_badge = bool(m and m.group(2) and len(m.group(2)) > 6)
            body_html = (f'<div class="rc{" long" if long_badge else ""}"><span>{cell_html(c)}</span>{badge}</div>') if badge else cell_html(c)
            h.append(f'<td class="{cls}">{body_html}{mark}</td>')
        h.append("</tr>")
    h.append("</tbody></table>")
    return "".join(h)

# ------------------------------------------------------------- 콘텐츠
# 핵심 포인트는 노션 「알고케어 제품의 특징」 문구를 사실 그대로 요약
BOTTLES = [
 dict(key="multi-pre", no="01", en="MULTI · PRESTIGE", table="1. 프레스티지 멀티", prerelease=True,
      name="알고케어 프레스티지 멀티미네랄비타민", photo="multi",
      hero="고함량 B군에, Quatrefolic® 활성형 엽산과<br>Metazome™ 비타민C를 더한 프리미엄 멀티", hero_fs="22pt",
      stats=[("Quatrefolic®", "", "활성형 엽산", 1.3), ("1,000", "IU", "비타민D (기준치 250%)"), ("Metazome™", "", "비타민C 200mg", 1.2), ("3,500", "% 이상", "B1 · B2 · B12 (기준치 대비)", 1.15)],
      points=[
        ("Quatrefolic® 활성형 엽산", "국내 건강기능식품에 쓸 수 있는 유일한 활성형 비타민인 활성형 엽산(5-MTHF) 배합"),
        ("Metazome™ 비타민C · 헴철", "체내 흡수율을 고려한 Metazome™ 비타민C, 헴철 배합"),
        ("비타민D 1,000IU · 고함량 B군", "비타민D 1,000IU와 고함량 B군으로, 별도의 비타민D 보충이나 B 컴플렉스 보충이 필요 없는 설계"),
        ("B6 · 지용성 A · K는 보수적 설계", "지용성 비타민 A · K는 1일 영양성분 기준치의 40%로 안전성을 고려한 설계"),
      ],
      core="Quatrefolic® 활성형 엽산, Metazome™ 비타민C에 B군 및 비타민D 고함량을 더한 프리미엄 멀티"),
 dict(key="eye-pre", no="02", en="EYE · PRESTIGE", table="2. 프레스티지 눈 건강", prerelease=True,
      name="알고케어 프레스티지 아이케어", photo="lutein",
      hero="Indena Mirtoselect® 빌베리와<br>아스타잔틴을 더한 프리미엄 눈 건강 보틀",
      stats=[("24", "mg", "Lute-gen® 루테인 · 지아잔틴", 1.3), ("160", "mg", "Mirtoselect® 빌베리", 1.15), ("6", "mg", "아스타잔틴"), ("3", "가지", "기능성 함량 성분")],
      points=[
        ("황반 관리 + 눈 피로 관리", "루테인지아잔틴에 아스타잔틴 · 빌베리를 한 보틀에 담은 프레스티지 눈 케어 라인"),
        ("Indena Mirtoselect® 빌베리 160mg", "다수의 인체시험을 보유한 이탈리아 Indena사의 고농축 Mirtoselect® 개별인정형 빌베리 배합"),
        ("Lute-gen® 루테인 20 + 지아잔틴 4mg", "Lute-gen® 개별인정형 원료로 아스타잔틴 6mg, 빌베리 160mg과 함께 3가지를 기능성 함량으로 충분히 담음"),
        ("눈 건강 시너지 부원료 9종", "결명자 · 구기자추출물 · 아로니아 · 블루베리 등 시너지 부원료 9종을 장용성 연질캡슐 한 알에 담음"),
      ],
      core="루테인 · 아스타잔틴 · 빌베리 3가지를 모두 기능성 함량으로 담은 눈 건강 보틀"),
 # 초안(2026-12-24): 수치 확정 후 갱신 필요
 dict(key="mag-pre", no="03", en="MAGNESIUM · PRESTIGE", table="3. 유기산 마그네슘", table_name="알고케어 시너지 마그네슘", prerelease=True,
      name="알고케어 프레스티지 유기산 마그네슘", photo="mag", pill_tbd=True,
      hero="젖산마그네슘 100%로 채운<br>마그네슘 200mg 유기산 마그네슘 정제", hero_fs="22pt",
      stats=[("100", "%", "젖산마그네슘 (유기산 마그네슘)"), ("200", "mg", "1일 마그네슘 (기준치 63%)"), ("0", "%", "산화마그네슘")],
      points=[
        ("젖산마그네슘 100% 단일 원료", "산화마그네슘 등 다른 형태를 섞지 않고, 마그네슘 전량을 유기산 마그네슘인 젖산마그네슘(마그네슘 락테이트)으로 배합"),
        ("1일 마그네슘 200mg", "시중 젖산마그네슘 정제(1일 125mg)의 1.6배 함량 || 프리벤트라 순수 젖산 마그네슘 125 기준"),
        ("시중에 드문 젖산마그네슘 정제", "젖산마그네슘 제품은 대부분 액상 · 분말. 젖산마그네슘만 담은 건강기능식품 정제는 현재 시중에 1종만 확인 || 2026.12 자사 조사"),
        ("흡수를 고려한 유기산 형태", "인체 연구에서 젖산마그네슘은 산화마그네슘보다 높은 생체이용률을 보임 || Firoz & Graber, 2001"),
      ],
      core="산화마그네슘 없이 젖산마그네슘 100%로, 1일 마그네슘 200mg을 정제에 담은 유기산 마그네슘"),
 dict(key="omega", no="04", en="OMEGA-3", table="4. 오메가3",
      name="알고케어 뉴트리션 장용성 초임계 rTG 오메가3", photo="omega", pillcap="rTG 소형 캡슐 377mg",
      hero="글로벌 프리미엄 프랑스 Polaris사,<br>rTG 80% 고순도를 장용성 코팅 캡슐에",
      stats=[("80", "%", "오메가3 농도"), ("Polaris", "", "프랑스 프리미엄 오메가3 원료사"), ("3 : 2", "", "EPA : DHA 함량 별도 관리")],
      points=[
        ("프랑스 Polaris 원료", "IFOS 5-Star 인증으로 순도·안전성·품질을 검증받은 프리미엄 오메가3 원료사", "polaris"),
        ("오메가3 농도 80%로 최상급", "비교 제품군 중 가장 높은 농도"),
        ("순도 높은 rTG 형태로, 맞춤 조절 용이", "1알 EPA+DHA 300mg. 2~3알로 식약처 기능성 용량(500·600·900mg)에 맞춰 섭취"),
        ("장용성 코팅 · EPA:DHA 함량 별도 관리", "어취와 더부룩함을 줄인 장용성 코팅. EPA 180 : DHA 120mg으로 각각의 함량을 별도 관리(3:2)"),
      ],
      core="Polaris 원료 · 농도 80% · rTG · 장용성 코팅 · EPA:DHA 함량 별도 관리, 다섯 가지를 모두 갖춘 유일한 제품"),
 dict(key="probio", no="05", en="PROBIOTICS", table="5. 프로바이오틱스",
      name="알고케어 뉴트리션 프로바이오틱스", photo="probio", pillcap="장용 코팅 캡슐 200mg",
      hero="일동바이오사이언스 국내 특허 균주 5종,<br>균체 4중 코팅(Q-Shield®)에 장용 코팅까지",
      stats=[("500억 / 100억", "", "투입균수 / 보장균수", 1.15), ("5", "종", "특허 균주 IDCC", 0.55), ("4중 균체 코팅 + 장용 코팅 캡슐", "", "균체 + 캡슐 이중 보호", 1.75, 0.7)],
      points=[
        ("일동바이오사이언스 특허 균주 5종", "한국인 대상 임상 및 안전성 평가 보유", "ildong"),
        ("보장균수 100억, 투입 500억", "투입 균수를 그대로 공개"),
        ("균체 4중 코팅 + 장용 코팅", "위산을 지나 장까지 닿도록 이중 보호. 두 기술을 함께 갖춘 유일한 제품"),
        ("캡슐 수로 균수 조절", "더 높은 균수가 필요한 사람은 영양설계 알고리즘에 따라 캡슐 수를 늘려 맞춤 조절"),
      ],
      core="특허 균주 · 투입 균수 공개 · 균체 4중 코팅과 장용 코팅, 세 가지를 모두 갖춘 유일한 제품"),
]


# PDF에서 뺀 보틀(2026-12-24). 다시 넣으려면 BOTTLES로 옮기고 표 제목 접두어를 맞추면 됨
ARCHIVED = [
 dict(key="sleep-pre", no="02", en="SLEEP · PRESTIGE", table="2. 프레스티지 수면", prerelease=True,
      name="알고케어 프레스티지 수면 케어", photo="mela",
      hero="라임과피추출물에 테아닌·유단백가수분해물·가바를 더한<br>수면 올인원 보틀", hero_fs="21pt",
      stats=[("300", "mg", "BENESOMNO™ 라임과피추출물", 1.35), ("300", "mg", "유단백가수분해물", 1.1), ("200", "mg", "L-테아닌"), ("50", "mg", "가바")],
      points=[
        ("개별인정형 라임과피추출물 300mg", "수면의 질 개선에 도움을 줄 수 있는 개별인정형 원료(제2025-26호)를 1일 기능성 함량을 담음"),
        ("유단백가수분해물 300mg", "수면의 질 개선 기능성을 인정받은 고시형 원료를 함께 담아, 수면 기능성 원료 2종을 한 보틀에"),
        ("테아닌 200mg", "'스트레스로 인한 긴장완화에 도움을 줄 수 있는' 기능성을 가진 테아닌 배합으로, 수면과 함께 스트레스 케어도 신경 쓴 보틀"),
        ("수면 시너지 부원료 9종 함유", "가바 50mg과 함께 레몬밤 · 타트체리 · 감태추출물 · 캐모마일 등 함유"),
      ],
      core="라임과피 · 유단백가수분해물 · 테아닌 3가지 기능성 원료를 한 보틀에 담은 수면 올인원"),
 dict(key="stress-pre", no="04", en="STRESS · PRESTIGE", table="4. 프레스티지 스트레스", prerelease=True,
      name="알고케어 프레스티지 스트레스 케어", photo="rhod",
      hero="Affron® 사프란에 홍경천·테아닌을 더한<br>프리미엄 스트레스 올인원 보틀",
      stats=[("28", "mg", "Affron® 사프란 추출물"), ("300", "mg", "홍경천 추출물"), ("200", "mg", "L-테아닌")],
      points=[
        ("개별인정형 사프란 추출물 Affron®", "28mg 소량으로 스트레스로 인한 긴장 완화에 도움을 줄 수 있는 개별인정형 원료 배합"),
        ("홍경천 · 테아닌 기능성 함량 설계", "홍경천 추출물: 스트레스로 인한 피로 개선에 도움을 줄 수 있음 / 테아닌: 스트레스로 인한 긴장완화에 도움을 줄 수 있음"),
        ("베이직 보틀보다 함량을 높인 홍경천", "베이직 홍경천&테아닌 보틀(200mg)보다 홍경천 함량을 300mg로 높여, 스트레스로 인한 피로 관리까지 충분히 담은 설계"),
        ("스트레스 관련 시너지 부원료 9종", "레몬밤 · 캐모마일 · 패션플라워 등 / 비타민B6 0.45mg"),
      ],
      core="Affron® 사프란 · 홍경천 · 테아닌 3가지 원료를 기능성 함량으로 담은 스트레스 올인원"),
]
PAGES = [b for b in BOTTLES if not b.get("toc_only")]   # 수면은 비교 조사 끝나면 페이지 추가

LOGO_BLACK = (ROOT / "assets" / "algocare.svg").read_text().replace("#FAF9F9", "#0A0909")
LOGO_WHITE = (ROOT / "assets" / "algocare.svg").read_text()

def logo(dark=False, h=14):
    svg = LOGO_WHITE if dark else LOGO_BLACK
    return svg.replace('width="98" height="22"', f'height="{h}" width="{h*98/22:.1f}"', 1)

PAGE_NO = [0]

def footer(dark=False, src=True):
    PAGE_NO[0] += 1
    note = "내부용 / 대외비 · 자료 기준 2026.11.30" if src else "내부용 / 대외비"
    return (f'<footer class="ft"><span class="ft-logo">{logo(dark, 11)}</span>'
            f'<span class="ft-note">{note}</span><span class="ft-no">{PAGE_NO[0]:02d}</span></footer>')

def stats_html(stats):
    # 튜플 (값, 단위, 설명[, 칸 너비 비율[, 값 글자 배율]]) — 긴 값은 칸을 넓히고 글자를 줄여 한 줄 유지
    def one(t):
        v, u, l, *opt = t
        st = f' style="flex:{opt[0]}"' if opt else ""
        vs = f' style="font-size:min({2 * opt[1]:.2f}em,{24 * opt[1]:.1f}pt);white-space:nowrap;line-height:{1.1 / opt[1]:.2f}"' if len(opt) > 1 else ""
        return (f'<div class="stat"{st}><div class="sv"{vs}>{html.escape(v)}<small>{html.escape(u)}</small></div>'
                f'<div class="sl">{html.escape(l)}</div></div>')
    return f'<div class="stats{" many" if len(stats) > 3 else ""}">' + "".join(one(t) for t in stats) + "</div>"

# 원료사 로고(공식 마크 원본 · 출처는 img/logos/SOURCES.md). 포인트 튜플의 3번째 값(키 또는 키 튜플)로 지정
# key: (파일, 높이 mm — 워드마크/심벌 비율 차이를 눈으로 맞춘 값, 대체 텍스트)
LOGOS = {   # 4번째 값: 밝은 색 마크를 다른 로고와 같은 회색 농도로 맞추는 보정(필터) — 형태·비율은 원본 그대로
    "polaris": ("polaris.png", 3.6, "Polaris", "dark"),
    "ildong":  ("ildong.png", 2.8, "Ildong Bioscience", "dark"),
    "lactium": ("lactium.png", 5.6, "Lactium", ""),
    "shoden":  ("shoden.png", 3.2, "Shoden", ""),
    "pycnogenol": ("pycnogenol.png", 2.6, "Pycnogenol", ""),
    "kaneka":  ("kaneka.svg", 5.0, "Kaneka Nutrients", "dark"),
    "lutegen": ("lutegen.png", 6.2, "Lute-gen", "dark"),
    "indena":  ("indena.svg", 4.4, "Indena", ""),
    "aquamin": ("aquamin.png", 6.0, "Aquamin", ""),
    "albion":  ("albion.svg", 5.0, "Albion Minerals", ""),
    "nektium": ("nektium.png", 3.4, "Nektium", ""),
    "dsm":     ("dsm.svg", 2.6, "dsm-firmenich", ""),
    "laila":   ("laila.png", 6.8, "Laila Nutra", "dark"),
}

POINT_LOGOS_ON = False   # 요약 장 포인트 제목 옆 원료사 로고 표시 여부 (v3부터 끔)

def logos_html(keys):
    if not POINT_LOGOS_ON or not keys:
        return ""
    if isinstance(keys, str):
        keys = (keys,)
    imgs = "".join(f'<img class="{LOGOS[k][3]}" src="img/logos/{LOGOS[k][0]}" alt="{html.escape(LOGOS[k][2])}" style="height:{LOGOS[k][1]}mm">'
                   for k in keys if k in LOGOS)
    return f'<span class="pt-logo">{imgs}</span>' if imgs else ""

def desc_html(d):
    # "본문 || 보충 설명" → 보충 설명은 작은 회색 괄호 글씨
    if "||" in d:
        body, note = (x.strip() for x in d.split("||", 1))
        return f'{html.escape(body).replace(" / ", "<br>")} <span class="pt-note">({html.escape(note)})</span>'
    return html.escape(d).replace(" / ", "<br>")

def points_html(points, cols=2):
    return f'<div class="points cols{cols}">' + "".join(
        f'<div class="pt"><div class="pt-n">{i:02d}</div><div><h4><span class="pt-t">{html.escape(p[0])}</span>{logos_html(p[2] if len(p) > 2 else None)}</h4>'
        f'<p>{desc_html(p[1])}</p></div></div>'
        for i, p in enumerate(points, 1)) + "</div>"

# ---------------------------------------------- 히어로 비주얼 시안 (VISUAL=duo|lens|studio)
# 기본값 classic = 기존 디자인(보틀 사진 + 우하단 알약 썸네일). 시안은 VISUAL 환경변수로만 켜짐.
import os
DEFAULT_VISUAL = "duo"   # 2026-11-04 사용자 선택: A안(duo) + 실물 크기 알약
VISUAL = os.environ.get("VISUAL", DEFAULT_VISUAL)
SUFFIX = "" if VISUAL == DEFAULT_VISUAL else f"_{VISUAL}"

# 실물 크기(1:1) 알약 — 1일 섭취 알 수: algocare-bottle-info 스킬 references/bottle-spec-and-dosage.md 「허가서상 1일 섭취량」
# 치수 출처: 정제 5.1mm 구형 = 같은 문서 제형 열 · 노션 위키 「알고케어 영양제 3D 렌더 기준」(지름 확인)
#           #3 경질캡슐 15.9×5.8mm = 위키 값(3호 기준) + 업계 규격표(Lonza Vcaps Ø5.57/5.83mm, 닫힌 길이 15.7~15.9mm)
#           연질캡슐 OV 7.5 약 12.6×7.6mm = 업계 표준(ChinaHealthSource 소프트젤 몰드 표 7.5 Oval 0.38~0.46mL, TES/Technophar 표 6.2~7.5 minims). 길이 12.6mm에 맞춤
#           연질캡슐 OV2 = mm 출처 없음 → 캡션 '확인 중', 눈금자 생략 (렌더 크기는 위키 추정 10.5mm)
PILLSPEC = {  # key: (1일 알 수, 종류, 길이 mm, 확정 여부)
    "multi": (8, "tab", 5.1, True), "rhod": (6, "tab", 5.1, True), "milk": (3, "tab", 5.1, True),
    "vitd": (1, "tab", 5.1, True), "banaba": (1, "tab", 5.1, True), "mag": (7, "tab", 5.1, True),
    "calmag": (14, "tab", 5.1, True), "catechin": (7, "tab", 5.1, True), "boswellia": (8, "tab", 5.1, True),
    "mela": (7, "tab", 5.1, True),
    "omega": (3, "soft", 12.6, True), "coq": (1, "soft", 12.6, True), "lutein": (1, "soft", 12.6, True),
    "probio": (1, "hard", 15.9, True),
}

def real_pills(k):
    return _real_pills(k).replace('<div class="rp-scale"><i></i><span>0</span><span>10mm</span></div>', "")
def _cap_fix(h):
    return re.sub(r'<div class="vd-cap">.*?</div>', '', h)
def _real_pills(k):
    return _cap_fix(__real_pills(k))
def __real_pills(k):
    n, kind, L, ok = PILLSPEC[k]
    gap = 1.5 if kind == "tab" else 2.2
    per = n if n <= 8 else -(-n // 2)
    if kind == "hard":   # 자사몰 실물은 흰 캡슐, Drive 누끼(노란 정제)는 불일치 → 중립 실루엣
        one = f'<i class="rp-hard" style="width:{L}mm;height:5.8mm"></i>'
    else:
        one = f'<img class="rp" src="img/cut/{k}_pill11.png" style="width:{L}mm">'
    pills = f'<div class="rp-row" style="width:{per * (L + gap):.2f}mm;gap:{gap}mm {gap}mm">' + one * n + "</div>"
    unit = "정" if kind == "tab" else "캡슐"
    if kind == "tab":
        cap = f"실물 크기 · Ø5.1mm · 1일 {n}{unit}"
    elif kind == "hard":
        cap = f"실물 크기 · 15.9×5.8mm · 1일 {n}{unit}"
    elif ok:
        cap = f"실물 크기 · 약 12.6×7.6mm · 1일 {n}{unit}"
    else:
        cap = f"1일 {n}{unit} · 캡슐 실측 치수 확인 중"
    scale = ('<div class="rp-scale"><i></i><span>0</span><span>10mm</span></div>' if ok else "")
    return f'<div class="vd-real">{pills}{scale}<div class="vd-cap"><span>{"ACTUAL SIZE · 1:1" if ok else "DAILY SERVING"}</span><b>{cap}</b></div></div>'

PILL_TBD = '<div class="vd-real"><div class="vd-cap"><b>1일 섭취 정 수 확정 중</b></div></div>'

def photo_visual(b):
    src = f'img/prestige/{b["photo"]}_bottle.jpg' if b.get("prerelease") else f'img/{b["photo"]}_bottle.jpg'
    bt = f'background-image:url({src})'
    pl = f'background-image:url(img/{b["photo"]}_pill.jpg)'
    cap = html.escape(b.get("pillcap", ""))
    if VISUAL == "duo":      # A. 세로 2단: 보틀 + 알약 매크로 스트립, 같은 톤·같은 캡션 체계
        nm = b["name"]
        for pre in ("알고케어 뉴트리션 ", "알고케어 "):
            if nm.startswith(pre):
                brand, prod = pre.strip(), nm[len(pre):]; break
        else:
            brand, prod = "알고케어", nm
        label = (f'<div class="vd-name"><span>{html.escape(brand)}</span>'
                 f'<b>{html.escape(prod).replace("프레스티지 ", "프레스티지<br>", 1)}</b></div>')
        return (f'<div class="visual v-duo"><div class="vd-top" style="{bt}">{label}</div>'
                f'<div class="vd-bot">{PILL_TBD if b.get("pill_tbd") else real_pills(b["photo"])}</div></div>')
    if VISUAL == "lens":     # B. 보틀 전면 + 원형 매크로 렌즈, 리더 라인과 캡션으로 보틀에 연결
        return (f'<div class="visual v-lens" style="{bt}"><div class="vl-line"></div>'
                f'<figure class="vl-fig"><div class="vl-lens" style="{pl}"></div>'
                f'<figcaption><span>1 UNIT · ACTUAL</span>{cap}</figcaption></figure></div>')
    if VISUAL == "studio":   # C. 단일 구성 패널: 같은 프레임의 보틀 카드 + 알약 카드 + 캡션
        return (f'<div class="visual v-studio"><div class="vs-card vs-bottle" style="{bt}"></div>'
                f'<div class="vs-row"><div class="vs-card vs-pill" style="{pl}"></div>'
                f'<div class="vs-cap"><span>{b["no"]} · {html.escape(b["en"])}</span><b>{cap}</b>'
                f'<i>보틀 속 한 알</i></div></div></div>')
    if VISUAL == "scene":    # D. 단일 연출 장면: Drive 보틀 누끼 + 바닥의 알약 누끼 3~5알, 공통 접지 그림자·반사
        return scene_visual(b)
    raise ValueError(VISUAL)

import json
CUT = ROOT / "img" / "cut"
CUTMETA = json.loads((CUT / "meta.json").read_text()) if (CUT / "meta.json").exists() else {}
# 알약 배치 (중심 x mm, 바닥 y mm, 크기 mm, 회전) — 모든 보틀 공통
SCENE_PILLS = [(22, 187, 21, -14), (81, 181, 16, 18), (12, 166, 10, 32), (67, 167, 11.5, -24), (90, 161, 7, 6)]
SCENE_FALLBACK = {"probio": "photo"}   # 보틀 누끼 없음 + Drive 알약 누끼가 자사몰 실물(흰 캡슐)과 달라 자사몰 보틀 사진 사용

def _rgba(hexc, a):
    h = hexc.lstrip("#"); return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"

def scene_visual(b):
    k = b["photo"]; m = CUTMETA.get(k, {})
    tint = m.get("tint", "#d8d0c6")
    style = f'--tint:{_rgba(tint, .20)};--tint2:{_rgba(tint, .08)}'
    cap = f'<div class="sc-cap">{html.escape(b.get("pillcap", ""))}</div>'
    pill = f"img/cut/{k}_pill.png"
    pr = m.get("pill_ratio", 1)
    def pills(spec):
        out = []
        for i, (x, y, sz, rot) in enumerate(spec):
            w = sz * min(pr, 1) if pr < 1 else sz; h = w / pr * .8
            out.append(f'<div class="sc-p d{i}" style="left:{x - w/2:.1f}mm;top:{y - h:.1f}mm;width:{w:.1f}mm;height:{h:.1f}mm">'
                       f'<img src="{pill}" style="transform:rotate({rot}deg)"></div>')
        return "".join(out)
    if (CUT / f"{k}_bottle.png").exists():
        bw = 112 * m["ratio"]
        bot = (f'<div class="sc-bottle" style="left:{(104 - bw)/2:.1f}mm;width:{bw:.1f}mm">'
               f'<img class="sc-b" src="img/cut/{k}_bottle.png"><img class="sc-r" src="img/cut/{k}_bottle.png"></div>'
               f'<div class="sc-shadow"></div>')
        return f'<div class="visual v-scene" style="{style}"><div class="sc-floor"></div>{bot}{pills(SCENE_PILLS)}{cap}</div>'
    if SCENE_FALLBACK.get(k) == "photo" or not (CUT / f"{k}_pill.png").exists():
        return (f'<div class="visual v-scene sc-photo" style="{style}"><div class="sc-ph" '
                f'style="background-image:url(img/{k}_bottle.jpg)"></div>{cap}</div>')
    # 보틀 누끼가 없는 보틀: 알약 하나를 크게 세운 같은 장면 (pill-only)
    big = 56 if pr >= .8 else 44
    hw = big * (pr if pr < 1 else 1); hh = hw / pr
    hero = (f'<div class="sc-hero" style="left:{(104 - hw)/2:.1f}mm;top:{150 - hh:.1f}mm;width:{hw:.1f}mm;height:{hh:.1f}mm">'
            f'<img class="sc-b" src="{pill}"><img class="sc-r" src="{pill}"></div><div class="sc-shadow sm"></div>')
    return (f'<div class="visual v-scene sc-pillonly" style="{style}"><div class="sc-floor"></div>{hero}'
            f'{pills([SCENE_PILLS[0], SCENE_PILLS[1], SCENE_PILLS[2], SCENE_PILLS[4]])}{cap}</div>')

KEY_TOP = "ALL" if os.environ.get("KEYTOP", "ALL") == "ALL" else set()   # KEY 박스를 수치 바로 아래(포인트 위)로 올림. KEYTOP=NONE이면 하단 배치

def hero_page(b):
    pre = b.get("prerelease")
    if b.get("photo") and VISUAL != "classic":
        visual = photo_visual(b)
    elif b.get("photo"):
        visual = (f'<div class="visual photo" style="background-image:url(img/{b["photo"]}_bottle.jpg)">'
                  f'<div class="pill" style="background-image:url(img/{b["photo"]}_pill.jpg)"></div></div>')
    else:
        visual = (f'<div class="visual dark"><div class="vd-in"><div class="vd-badge">{b["badge"]}</div>'
                  f'<div class="vd-en">{b["en"]}</div><div class="vd-rule"></div>'
                  f'<div class="vd-sub">{"미국 출시 예정" if "USA" in b["badge"] and "PRESTIGE" not in b["badge"] else "출시 예정"}</div></div>'
                  f'<div class="vd-logo">{logo(False, 13)}</div></div>')
    if b.get("split"):
        body = '<div class="split">' + "".join(
            f'<div class="sp"><div class="sp-lab">{s["label"]}</div><div class="sp-sub">{html.escape(s["sub"])}</div>'
            f'<h3 class="sp-hero">{s["hero"]}</h3>{points_html(s["points"], 1)}</div>' for s in b["split"]) + "</div>"
        content = (f'<div class="eyebrow"><b>{b["no"]}</b><span>{b["en"]}</span><em>출시 예정</em></div>'
                   f'<div class="pname">{html.escape(b["name"])}</div>{body}')
    else:
        content = (f'<div class="eyebrow"><b>{b["no"]}</b><span>{b["en"]}</span>{"<em>출시 예정</em>" if pre else ""}</div>'
                   + ("" if (VISUAL == "duo" and b.get("photo")) else f'<div class="pname">{html.escape(b["name"])}</div>') +
                   f'<h1 class="hero"{f' style="font-size:{b["hero_fs"]};white-space:nowrap"' if b.get("hero_fs") else ""}>{b["hero"]}</h1>'
                   f'{stats_html(b["stats"])}'
                   + (f'<div class="core-wrap top"><div class="core"><span>KEY</span>{html.escape(b["core"])}</div></div>'
                      f'{points_html(b["points"])}' if (KEY_TOP == "ALL" or b["key"] in KEY_TOP) else
                      f'{points_html(b["points"])}'
                      f'<div class="core-wrap"><div class="core"><span>KEY</span>{html.escape(b["core"])}</div></div>'))
    if b.get("next"):
        content += f'<div class="nextline"><i>▶</i><span>{b["next"]}</span></div>'
    return f'<section class="page hp">{visual}<div class="content">{content}</div>{footer()}</section>'

def table_page(b, rows, title_extra=""):
    ncols = len(rows[0])
    dense = ncols >= 7
    return (f'<section class="page tp"><header class="tp-h"><div class="eyebrow"><b>{b["no"]}</b><span>{b["en"]}</span><i>COMPARISON</i></div>'
            f'<h2>{html.escape(b.get("table_name", b["name"]))}{title_extra} <span>vs 비교 제품</span></h2></header>'
            f'<div class="tp-body">{render_table(rows, dense)}</div>'
            f'<div class="legend">'
            + ('<span class="lg algo-pre"></span>알고케어 출시 예정 ' if any("출시 예정" in g for g in rows[0]) else '') +
            ('<span class="lg algo-base"></span>알고케어 기존 라인업 ' if any("기존 라인업" in g for g in rows[0]) else '') +
            ('<span class="lg algo"></span>알고케어 ' if rows[0][1] == "알고케어" else '') +
            f'<span class="lg pharma"></span>{PHARMA_LABEL}'
            + ('<span class="lg-note">월 환산가는 판매처 판매가 기준(구매 단위에 따라 상이), 묶음 구매 시 더 낮아질 수 있음<br>'
               '제조 베스트: 식약처 2025 건강기능식품 생산실적 상위 20개사(법인 기준) / 「-」 미표기 · 미확인 / 「없음」 해당 성분 없음</span>'
               if any(x[0] == "제조" for x in rows) else '') +
            f'</div>{footer()}</section>')

COVER = os.environ.get("COVER", "pills")   # dark: 오메가3·바나바 다크 연출컷 / pills: 알약 원형 배치(룩북)

def cover():
    img = {"dark": "cover_dark", "pills": "cover_pills"}[COVER]
    return (f'<section class="page cover cv-{COVER}"><div class="cv-photo" style="background-image:url(img/{img}.jpg)"></div>'
            f'<div class="cv-top">{logo(COVER == "dark", 20)}<span>내부용 / 대외비 · 2026.12</span></div>'
            f'<div class="cv-main"><div class="cv-kicker">ALGOCARE PREMIUM BOTTLE</div>'
            f'<h1>알고케어 프리미엄 5종<br><b>보틀 품질 자료</b></h1>'
            f'<div class="cv-rule"></div><div class="cv-meta">5 BOTTLES · 2026.12</div></div></section>')

def lineup(appendix=None):
    rows = []
    for b in BOTTLES:
        if b.get("split"):
            for s in b["split"]:
                rows.append((b["no"], s["sub"].split(" · ")[0], s["hero"], True))
        else:
            rows.append((b["no"], b["name"], b["hero"].replace("<br>", " "), b.get("prerelease")))
    items = "".join(
        f'<div class="lu{" pre" if pre else ""}"><div class="lu-no">{no}</div><div class="lu-tx">'
        f'<div class="lu-nm">{html.escape(nm)}{"<em>출시 예정</em>" if pre else ""}</div>'
        f'<div class="lu-hero">{hero}</div></div></div>'
        for no, nm, hero, pre in rows)
    if appendix:   # 상세판: 본문 뒤 APPENDIX가 있음을 라인업(목차)에서 알림
        items += (f'<div class="lu lu-ax"><div class="lu-no">별첨]</div><div class="lu-tx">'
                  f'<div class="lu-nm">APPENDIX · p.{appendix[0]:02d}–{appendix[1]:02d}<span class="ax-sub">보틀별 상세 비교 정보</span></div>'
                  f'</div></div>')
        rows = rows + [None]
    return (f'<section class="page lineup"><header class="tp-h">'
            f'<h2>알고케어 프레스티지 보틀 품질 비교 자료 목차</h2></header><div class="lu-grid dense" style="grid-template-columns:1fr;grid-template-rows:repeat({len(rows)},1fr);bottom:30mm">{items}</div>{footer()}</section>')


TOC = os.environ.get("TOC", "arc")
TOC_CSS = """<style>
.toc2 .tc-row{display:grid;grid-template-columns:30mm 12mm 1fr 62mm;align-items:center;border-bottom:0.4pt solid var(--line)}
.toc2 .tc-list{position:absolute;left:14mm;right:14mm;top:44mm;bottom:20mm;display:grid;grid-template-rows:repeat(5,1fr)}
.toc2 .tc-pill{display:flex;align-items:center;justify-content:center;height:100%}
.toc2 .tc-pill img{width:17mm;filter:drop-shadow(0 1.2mm 1.6mm rgba(0,0,0,.18))}
.toc2 .tc-no{font-size:22pt;font-weight:700;color:var(--orange);letter-spacing:.02em}
.toc2 .tc-nm{font-size:13pt;font-weight:700;letter-spacing:-0.03em;color:var(--ink)}
.toc2 .tc-nm em{font-style:normal;margin-left:2mm;font-size:6.2pt;padding:.2mm 1.6mm;border:0.5pt solid var(--orange);color:var(--orange-d);border-radius:5mm;vertical-align:2.5pt;font-weight:500}
.toc2 .tc-hero{margin-top:1.4mm;font-size:8.4pt;color:var(--ink2);letter-spacing:-0.01em}
.toc2 .tc-sub{display:flex;flex-direction:column;gap:2.2mm;font-size:8.6pt;color:var(--ink2)}
.toc2 .tc-sub div{display:flex;align-items:baseline;gap:2mm}
.toc2 .tc-sub span{white-space:nowrap}
.toc2 .tc-sub i{flex:1;border-bottom:0.6pt dotted var(--line2);transform:translateY(-1mm)}
.toc2 .tc-sub b{font-weight:700;color:var(--ink);letter-spacing:.04em}
.toc2.arc .tc-list{left:102mm}
.toc2.arc .tc-row{grid-template-columns:16mm 1fr 42mm;column-gap:5mm}.toc2.arc .tc-hero{white-space:nowrap;font-size:9.4pt}.toc2.arc .tc-sub{font-size:9.4pt}.toc2.arc .tc-nm em{font-size:6.8pt}
.toc2.arc .tc-nm{font-size:13.6pt}
.toc2 .arcbox{position:absolute;left:0;top:0;bottom:11mm;width:170mm;background:linear-gradient(90deg,#e6d8cb 0%,#e9ddd1 30%,#f1e8df 50%,#f9f5f1 66%,#FEFEFE 80%);overflow:hidden}
.toc2 .arcbox svg{position:absolute;left:0;top:0}
.toc2 .ap{position:absolute;transform:translate(-50%,-50%);display:flex;align-items:center;justify-content:center}.toc2 .ap span{position:absolute;left:100%;margin-left:3mm;top:50%;transform:translateY(-50%)}
.toc2 .ap img{filter:drop-shadow(0.9mm 0.35mm 0.35mm rgba(74,52,34,.42)) drop-shadow(1.8mm 0.8mm 1.4mm rgba(74,52,34,.16))}
.toc2 .ap span{font-size:8pt;font-weight:700;color:var(--orange);letter-spacing:.06em}
.toc2 .arc-cap{position:absolute;left:14mm;top:13mm;font-size:6.6pt;letter-spacing:.22em;color:#7a7068;font-weight:600;line-height:1.9}.toc2 .arc-cap b{display:block;letter-spacing:.02em;font-weight:500;font-size:6.4pt}
</style>"""

def toc_pill(k):
    if PILLSPEC[k][1] == "hard":
        return ('<i style="display:block;width:15.9mm;height:5.8mm;border-radius:3mm;background:linear-gradient(180deg,#fff,#e9e6e1 70%,#d8d3cc);'
                'filter:drop-shadow(0.9mm 0.35mm 0.35mm rgba(74,52,34,.42)) drop-shadow(1.8mm 0.8mm 1.4mm rgba(74,52,34,.16))"></i>')
    return f'<img src="img/cut/{k}_pill11.png" style="width:{PILLSPEC[k][2]}mm">'

def lineup(appendix=None):
    rows = []
    for i, b in enumerate(BOTTLES):
        hp = 2 + 2 * i
        sub = (f'<div class="tc-sub"><div><span>보틀 개요</span><i></i><b>p.{hp:02d}</b></div>'
               f'<div><span>퀄리티 비교표</span><i></i><b>p.{hp + 1:02d}</b></div></div>')
        nm = (f'<div><div class="tc-nm">{html.escape(b["name"])}{"<em>출시 예정</em>" if b.get("prerelease") else ""}</div>'
              f'<div class="tc-hero">{b["hero"].replace("<br>", " ")}</div></div>')
        pill = f'<div class="tc-pill"><img src="img/cut/{b["photo"]}_pill11.png"></div>'
        rows.append((pill if TOC == "list" else "") + f'<div class="tc-no">{b["no"]}</div>{nm}{sub}')
    import math as _m
    _rowh = (210 - 44 - 20) / len(BOTTLES)
    _ys = [44 + _rowh * (i + .5) for i in range(len(rows))]
    _cy = (_ys[0] + _ys[-1]) / 2
    _xs = [_m.sqrt(72 * 72 - (y - _cy) ** 2) for y in _ys]
    _ind = [(x - min(_xs)) * .35 if TOC == "arc" else 0 for x in _xs]
    items = "".join(f'<div class="tc-row" style="padding-left:{_ind[i]:.1f}mm">{r}</div>' for i, r in enumerate(rows))
    arc = ""
    if TOC == "arc":
        # 반원: 중심 (0, 96.5mm), 반지름 66mm. 정제 4개를 반원 위에 배치
        import math
        # 목차 줄 중심 높이에 정제를 맞춤: 목록 top 33mm, bottom 22mm → 4행
        rowh = (210 - 44 - 20) / len(BOTTLES)
        ys = [44 + rowh * (i + .5) for i in range(len(BOTTLES))]
        cy, R = (ys[0] + ys[-1]) / 2, 72
        pts = []
        for i, b in enumerate(BOTTLES):
            y = ys[i]; x = math.sqrt(R * R - (y - cy) ** 2)
            pts.append(f'<div class="ap" style="left:{x:.1f}mm;top:{y:.1f}mm">{toc_pill(b["photo"])}</div>')
        arc = ('<div class="arcbox">' + "".join(pts) + '<div class="arc-cap">5 BOTTLES</div></div>')
    head = '<header class="tp-h"' + (' style="padding-left:102mm;position:relative"' if TOC == "arc" else "") + '><h2 style="font-size:22pt;margin-top:12mm">알고케어 프리미엄 보틀 5종</h2></header>'
    return (f'{TOC_CSS}<section class="page lineup toc2{" arc" if TOC == "arc" else ""}">{arc}{head}'
            f'<div class="tc-list">{items}</div>{footer()}</section>')

def closing():
    pillars = [
        ("SOURCE", "글로벌 프리미엄 원료를 씁니다", "Polaris · Indena · DSM · Gnosis MenaQ7® · Laila SERRATRIN® · 일동바이오사이언스 외 — 성분마다 검증된 프리미엄 원료사 원료 선별"),
        ("DOSE", "미니정제 알 수 조절로 개인별 맞춤 실현", "오메가3 · 멜라토닌 · 비타민D · 칼슘&마그네슘 포함 모든 보틀 — 고정 1회분이 아닌 정 · 캡슐 단위 맞춤 조절 알고리즘"),
        ("DESIGN", "설계 단계부터 중복 섭취를 막습니다", "매일 필요한 비타민 · 미네랄은 멀티비타민미네랄 하나로 — 나머지는 멀티비타민미네랄과 중복 걱정 없이, 필요한 성분만 담은 설계"),
    ]
    cards = "".join(f'<div class="pl"><div class="pl-en">{e}</div><h3>{t}</h3><p>{html.escape(d).replace(' — ', '<br>')}</p></div>' for e, t, d in pillars)
    return (f'<section class="page closing"><div class="cl-in"><div class="cv-kicker">WHY ALGOCARE</div>'
            f'<h1>글로벌 프리미엄 원료로, 나에게 딱 맞춘 영양 설계<br><b>알고케어는 다릅니다.</b></h1><div class="pillars">{cards}</div></div>'
            f'<div class="cl-logo">{logo(True, 22)}</div></section>')

CSS = (ROOT / "deck.css").read_text(encoding="utf-8") + (ROOT / "visual_options.css").read_text(encoding="utf-8") + ".hp .content .hero{margin-top:calc(1.15em + 7mm)}" + ".cmp td.pharma+td.pharma,.cmp th.pharma+th.pharma{border-left:0.35pt solid #E6E0D8}" + """
/* 알고케어 기존 라인업 열: 프레스티지(다크)보다 한 단계 낮은 웜 톤 */
th.grp.algo-base{background:#8A7B6E;color:#FEFEFE;border-top:1.2mm solid #D9B48F}
th.grp.algo-base .tag{color:#FEFEFE;border-color:#FEFEFE}
tr.prod th.algo-base{background:#9A8B7E;color:#FEFEFE;border-bottom-color:#D9B48F}
td.algo-base{background:#F5EFE8;color:var(--ink)}
td.algo-base.mute{color:#A9A39C}
table.cmp tr.summary td.algo-base{background:#F8E6D5;color:var(--ink)}
.lg.algo-base{background:#9A8B7E}
"""

pages = [cover(), lineup()]
PAGE_OF = {}
for b in PAGES:
    pages.append(hero_page(b))
    PAGE_OF[b["key"]] = PAGE_NO[0]
    if b["table"]:
        pages.append(table_page(b, tbl(b["table"])))
pages.append(closing())
# 본문의 p.{{PAGE:키}} 를 실제 쪽 번호로 치환
pages = [re.sub(r"\{\{PAGE:([\w-]+)\}\}", lambda m: f"{PAGE_OF[m.group(1)]:02d}", p) for p in pages]

doc = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<title>알고케어 프리미엄 보틀 5종 품질 자료 (현대백화점 VIP)</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>{CSS}</style></head><body>{''.join(pages)}<script>
function fit(box, el, lo, hi, unit){{ // el 글자 크기를 box 안에 들어가는 최대값으로
  let a=lo,b=hi;
  for(let i=0;i<14;i++){{const m=(a+b)/2; el.style.fontSize=m+unit;
    if(box.scrollHeight>box.clientHeight+0.5 || el.getBoundingClientRect().bottom>box.getBoundingClientRect().bottom+0.5) b=m; else a=m;}}
  el.style.fontSize=a+unit;
}}
document.fonts.ready.then(()=>{{
  document.querySelectorAll('.tp-body').forEach(bx=>fit(bx,bx.querySelector("table"),5.5,11,"pt"));
  document.querySelectorAll('.hp .content').forEach(c=>fit(c,c,8,14,"pt"));
  document.body.dataset.fitted='1';
}});
</script></body></html>"""
(ROOT / "deck_full_현대백화점_프레스티지보틀.html").write_text(re.sub(r"\(가칭\)\s*", "", doc), encoding="utf-8")
print("pages:", len(pages))

