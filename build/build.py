#!/usr/bin/env python3
"""Збирає звітний HTML-документ (index.html) із текстових файлів build/content/*.txt.

Запуск:  python3 build/build.py

Розмітка файлів вмісту:
  @section N | English title | Українська назва
  @intro                     — текст панелі «Зміст курсу»
  @task Назва                — нова панель «Практичне завдання № k»
  @tests                     — панель «Тести»
  @extra Назва               — додаткова панель (сертифікат, кабінет тощо)
  @h Підзаголовок
  @code шлях/у/репозиторії/практик   — лістинг файлу з репозиторію практичних завдань
  @rcode шлях                — лістинг файлу з цього (звітного) репозиторію
  @log ідентифікатор         — вивід термінала з logs/<ідентифікатор>.txt
  @img файл | адреса | підпис — знімок екрана браузера з img/<файл>
  @fig файл | підпис         — рисунок (схема) з img/<файл>
  @shot файл | підпис        — місце для знімка, який додається вручну (img/<файл>)
  @note текст                — виноска
  @pending текст             — позначка кроку, який ще не виконано
  @table A | B | C           — таблиця; далі рядки «a || b || c» до порожнього рядка
  - пункт                    — маркований список
  У тексті: `код`, **жирний**, [текст](адреса).
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'build' / 'content'
PRACTICE = ROOT.parent / 'docker-kubernetes-practice'

sys.path.insert(0, str(ROOT / 'build'))
import config as C  # noqa: E402

warnings = []


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    """`код`, **жирний**, [текст](адреса)"""
    parts = re.split(r'(`[^`]+`)', s)
    out = []
    for p in parts:
        if len(p) > 2 and p.startswith('`') and p.endswith('`'):
            out.append('<code>' + esc(p[1:-1]) + '</code>')
        else:
            t = esc(p)
            t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
            t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',
                       r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
            out.append(t)
    return ''.join(out)


# ---------- підсвічування коду (мінімальне) ----------
DOCKER_KW = ('FROM', 'WORKDIR', 'COPY', 'RUN', 'EXPOSE', 'CMD', 'ENTRYPOINT', 'ENV', 'ARG',
             'VOLUME', 'ADD', 'USER', 'LABEL')


def highlight(text, name):
    lower = name.lower()
    lines = []
    for raw in text.split('\n'):
        line = esc(raw)
        stripped = raw.lstrip()
        if 'dockerfile' in lower:
            if stripped.startswith('#'):
                line = '<span class="c">' + line + '</span>'
            else:
                m = re.match(r'^(\s*)([A-Z]+)(\s.*)?$', raw)
                if m and m.group(2) in DOCKER_KW:
                    line = (esc(m.group(1)) + '<span class="k">' + m.group(2) + '</span>'
                            + esc(m.group(3) or ''))
        elif lower.endswith(('.yaml', '.yml', '.conf', '.env', '.py', '.dockerignore')):
            if stripped.startswith('#'):
                line = '<span class="c">' + line + '</span>'
            elif lower.endswith(('.yaml', '.yml')):
                line = re.sub(r'^(\s*(?:-\s+)?)([A-Za-z_][\w.-]*)(:)(\s|$)',
                              r'\1<span class="k">\2</span>\3\4', line)
        elif lower.endswith(('.js', '.mjs', '.jsx', '.json')):
            if stripped.startswith('//'):
                line = '<span class="c">' + line + '</span>'
        lines.append(line)
    return '\n'.join(lines)


def code_block(rel, base, repo):
    path = base / rel
    if not path.exists():
        warnings.append(f'немає файлу коду: {rel}')
        return f'<div class="missing">Файл не знайдено: {esc(rel)}</div>'
    text = path.read_text(encoding='utf-8').rstrip('\n')
    url = f'https://github.com/{C.GITHUB_USER}/{repo}/blob/main/{rel}'
    return (f'<figure class="code"><figcaption><span class="fname">{esc(rel)}</span>'
            f'<a href="{url}" target="_blank" rel="noopener">GitHub ↗</a></figcaption>'
            f'<pre><code>{highlight(text, path.name)}</code></pre></figure>')


def log_block(log_id):
    path = ROOT / 'logs' / (log_id + '.txt')
    if not path.exists():
        warnings.append(f'немає журналу: logs/{log_id}.txt')
        return f'<div class="missing">Вивід ще не записано: logs/{esc(log_id)}.txt</div>'
    out = []
    for raw in path.read_text(encoding='utf-8', errors='replace').rstrip('\n').split('\n'):
        if raw.startswith('$ '):
            out.append('<span class="p">$</span> <span class="cmd">' + esc(raw[2:]) + '</span>')
        elif raw.startswith('# '):
            out.append('<span class="tc">' + esc(raw) + '</span>')
        else:
            out.append(esc(raw))
    return ('<figure class="term"><figcaption><i></i><i></i><i></i><span>Термінал</span></figcaption>'
            '<pre>' + '\n'.join(out) + '</pre></figure>')


def img_block(arg):
    parts = [p.strip() for p in arg.split('|')]
    fname, url, caption = (parts + ['', ''])[:3]
    if not (ROOT / 'img' / fname).exists():
        warnings.append(f'немає знімка: img/{fname}')
        return f'<div class="missing">Знімок ще не зроблено: img/{esc(fname)}</div>'
    cap = f'<figcaption>{inline(caption)}</figcaption>' if caption else ''
    return (f'<figure class="browser"><div class="bar"><i></i><i></i><i></i>'
            f'<span class="url">{esc(url)}</span></div>'
            f'<img loading="lazy" src="img/{esc(fname)}" alt="{esc(caption or url)}">{cap}</figure>')


def fig_block(arg):
    parts = [p.strip() for p in arg.split('|')]
    fname, caption = (parts + [''])[:2]
    if not (ROOT / 'img' / fname).exists():
        warnings.append(f'немає рисунка: img/{fname}')
        return f'<div class="missing">Рисунок не знайдено: img/{esc(fname)}</div>'
    return (f'<figure class="fig"><img loading="lazy" src="img/{esc(fname)}" alt="{esc(caption)}">'
            f'<figcaption>{inline(caption)}</figcaption></figure>')


def shot_block(arg):
    parts = [p.strip() for p in arg.split('|')]
    fname, caption = (parts + [''])[:2]
    return (f'<figure class="shot"><img loading="lazy" src="img/{esc(fname)}" alt="{esc(caption)}" '
            f'data-placeholder="{esc(caption)}" data-file="img/{esc(fname)}">'
            f'<figcaption>{inline(caption)}</figcaption></figure>')


def render_body(lines):
    """Перетворює рядки панелі на HTML."""
    out = []
    para = []
    items = []
    i = 0

    def flush():
        nonlocal para, items
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>')
            para = []
        if items:
            out.append('<ul>' + ''.join('<li>' + inline(x) + '</li>' for x in items) + '</ul>')
            items = []

    while i < len(lines):
        line = lines[i].rstrip()
        i += 1
        if not line.strip():
            flush()
            continue
        if line.startswith('@'):
            flush()
            cmd, _, arg = line.partition(' ')
            arg = arg.strip()
            if cmd == '@h':
                out.append('<h3>' + inline(arg) + '</h3>')
            elif cmd == '@code':
                out.append(code_block(arg, PRACTICE, C.PRACTICE_REPO))
            elif cmd == '@rcode':
                out.append(code_block(arg, ROOT, C.REPORT_REPO))
            elif cmd == '@log':
                out.append(log_block(arg))
            elif cmd == '@img':
                out.append(img_block(arg))
            elif cmd == '@fig':
                out.append(fig_block(arg))
            elif cmd == '@shot':
                out.append(shot_block(arg))
            elif cmd == '@pending':
                out.append('<div class="pending"><strong>Крок ще не виконано.</strong> ' + inline(arg) + '</div>')
            elif cmd == '@note':
                out.append('<div class="note">' + inline(arg) + '</div>')
            elif cmd == '@table':
                heads = [h.strip() for h in arg.split('|')]
                rows = []
                while i < len(lines) and lines[i].strip():
                    rows.append([c.strip() for c in lines[i].split('||')])
                    i += 1
                t = '<div class="tablewrap"><table><thead><tr>'
                t += ''.join('<th>' + inline(h) + '</th>' for h in heads) + '</tr></thead><tbody>'
                for r in rows:
                    t += '<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in r) + '</tr>'
                out.append(t + '</tbody></table></div>')
            else:
                warnings.append(f'невідома директива: {line}')
        elif line.startswith('- '):
            if para:
                flush()
            items.append(line[2:].strip())
        elif items and line.startswith('  '):
            items[-1] += ' ' + line.strip()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return '\n'.join(out)


def load_curriculum():
    cur = {}
    n = None
    for line in (CONTENT / 'curriculum.txt').read_text(encoding='utf-8').split('\n'):
        line = line.strip()
        if not line:
            continue
        if line.startswith('## '):
            n = int(line[3:].split('|')[0])
            cur[n] = []
        else:
            cur[n].append(line.split('|'))
    return cur


def lectures_html(items):
    kinds = {'L': ('Лекція', 'lec'), 'A': ('Стаття', 'art'), 'Q': ('Тест', 'quiz'), 'P': ('Завдання', 'prac')}
    rows = []
    total = 0
    for it in items:
        kind, num, title = it[0], it[1], it[2]
        mins = it[3] if len(it) > 3 else ''
        label, cls = kinds[kind]
        if mins.isdigit():
            total += int(mins)
        dur = f'{mins} хв' if mins and mins != '0' else ''
        rows.append(f'<li class="{cls}"><span class="n">{esc(num)}</span>'
                    f'<span class="t">{esc(title)}</span>'
                    f'<span class="badge">{label}</span><span class="d">{dur}</span></li>')
    count = sum(1 for it in items if it[0] in 'LA')
    head = f'<p class="lecmeta">Лекцій і статей: {count} · відео ≈ {total} хв</p>'
    return head + '<ol class="lectures">' + '\n'.join(rows) + '</ol>'


def parse_section(path, curriculum):
    lines = path.read_text(encoding='utf-8').split('\n')
    sec = {'panes': []}
    cur = None
    task_no = 0
    for line in lines:
        if line.startswith('@section'):
            n, en, uk = [p.strip() for p in line[len('@section'):].split('|')]
            sec.update(n=int(n), en=en, uk=uk)
        elif line.startswith('@intro'):
            cur = {'kind': 'toc', 'label': 'Зміст курсу', 'title': 'Зміст розділу', 'lines': []}
            sec['panes'].append(cur)
        elif line.startswith('@task'):
            task_no += 1
            cur = {'kind': 'task', 'label': f'Практичне завдання № {task_no}',
                   'title': line[len('@task'):].strip(), 'lines': []}
            sec['panes'].append(cur)
        elif line.startswith('@tests'):
            cur = {'kind': 'tests', 'label': 'Тести', 'title': 'Тести розділу', 'lines': []}
            sec['panes'].append(cur)
        elif line.startswith('@extra'):
            title = line[len('@extra'):].strip()
            cur = {'kind': 'extra', 'label': title, 'title': title, 'lines': []}
            sec['panes'].append(cur)
        elif cur is not None:
            cur['lines'].append(line)
    for p in sec['panes']:
        body = render_body(p['lines'])
        if p['kind'] == 'toc':
            body += '<h3>Лекції розділу</h3>' + lectures_html(curriculum.get(sec['n'], []))
        p['html'] = body
    return sec


def build():
    curriculum = load_curriculum()
    sections = [parse_section(p, curriculum) for p in sorted(CONTENT.glob('s[0-9][0-9].txt'))]

    tabs = []
    bodies = []
    for s in sections:
        sid = f's{s["n"]}'
        tabs.append(f'<button class="tab" role="tab" data-sec="{sid}" title="{esc(s["en"])}">'
                    f'Розділ {s["n"]}</button>')
        side = []
        panes = []
        for k, p in enumerate(s['panes']):
            pid = f'{sid}-{k}'
            side.append(f'<button class="side {p["kind"]}" data-pane="{pid}">{esc(p["label"])}</button>')
            kicker = '' if p['kind'] in ('toc', 'tests') else f'<p class="kicker">{esc(p["label"])}</p>'
            panes.append(f'<article class="pane" id="p-{pid}" data-id="{pid}" hidden>{kicker}'
                         f'<h2>{inline(p["title"])}</h2>{p["html"]}</article>')
        bodies.append(
            f'<section class="sec" id="sec-{sid}" data-id="{sid}" hidden>'
            f'<header class="sechead"><span class="secno">Розділ {s["n"]}</span>'
            f'<h1>{esc(s["en"])}</h1><p>{esc(s["uk"])}</p></header>'
            f'<div class="layout"><nav class="sidenav" aria-label="Зміст розділу">{"".join(side)}</nav>'
            f'<div class="panes">{"".join(panes)}</div></div></section>')

    page = (ROOT / 'build' / 'template.html').read_text(encoding='utf-8')
    repl = {
        '{{TITLE}}': esc(C.TITLE),
        '{{SUBJECT}}': esc(C.SUBJECT),
        '{{COURSE}}': esc(C.COURSE),
        '{{STUDENT_LINE}}': esc(C.STUDENT_LINE),
        '{{LINKS}}': ''.join(f'<a href="{u}" target="_blank" rel="noopener">{esc(t)}</a>'
                             for t, u in C.LINKS),
        '{{TABS}}': '\n'.join(tabs),
        '{{SECTIONS}}': '\n'.join(bodies),
    }
    for k, v in repl.items():
        page = page.replace(k, v)
    # версія в адресі стилів і скрипта, щоб браузер не брав застарілі файли з кешу
    import hashlib
    for asset in ('assets/style.css', 'assets/app.js'):
        ver = hashlib.md5((ROOT / asset).read_bytes()).hexdigest()[:8]
        page = page.replace(f'"{asset}"', f'"{asset}?v={ver}"')
    (ROOT / 'index.html').write_text(page, encoding='utf-8')
    print(f'index.html: {len(page) // 1024} КБ, розділів: {len(sections)}')
    if warnings:
        print(f'ПОПЕРЕДЖЕННЯ ({len(warnings)}):')
        for w in warnings:
            print('  -', w)


if __name__ == '__main__':
    build()
