#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
병원 데모 템플릿 빌드 스크립트
  config/hospitals/{slug}.json  →  dist/{slug}/index.html
전체:  python3 scripts/build.py
하나:  python3 scripts/build.py --hospital sample-01
"""
import argparse
import html
import json
import os
import shutil
import sys
from datetime import datetime, timezone, timedelta

try:
    from zoneinfo import ZoneInfo
    KST = ZoneInfo("Asia/Seoul")
except Exception:  # pragma: no cover
    KST = timezone(timedelta(hours=9))

ASSET_V = "20261213b"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_DIR = os.path.join(ROOT, "config", "hospitals")
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
PUBLIC = os.path.join(ROOT, "public")

DAY_ORDER = ["mon", "tue", "wed", "thu", "fri", "sat"]
DAY_KO = {"mon": "월", "tue": "화", "wed": "수", "thu": "목", "fri": "금", "sat": "토", "sun": "일"}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


# ---------------------------------------------------------------- icons
ICONS = {
    "cold": '<path d="M10 13.5V5a2 2 0 0 1 4 0v8.5a4 4 0 1 1-4 0z"/><path d="M12 9v5"/>',
    "stomach": '<path d="M8 4v5.5c0 4 2.7 6.5 6 6.5 2.8 0 4.5-1.8 4.5-4"/><path d="M8 13.5c0 2.5 1.8 4.5 4.5 4.5"/>',
    "heart": '<path d="M12 20s-7-4.3-7-9a3.8 3.8 0 0 1 7-1.9A3.8 3.8 0 0 1 19 11c0 4.7-7 9-7 9z"/><path d="M8.5 12h2l1-2 1.5 3.5 1-1.5h1.5"/>',
    "check": '<path d="M12 3.5 19 6v5.5c0 4.2-3 7.3-7 8.5-4-1.2-7-4.3-7-8.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "shot": '<path d="m14 4 6 6"/><path d="m17 7-9 9-3.5.9.9-3.5 9-9z"/><path d="m6.5 13.5 4 4"/>',
    "doc": '<path d="M7 3.5h6.5L18 8v12.5H7z"/><path d="M13.5 3.5V8H18"/><path d="M9.5 12h5M9.5 15h3.5"/>',
    "tooth": '<path d="M8 4.5c1.6-1 2.6-.5 4-.5s2.4-.5 4 .5c1.6 1 2 3 1.6 5.2-.3 1.8-.8 3-1 4.6-.2 1.6-.4 4.7-1.6 4.7s-1.2-3.6-3-3.6-1.8 3.6-3 3.6-1.4-3.1-1.6-4.7c-.2-1.6-.7-2.8-1-4.6C6 7.5 6.4 5.5 8 4.5z"/>',
    "clean": '<path d="M5 19h6"/><path d="M9 16.5 17 4.5"/><path d="M13.5 6.5 9 4"/><path d="M16 10.5l4 1"/>',
    "gum": '<path d="M7 5c1.5-.8 2.5-.4 3.8-.4S13.5 4.2 15 5c1.4.8 1.8 2.6 1.5 4.4-.3 1.5-1.2 3-2.2 4.6"/><path d="M4.5 17.5c1.8 0 2.2-1.3 3.6-1.3s2 1.3 3.9 1.3 2.5-1.3 3.9-1.3 1.8 1.3 3.6 1.3"/>',
    "implant": '<path d="M12 3.5v3"/><path d="M9.5 7h5l-.6 3H10z"/><path d="M10.2 10 12 20.5 13.8 10"/><path d="M10.6 12.6h2.8M11 15.2h2M11.4 17.8h1.2"/>',
    "child": '<circle cx="12" cy="7" r="2.6"/><path d="M12 9.6v5.2"/><path d="m12 11.4-3 2.2M12 11.4l3 2.2"/><path d="m12 14.8-1.6 4.4M12 14.8l1.6 4.4"/>',
    "align": '<path d="M4.5 8.5c2-1.6 4.6-2.4 7.5-2.4s5.5.8 7.5 2.4"/><path d="M4.5 15.5c2 1.6 4.6 2.4 7.5 2.4s5.5-.8 7.5-2.4"/><path d="M12 9v6"/>',
    "neck": '<circle cx="9.5" cy="7" r="2.4"/><path d="M9.5 9.4v4.2h4"/><path d="M6.5 20c.4-3 1.5-4.6 3-5.6"/><path d="M15.5 12.5c2 .6 3.2 2.4 3.5 4.6"/>',
    "moon": '<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/>',
    "flower": '<circle cx="12" cy="12" r="2"/><path d="M12 10c0-2 .8-4 0-5-.8 1 0 3 0 5zM14 12c2 0 4 .8 5 0-1-.8-3 0-5 0zM12 14c0 2-.8 4 0 5 .8-1 0-3 0-5zM10 12c-2 0-4-.8-5 0 1 .8 3 0 5 0z"/>',
    "car": '<path d="M4 15.5h16"/><path d="M5.5 15.5 7 9.5h10l1.5 6"/><circle cx="8" cy="17.5" r="1.6"/><circle cx="16" cy="17.5" r="1.6"/><path d="M4 13.5h16v2"/>',
    "leaf": '<path d="M19 5c0 8-4.5 12-9 12-2 0-3.5-.7-4.5-1.8C4 12.5 6 8 10.5 7c3-.6 6-1 8.5-2z"/><path d="M5.5 19c1.5-4 4-7 8-9"/>',
    "phone": '<path d="M8 3.5h3l1.2 3-2 1.4a11 11 0 0 0 5 5l1.4-2 3 1.2v3c0 1.1-.9 2-2 2A15.5 15.5 0 0 1 6 5.5c0-1.1.9-2 2-2z"/>',
    "pin": '<path d="M12 21s6-5.2 6-10a6 6 0 1 0-12 0c0 4.8 6 10 6 10z"/><circle cx="12" cy="11" r="2.2"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="9.5" rx="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    "menu": '<path d="M4 8h16M4 13h16M4 18h11"/>',
    "nav": '<path d="m4 11 8-6.5 8 6.5"/><path d="M6.5 9.8V19h11V9.8"/>',
    "calendar": '<rect x="4" y="6" width="16" height="14" rx="2.4"/><path d="M8 3.5V7M16 3.5V7M4 10.5h16"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "plus": '<path d="M12 5.5v13M5.5 12h13"/>',
    "camera": '<path d="M4 8.5h3l1.4-2h7.2L17 8.5h3v9.5H4z"/><circle cx="12" cy="13" r="3.2"/>',
}


def icon(name, cls="", label=None):
    d = ICONS.get(name, ICONS["check"])
    aria = ' role="img" aria-label="%s"' % esc(label) if label else ' aria-hidden="true"'
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"%s>%s</svg>') % (cls, aria, d)


# ---------------------------------------------------------------- helpers
def to_min(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hm(mins):
    return "%02d:%02d" % (mins // 60, mins % 60)


def day_slots(doc, day):
    """(오전, 점심, 오후) 문자열로 반환."""
    hours = doc["hours"].get(day)
    if not hours:
        return ("휴진", "—", "—")
    o, c = to_min(hours[0]), to_min(hours[1])
    lunch = doc.get("lunch")
    if not lunch:
        return (hm(o) + "–" + hm(c), "—", "—")
    ls, le = to_min(lunch[0]), to_min(lunch[1])
    if c <= ls:                      # 오전만 진료 (토요일)
        return (hm(o) + "–" + hm(c), "—", "—")
    if o >= le:                      # 오후만 진료
        return ("—", "—", hm(o) + "–" + hm(c))
    if c <= le:                      # 점심이 끝나면 진료 종료 (토요일 14:00 등)
        return (hm(o) + "–" + hm(ls), hm(ls) + "–" + hm(le), "—")
    return (hm(o) + "–" + hm(ls), hm(ls) + "–" + hm(le), hm(le) + "–" + hm(c))


def status_at(doc, now):
    key = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"][now.weekday()]
    hours = doc["hours"].get(key)
    mins = now.hour * 60 + now.minute
    if not hours:
        return ("off", "오늘 휴진", doc.get("closedNote", ""))
    o, c = to_min(hours[0]), to_min(hours[1])
    lunch = doc.get("lunch")
    if mins < o:
        return ("closed", "진료 전", "오늘 %s 시작" % hours[0])
    if lunch and to_min(lunch[0]) <= mins < to_min(lunch[1]):
        return ("lunch", "점심시간", "%s–%s" % (lunch[0], lunch[1]))
    if mins >= c:
        return ("closed", "진료 종료", "오늘 %s–%s" % (hours[0], hours[1]))
    return ("open", "진료 중", "오늘 %s–%s" % (hours[0], hours[1]))


def hours_row(doc, idx):
    """idx: 0=오전 1=점심 2=오후 → 6칸 셀 문자열"""
    cells = []
    for day in DAY_ORDER:
        slots = day_slots(doc, day)
        val = slots[idx]
        if val in ("휴진", "—"):
            cls = "off" if val == "휴진" else "muted"
            cells.append('<td class="%s">%s</td>' % (cls, val))
        else:
            a, _, b = val.partition("–")
            cls = ' class="lunchcell"' if idx == 1 else ""
            cells.append('<td%s><span class="t1">%s</span><span class="t2">–%s</span></td>'
                         % (cls, esc(a), esc(b)))
    return "".join(cells)


# ---------------------------------------------------------------- sections
def sec_watermark(doc):
    return f'''
<div class="wm-bar" role="note">
  <b>무료 시안 미리보기</b><span class="wm-sep">·</span>48시간 후 자동 삭제
  <span class="wm-sep">·</span>{esc(doc["name"])}
</div>'''


def sec_header(doc):
    mark_icon = {"internal": "plus", "dental": "tooth", "hanbang": "leaf"}.get(doc.get("theme"), "plus")
    return f'''
<header class="site-head">
  <a class="brand" href="#top" aria-label="{esc(doc["name"])} 홈으로">
    <span class="brand-mark" aria-hidden="true">{icon(mark_icon, "ico")}</span>
    <span>
      <span class="brand-name">{esc(doc["name"])}</span>
      <span class="brand-en">{esc(doc.get("nameEn", ""))}</span>
    </span>
  </a>
  <div class="head-actions">
    <button class="icon-btn m-only" type="button" data-lock="call" aria-label="전화하기">
      {icon("phone", "ico")}
    </button>
    <button class="head-call" type="button" data-lock="call">
      {icon("phone", "ico")}{esc(doc["phone"])}
    </button>
    <button class="icon-btn" type="button" id="nav-toggle" aria-expanded="false"
            aria-controls="site-nav" aria-label="메뉴 열기">
      {icon("menu", "ico")}
    </button>
  </div>
</header>
<nav class="nav-panel" id="site-nav" aria-hidden="true" aria-label="주요 메뉴">
  <a href="#hours"><span>진료시간</span><em>오늘 진료 · 요일별</em></a>
  <a href="#specialty"><span>진료과목</span><em>증상으로 찾기</em></a>
  <a href="#doctor"><span>의료진</span><em>진료하는 사람</em></a>
  <a href="#location"><span>오시는 길</span><em>주차 · 지하철</em></a>
  <a href="#fees"><span>비급여 안내</span><em>항목 · 금액</em></a>
  <a href="#faq"><span>자주 묻는 질문</span><em>예약 · 준비물</em></a>
</nav>'''


def sec_hero(doc, now):
    st, label, sub = status_at(doc, now)
    return f'''
<section class="hero" id="top">
  <span class="ring ring-a" aria-hidden="true"></span>
  <span class="ring ring-b" aria-hidden="true"></span>
  <div class="hero-inner">
    <p class="hero-label">{esc(doc["typeLabel"])}</p>
    <div class="status" data-status data-state="{st}">
      <span class="dot"></span><span data-status-label>{esc(label)}</span>
    </div>
    <h1><span>{esc(doc["heroLine1"])}</span><span>{esc(doc["heroLine2"])}</span></h1>
    <p class="hero-sub">{esc(doc["tagline"])}</p>
    <div class="hero-cta">
      <button class="btn btn-light" type="button" data-lock="call">
        {icon("phone", "ico")}전화하기
      </button>
      <button class="btn btn-outline-light" type="button" data-lock="book">
        {icon("calendar", "ico")}예약하기
      </button>
    </div>
  </div>
  <span class="hero-watermark" aria-hidden="true">{esc(doc["name"])} · 무료 시안</span>
</section>'''


def sec_hours(doc, now):
    st, label, sub = status_at(doc, now)
    heads = "".join('<th scope="col" data-day-head="%s">%s</th>' % (d, DAY_KO[d]) for d in DAY_ORDER)
    cols = "".join('<col data-col="%s">' % d for d in DAY_ORDER)
    note_lunch = doc.get("lunch")
    lunch_txt = ("점심 %s–%s" % (note_lunch[0], note_lunch[1])) if note_lunch else "점심시간 없음"
    return f'''
<div class="hours-wrap">
  <div class="card hours-card">
    <div class="hours-head">
      <h2>진료시간</h2>
      <p data-hours-sub>{esc(sub)}</p>
    </div>
    <table class="hours-table">
      <caption class="sr-only">요일별 진료시간</caption>
      <colgroup><col class="lbl">{cols}</colgroup>
      <thead><tr><th class="rowlabel" scope="col"><span class="sr-only">구분</span></th>{heads}</tr></thead>
      <tbody>
        <tr><th class="rowlabel" scope="row">오전</th>{hours_row(doc, 0)}</tr>
        <tr><th class="rowlabel" scope="row">점심</th>{hours_row(doc, 1)}</tr>
        <tr><th class="rowlabel" scope="row">오후</th>{hours_row(doc, 2)}</tr>
      </tbody>
    </table>
    <div class="hours-note">
      <span><i class="warn-dot"></i>{esc(lunch_txt)}</span>
      <span><i></i>{esc(doc.get("closedNote", ""))}</span>
      <span><i></i>{esc(doc.get("lastEntry", ""))}</span>
    </div>
  </div>
</div>'''


def sec_strip(doc):
    cells = ""
    for s in doc["stats"]:
        if s.get("pending"):
            cells += ('<div class="pending"><b class="tnum">%s</b><span>%s</span>'
                      '<em>등록 대기 중</em></div>') % (esc(s["value"]), esc(s["label"]))
        else:
            cells += '<div><b class="tnum">%s</b><span>%s</span></div>' % (esc(s["value"]), esc(s["label"]))
    return f'''
<div class="strip reveal" aria-label="병원 기본 정보">{cells}</div>
<p class="strip-note">※ 연수·인원·실적은 병원 자료를 받은 뒤 실제 값으로 바뀝니다.</p>'''


def sec_specialty(doc):
    cards = ""
    for s in doc["specialties"]:
        cards += f'''
  <a class="spec" href="#hours">
    <span class="spec-ico">{icon(s["icon"])}</span>
    <span class="spec-txt"><b>{esc(s["label"])}</b><span>{esc(s["sub"])}</span></span>
  </a>'''
    return f'''
<section class="section" id="specialty">
  <div class="sec-head reveal">
    <p class="eyebrow">증상으로 찾기</p>
    <h2>이런 증상으로<br>찾아오십니다</h2>
    <p>증상 이름 그대로 보시면 됩니다. 진료 후 필요한 검사는 그 자리에서 안내합니다.</p>
  </div>
  <div class="spec-grid reveal">{cards}
  </div>
</section>'''


def sec_doctor(doc):
    out = ""
    for d in doc["doctors"]:
        if d.get("pending"):
            out += f'''
  <div class="doctor pending reveal">
    <div class="doctor-photo ph" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2"
           stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="9" r="3.4"/><path d="M5.5 20c.8-3.4 3.4-5.2 6.5-5.2s5.7 1.8 6.5 5.2"/>
      </svg>
      <span>사진</span>
    </div>
    <div>
      <p class="doctor-name">의료진 정보 등록 대기 중</p>
      <p class="doctor-title">이름 · 자격 · 약력 · 프로필 사진</p>
      <ul class="doctor-bio">
        <li>이름 — 병원 자료 전달 후 반영</li>
        <li>자격 — 병원 자료 전달 후 반영</li>
        <li>약력 — 병원 자료 전달 후 반영</li>
      </ul>
      <p class="pending-note">{esc(d.get("reason", ""))}</p>
    </div>
  </div>'''
            continue
        bio = "".join("<li>%s</li>" % esc(b) for b in d["bio"])
        tags = "".join('<span class="tag">%s</span>' % esc(t) for t in d["tags"])
        out += f'''
  <div class="doctor reveal">
    <img class="doctor-photo" src="{esc(d["photo"])}?v={ASSET_V}" alt="{esc(d["name"])} {esc(d["title"])} 사진"
         width="320" height="400" loading="lazy" decoding="async">
    <div>
      <p class="doctor-name">{esc(d["name"])}<em>{esc(doc["typeLabel"])}</em></p>
      <p class="doctor-title">{esc(d["title"])}</p>
      <ul class="doctor-bio">{bio}</ul>
      <div class="tags">{tags}</div>
    </div>
  </div>'''
    return f'''
<section class="section" id="doctor">
  <div class="sec-head reveal">
    <p class="eyebrow">진료하는 의사</p>
    <h2>진료하는 사람</h2>
    <p>의료진 소개는 병원에서 받은 자료로만 채웁니다.<br>아직 받지 못한 항목은 비워 두었습니다.</p>
  </div>{out}
</section>'''


def sec_philosophy(doc):
    lines = "".join("<p>%s</p>" % esc(l) for l in doc["philosophy"]["lines"])
    return f'''
<section class="philosophy">
  <blockquote class="reveal">
    {lines}
    <span class="sign">{esc(doc["philosophy"]["sign"])}</span>
  </blockquote>
</section>'''


def sec_facilities(doc):
    figs = ""
    for f in doc["facilities"]:
        figs += f'''
  <figure class="fac">
    <div class="fac-ph">{icon("camera")}<span>사진 등록 대기</span></div>
    <figcaption><b>{esc(f["name"])}</b><span>{esc(f["desc"])}</span></figcaption>
  </figure>'''
    return f'''
<section class="section" id="facility">
  <div class="sec-head reveal">
    <p class="eyebrow">시설</p>
    <h2>공간과 장비</h2>
    <p>시설 사진은 병원에서 받은 뒤 이 자리에 들어갑니다.<br>사진과 설명을 함께 넣으면 됩니다.</p>
  </div>
  <div class="fac-row reveal">{figs}
  </div>
</section>'''


def sec_location(doc):
    d = doc["directions"]
    parking = "".join("<small>%s</small>" % esc(p) for p in d["parking"][1:])
    return f'''
<section class="section" id="location">
  <div class="sec-head reveal">
    <p class="eyebrow">주차 · 대중교통</p>
    <h2>오시는 길</h2>
  </div>
  <div class="loc-grid">
    <div class="map-card reveal">
      <div class="map-figure">
        <img src="/img/map-{doc["slug"]}.jpg?v={ASSET_V}" alt="{esc(doc["name"])} 위치 지도" loading="lazy" decoding="async">
        <span class="map-pin" aria-hidden="true"></span>
        <span class="map-scale">예시 지도 · OpenStreetMap</span>
      </div>
      <div class="addr">
        <b>{esc(doc["address"])}</b>
        <p class="addr-sub">{esc(d["landmark"])}</p>
      </div>
      <ul class="info-list">
        <li><span class="k">주차</span><span class="v">{esc(d["parking"][0])}{parking}</span></li>
        <li><span class="k">지하철</span><span class="v">{esc(d["transit"])}</span></li>
      </ul>
    </div>
    <div class="reveal">
      <button class="btn btn-primary" type="button" data-lock="directions" style="width:100%;min-height:50px">
        {icon("pin", "ico")}카카오맵으로 길찾기
      </button>
      <p class="fees-foot" style="margin-top:10px">길찾기 링크는 정식 오픈 시 실제 주소로 연결됩니다.</p>
    </div>
  </div>
</section>'''


def sec_fees(doc):
    rows = "".join(
        '<tr><th scope="row">%s</th><td>%s</td></tr>' % (esc(f["item"]), esc(f["price"]))
        for f in doc["fees"]
    )
    return f'''
<section class="section" id="fees">
  <div class="sec-head reveal">
    <p class="eyebrow">게시 항목</p>
    <h2>비급여 진료비</h2>
    <p>건강보험이 적용되지 않는 항목의 금액입니다.
       <span class="inline-pending">금액 예시</span></p>
  </div>
  <div class="fees reveal">
    <table>
      <caption class="sr-only">비급여 진료비 항목과 금액</caption>
      <tbody>{rows}</tbody>
    </table>
    <p class="fees-foot">
      게시일 {esc(doc["feesUpdatedAt"])} · {esc(doc.get("feesNote", ""))}
    </p>
  </div>
</section>'''


def sec_faq(doc):
    items = ""
    for i, f in enumerate(doc["faq"]):
        items += f'''
    <details name="faq"{' open' if i == 0 else ''}>
      <summary>{esc(f["q"])}</summary>
      <p class="a">{esc(f["a"])}</p>
    </details>'''
    return f'''
<section class="section" id="faq">
  <div class="sec-head reveal">
    <p class="eyebrow">예약 전 확인</p>
    <h2>자주 묻는 질문</h2>
    <p>전화 전에 확인하시면 대기 시간을 줄일 수 있습니다.</p>
  </div>
  <div class="faq reveal">{items}
  </div>
</section>'''


def sec_footer(doc):
    return f'''
<footer>
  <div class="footer-inner">
    <div>
      <p class="f-brand">{esc(doc["name"])}</p>
      <dl>
        <dt>주소</dt><dd>{esc(doc["address"])}</dd>
        <dt>전화</dt><dd class="tnum">{esc(doc["phone"])}</dd>
        <dt>진료</dt><dd>{esc(doc.get("closedNote", ""))}</dd>
        <dt>대표</dt><dd>○○○ <span class="f-pending">등록 대기</span></dd>
        <dt>사업자</dt><dd class="tnum">000-00-00000</dd>
      </dl>
      <div class="f-links">
        <a href="#" data-lock="policy">개인정보처리방침</a>
        <a href="#fees">비급여 진료비</a>
        <a href="#location">오시는 길</a>
      </div>
    </div>
    <div>
      <p class="f-note">
        본 페이지는 홈페이지 제작 <b>시안</b>이며 실제 의료기관의 광고가 아닙니다.
        상호·주소·전화번호·진료시간·인원·수치는 레이아웃 확인을 위한 예시로, 실제 정보와 다릅니다.
        의료법 제56조·제57조에 따라 치료 후기, 전후 사진, 비급여 할인, 최상급 표현은 사용하지 않았습니다.
      </p>
      <div class="badges">
        <span>비급여 진료비 게시</span>
        <span>개인정보 최소 수집</span>
        <span>샘플 데이터</span>
      </div>
      <p class="copy">© 2026 {esc(doc["name"])} · 무료 시안 (48시간 미리보기)</p>
    </div>
  </div>
</footer>'''


def sec_cta(doc):
    return f'''
<div class="cta-bar" role="group" aria-label="빠른 연결">
  <button class="btn btn-primary" type="button" data-lock="call">
    {icon("phone", "ico")}전화
  </button>
  <button class="btn btn-ghost" type="button" data-lock="book">
    {icon("calendar", "ico")}예약
  </button>
  <button class="btn btn-ghost" type="button" data-lock="directions">
    {icon("pin", "ico")}길찾기
  </button>
</div>'''


def sec_modal(doc):
    return f'''
<div class="modal" id="lock-modal" role="dialog" aria-modal="true" aria-labelledby="lock-title" aria-hidden="true">
  <div class="modal-card">
    <div class="modal-ico">{icon("lock", "ico")}</div>
    <h3 id="lock-title">정식 오픈 시 활성화되는 버튼입니다</h3>
    <p>시안 상태라 전화·예약·길찾기가 열리지 않습니다.
       정식 오픈을 하면 실제 번호와 예약 주소로 연결됩니다.</p>
    <div class="modal-actions">
      <button class="btn btn-primary" type="button" data-modal-close data-modal-focus>확인했습니다</button>
      <button class="btn btn-ghost" type="button" data-modal-close>닫기</button>
    </div>
  </div>
</div>'''


# ---------------------------------------------------------------- page
def json_ld(doc):
    data = {
        "@context": "https://schema.org",
        "@type": "MedicalClinic",
        "name": doc["name"],
        "description": doc["seo"]["desc"],
        "address": {"@type": "PostalAddress", "streetAddress": doc["address"],
                    "addressCountry": "KR"},
        "telephone": doc["phone"],
        "medicalSpecialty": doc["typeLabel"],
        "geo": {"@type": "GeoCoordinates", "latitude": doc["geo"]["lat"], "longitude": doc["geo"]["lng"]},
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
             "opens": doc["hours"]["mon"][0], "closes": doc["hours"]["mon"][1]}
        ],
        "isAccessibleForFree": False,
    }
    return json.dumps(data, ensure_ascii=False, indent=None)


def render(doc, now):
    css_v = "20261213a"
    js_v = "20261213a"
    theme = doc.get("theme", "internal")
    serif = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
             '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700&display=swap">'
             ) if theme == "hanbang" else ""
    clinic_cfg = json.dumps({
        "id": doc["id"], "hours": doc["hours"], "lunch": doc.get("lunch"),
        "closedNote": doc.get("closedNote", ""), "hospitalType": theme,
    }, ensure_ascii=False).replace("</", "<\\/")

    return f'''<!DOCTYPE html>
<html lang="ko" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="theme-color" content="#0E2A33">
<title>{esc(doc["seo"]["title"])}</title>
<meta name="description" content="{esc(doc["seo"]["desc"])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(doc["name"])} — 무료 시안 미리보기">
<meta property="og:description" content="{esc(doc["tagline"])}">
<meta property="og:image" content="/img/og-{doc["slug"]}.jpg?v={ASSET_V}">
<meta name="format-detection" content="telephone=no">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
{serif}<link rel="stylesheet" href="/styles.css?v={css_v}">
<script type="application/ld+json">{json_ld(doc)}</script>
</head>
<body>
{sec_watermark(doc)}
{sec_header(doc)}
<main>
{sec_hero(doc, now)}
{sec_hours(doc, now)}
{sec_strip(doc)}
{sec_specialty(doc)}
{sec_doctor(doc)}
{sec_philosophy(doc)}
{sec_facilities(doc)}
{sec_location(doc)}
{sec_fees(doc)}
{sec_faq(doc)}
</main>
{sec_footer(doc)}
{sec_cta(doc)}
{sec_modal(doc)}
<script>window.__CLINIC__ = {clinic_cfg};</script>
<script src="/app.js?v={js_v}" defer></script>
</body>
</html>
'''


def render_gallery(docs):
    cards = ""
    swatches = {"internal": "#0B4F6C", "dental": "#1D6FB8", "hanbang": "#5F6D43"}
    GRADS = {
        "internal": "linear-gradient(155deg,#136a89,#0B4F6C 55%,#07303f)",
        "dental": "linear-gradient(155deg,#2f86cf,#1D6FB8 55%,#104869)",
        "hanbang": "linear-gradient(155deg,#7a8a58,#5F6D43 55%,#3c462a)",
    }
    for d in docs:
        cards += f'''
    <a class="g-card" href="/{d["slug"]}/">
      <div class="g-thumb" style="background:{GRADS.get(d["theme"], "#0B4F6C")}"><b>{esc(d["name"])}</b></div>
      <div class="g-body">
        <span class="g-type" style="color:{swatches.get(d["theme"], "#0B4F6C")}">{esc(d["typeLabel"])}</span>
        <b>{esc(d["name"])}</b>
        <span class="g-tag">{esc(d["tagline"])}</span>
        <span class="g-url">/{esc(d["slug"])}</span>
      </div>
    </a>'''
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>병원 홈페이지 데모 — 컷포인트</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;background:#0B1216;color:#EAF0F3;font-family:"Pretendard Variable",Pretendard,-apple-system,"Noto Sans KR",sans-serif;
       -webkit-font-smoothing:antialiased;padding:56px 24px 80px}}
  .wrap{{max-width:1000px;margin:0 auto}}
  .top{{display:flex;align-items:baseline;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:8px}}
  h1{{font-size:26px;letter-spacing:-.03em;margin:0;font-weight:700}}
  .sub{{color:#8A9AA5;font-size:13px;line-height:1.7;margin:10px 0 34px;max-width:64ch}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}}
  .g-card{{background:#111B21;border:1px solid #1E2B33;border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;
          transition:transform .2s ease,border-color .2s ease}}
  .g-card:hover{{transform:translateY(-3px);border-color:#33474F}}
  .g-thumb{{height:170px;display:grid;place-items:center;color:#fff}}
  .g-thumb b{{font-size:19px;letter-spacing:-.02em;font-weight:700;opacity:.92}}
  .g-body{{padding:16px 18px 18px;display:grid;gap:5px}}
  .g-type{{font-size:11px;letter-spacing:.1em;text-transform:uppercase;font-weight:700}}
  .g-body b{{font-size:17px;letter-spacing:-.02em}}
  .g-tag{{font-size:12.5px;color:#93A4AE}}
  .g-url{{font-size:11.5px;color:#5E707A;margin-top:6px;font-variant-numeric:tabular-nums}}
  .note{{margin-top:34px;padding:16px 18px;border:1px solid #1E2B33;border-radius:12px;background:#0F171C;
        color:#93A4AE;font-size:12.5px;line-height:1.8}}
  .note b{{color:#CFE0E8}}
</style>
</head>
<body>
<div class="wrap">
  <div class="top"><h1>병원 홈페이지 데모</h1><span style="color:#5E707A;font-size:12px">컷포인트 · 내부 확인용</span></div>
  <p class="sub">동네의원 1페이지 시안 3종(내과·치과·한의원). 390px 모바일 기준으로 만들었고,
     상단 워터마크 · 버튼 잠금 · 48시간 만료가 걸려 있습니다. 실제 병원에 보낼 때는 상호·주소·전화·진료시간만 바꾸면 됩니다.</p>
  <div class="grid">{cards}
  </div>
  <div class="note">
    <b>만료 확인:</b> <code>/sample-01/?expired=1</code> 로 접속하면 만료 화면을 볼 수 있습니다.<br>
    <b>안내:</b> 모든 시안은 예시 데이터입니다. 의료법 제56·57조에 따라 치료 후기·전후 사진·비급여 할인·최상급 표현은 넣지 않았습니다.
  </div>
</div>
</body>
</html>
'''


def render_frame(scale=1):
    """390px 모바일 화면 확인용 프레임 (검수·스크린샷용). scale=2면 두 배 확대."""
    w = 390 * scale
    z = str(scale)
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>390px 미리보기</title>
<style>
  html,body{margin:0;background:#dfe6ea}
  body{width:WIDTHpx}
  iframe{display:block;width:390px;border:0;margin:0;background:#fff;
         transform-origin:top left;transform:scale(ZOOM)}
</style>
</head>
<body>
<iframe id="f" height="4200" title="미리보기"></iframe>
<script>
  var q = new URLSearchParams(location.search);
  var f = document.getElementById('f');
  f.src = q.get('p') || '/sample-01/';
  f.src += (f.src.indexOf('?') > -1 ? '&' : '?') + 'v=' + Date.now();
  var h = parseInt(q.get('h') || '4200', 10);
  f.height = h;
  f.style.height = (h * ZOOM) + 'px';
</script>
</body>
</html>'''.replace('WIDTH', str(w)).replace('ZOOM', z)


def render_mframe(scale=2):
    """실제 390x844 모바일 뷰포트 프레임 — position:fixed CTA/모달 확인용."""
    z = str(scale)
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>모바일 뷰포트 미리보기</title>
<style>
  html,body{margin:0;background:#dfe6ea;font-family:-apple-system,sans-serif}
  .stage{width:390px;height:844px;margin:16px auto 0;transform:scale(ZOOM);transform-origin:top center}
  iframe{width:390px;height:844px;border:0;background:#fff;border-radius:14px;
         box-shadow:0 20px 50px -20px rgba(0,0,0,.35)}
</style>
</head>
<body>
<div class="stage"><iframe id="f" title="모바일 미리보기"></iframe></div>
<script>
  var f = document.getElementById('f');
  f.src = '/sample-01/?v=' + Date.now();
</script>
</body>
</html>'''.replace('ZOOM', z)


def render_404():
    return '''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>페이지를 찾을 수 없습니다</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0B1216;color:#EAF0F3;
font-family:-apple-system,"Noto Sans KR",sans-serif;text-align:center;padding:24px}
a{color:#7FE3C0;text-decoration:none;font-size:14px;border-bottom:1px solid rgba(127,227,192,.4);padding-bottom:2px}
h1{font-size:20px;margin:0 0 10px}p{color:#8A9AA5;font-size:13.5px;margin:0 0 22px}</style></head>
<body><div><h1>페이지를 찾을 수 없습니다</h1><p>주소가 바뀌었거나 만료된 시안입니다.</p><a href="/">데모 목록으로</a></div></body></html>'''


def build(only=None):
    with open(os.path.join(SRC, "styles.css"), encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(SRC, "app.js"), encoding="utf-8") as f:
        js = f.read()

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST, exist_ok=True)

    # 정적 자산
    for name in ("styles.css",):
        with open(os.path.join(DIST, name), "w", encoding="utf-8") as f:
            f.write(css)
    with open(os.path.join(DIST, "app.js"), "w", encoding="utf-8") as f:
        f.write(js)

    img_dst = os.path.join(DIST, "img")
    os.makedirs(img_dst, exist_ok=True)
    for fn in os.listdir(os.path.join(PUBLIC, "img")):
        if fn.endswith(".webp") or fn.endswith(".jpg"):
            shutil.copy2(os.path.join(PUBLIC, "img", fn), os.path.join(img_dst, fn))

    docs = []
    for fn in sorted(os.listdir(CFG_DIR)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(CFG_DIR, fn), encoding="utf-8") as f:
            docs.append(json.load(f))

    now = datetime.now(KST)
    samples = {}
    for doc in docs:
        if only and doc["slug"] != only:
            continue
        out_dir = os.path.join(DIST, doc["slug"])
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render(doc, now))
        samples[doc["slug"]] = {"expiresAt": doc["preview"]["expiresAt"], "name": doc["name"]}
        print("built", doc["slug"], "→", os.path.join("dist", doc["slug"], "index.html"))

    with open(os.path.join(DIST, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_gallery(docs))

    with open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nDisallow: /sample-\nDisallow: /\n\n")

    with open(os.path.join(DIST, "_headers"), "w", encoding="utf-8") as f:
        f.write("""/*
  X-Robots-Tag: noindex, nofollow
  Referrer-Policy: strict-origin-when-cross-origin
  X-Content-Type-Options: nosniff

/sample-*
  Cache-Control: public, max-age=300

/img/*
  Cache-Control: public, max-age=86400
""")

    with open(os.path.join(DIST, "_samples.json"), "w", encoding="utf-8") as f:
        json.dump(samples, f, ensure_ascii=False, indent=2)

    os.makedirs(os.path.join(DIST, "qa", "zoom"), exist_ok=True)
    os.makedirs(os.path.join(DIST, "qa", "m"), exist_ok=True)
    os.makedirs(os.path.join(DIST, "qa", "raw"), exist_ok=True)
    with open(os.path.join(DIST, "qa", "m", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_mframe(1.25))
    with open(os.path.join(DIST, "qa", "raw", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_mframe(1))
    with open(os.path.join(DIST, "qa", "zoom", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_frame(2))
    os.makedirs(os.path.join(DIST, "qa"), exist_ok=True)
    with open(os.path.join(DIST, "qa", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_frame())

    with open(os.path.join(DIST, "404.html"), "w", encoding="utf-8") as f:
        f.write(render_404())

    # 함수에서 쓸 만료 목록 생성
    gen = os.path.join(ROOT, "functions", "_samples.generated.js")
    with open(gen, "w", encoding="utf-8") as f:
        f.write("// build.py 가 자동 생성 — 직접 수정하지 마세요\n")
        f.write("export const SAMPLES = " + json.dumps(samples, ensure_ascii=False, indent=2) + ";\n")
    print("wrote", os.path.relpath(gen, ROOT))
    return docs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hospital", default=None)
    args = ap.parse_args()
    build(args.hospital)
