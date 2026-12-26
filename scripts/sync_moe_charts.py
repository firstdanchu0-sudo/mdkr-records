#!/usr/bin/env python3
"""MDKR safe importer: MuseDash.moe official 7+ sheets + verified note counts.
Reads the CURRENT data/songs.json from the checkout, never deletes existing charts.
No Supabase writes, no point formula changes, no forced level changes for existing IDs.
"""
import argparse
import os
import subprocess
import tempfile
import shutil
import html
import json
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'data' / 'songs.json'
MOE_REPO = 'https://github.com/simon300000/musedash.moe.git'
MOE_BRANCH = 'master'
ALBUM_DIR = None
WIKI = 'https://wikiwiki.jp/musedash/%E6%A5%BD%E6%9B%B2%E4%B8%80%E8%A6%A7(%E4%B8%80%E6%8B%AC%E7%89%88)'
COVER = 'https://raw.githubusercontent.com/simon300000/musedash.moe/master/src/covers/'
SOURCE = 'https://github.com/simon300000/musedash.moe/tree/master/api/albums'


def get(url, tries=3, max_bytes=8_000_000):
    for attempt in range(tries):
        try:
            req = Request(url, headers={'User-Agent': 'MDKR-Records-safe-sync/3.0', 'Accept': 'application/json,text/html,*/*'})
            with urlopen(req, timeout=35) as response:
                body = response.read(max_bytes + 1)
                if len(body) > max_bytes:
                    raise ValueError('Upstream response exceeded safety limit')
                return body.decode('utf-8-sig')
        except (URLError, HTTPError, TimeoutError, ValueError):
            if attempt == tries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def tolerant_json(raw):
    # MuseDash.moe includes comment-only lines and occasional trailing commas.
    raw = '\n'.join(l for l in raw.splitlines() if not l.lstrip().startswith('//'))
    raw = re.sub(r',\s*(?=[}\]])', '', raw)
    return json.loads(raw)


def checkout_snapshot(target):
    """Download one consistent Git snapshot, not 320 raw HTTP requests."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    for attempt in range(3):
        try:
            if target.exists():
                shutil.rmtree(target)
            subprocess.run(['git', 'clone', '--depth=1', '--single-branch',
                            '--branch', MOE_BRANCH, '--filter=blob:none', '--sparse',
                            MOE_REPO, str(target)], check=True, timeout=180, env=env)
            subprocess.run(['git', '-C', str(target), 'sparse-checkout', 'set', 'api/albums'],
                           check=True, timeout=180, env=env)
            albums = target / 'api' / 'albums'
            if not (albums / 'albums.json').is_file():
                raise ValueError('Git snapshot lacks api/albums/albums.json')
            return albums
        except (subprocess.SubprocessError, OSError, ValueError) as exc:
            print(f'WARNING: upstream checkout attempt {attempt+1}/3 failed: {exc}', flush=True)
            if attempt == 2:
                raise
            time.sleep(8 * (attempt + 1))


def remote_json(name):
    if ALBUM_DIR is None:
        raise RuntimeError('Upstream album snapshot not initialized')
    if not re.fullmatch(r'(?:albums|ALBUM\d+)(?:_[A-Za-z]+)?\.json', name):
        raise ValueError('Unexpected upstream file name: ' + name)
    return tolerant_json((ALBUM_DIR / name).read_text(encoding='utf-8-sig'))


def album_data(info):
    key = info['jsonName']
    # The base chart list is authoritative. Never manufacture chart IDs
    # from translation-only entries or zip unequal lists by position.
    base = remote_json(key + '.json')
    if not isinstance(base, list) or not base or not all(isinstance(r, dict) for r in base):
        raise ValueError(f'Invalid base album data: {key}')

    def localized(locale):
        try:
            rows = remote_json(key + '_' + locale + '.json')
            if isinstance(rows, list) and len(rows) == len(base) and all(isinstance(r, dict) for r in rows):
                return rows
            print(f'WARNING: {key} {locale}: localization length/format mismatch; using base song metadata', flush=True)
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            print(f'WARNING: {key} {locale}: {exc}; using base song metadata', flush=True)
        # An empty dict selects the original name/author via build_row().
        return [{} for _ in base]

    en = localized('English')
    ko = localized('Korean')
    return key, base, en, ko


def valid_level(value):
    # Hidden/extra difficulties may use '?' or E: those have no numerical Lv.
    if isinstance(value, bool):
        return None
    s = str(value or '').strip()
    if not re.fullmatch(r'\d{1,2}', s):
        return None
    level = int(s)
    return level if 7 <= level <= 20 else None


def norm(value):
    # Do not strip punctuation: different chart titles may differ only by punctuation.
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(value or '')).casefold()).strip()


class TableParser(HTMLParser):
    """Extract actual HTML table cells (avoid scraping approximate plain text)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.in_row = False
        self.in_cell = False
        self.cell_parts = []
        self.row = []
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.depth += 1
        elif self.depth and tag == 'tr':
            self.in_row = True
            self.row = []
        elif self.in_row and tag in ('td', 'th'):
            self.in_cell = True
            self.cell_parts = []

    def handle_data(self, data):
        if self.in_cell:
            self.cell_parts.append(data)

    def handle_endtag(self, tag):
        if tag in ('td', 'th') and self.in_cell:
            self.row.append(re.sub(r'\s+', ' ', ''.join(self.cell_parts)).strip())
            self.in_cell = False
        elif tag == 'tr' and self.in_row:
            if self.row:
                self.rows.append(self.row)
            self.in_row = False
        elif tag == 'table' and self.depth:
            self.depth -= 1


def parse_wiki_notes(raw):
    """Per-chart note counts. Require title + difficulty-index + Lv alignment.
    wiki columns: pack/song/artist/time/bpm, five difficulties, five note counts.
    Duplicate conflicting rows are intentionally rejected at match time.
    """
    parser = TableParser()
    parser.feed(raw)
    index = defaultdict(set)
    for cols in parser.rows:
        if len(cols) != 15:
            continue
        song_title = norm(cols[1])
        if not song_title or len(song_title) < 2:
            continue
        for idx in range(5):
            level_text = cols[5 + idx]
            notes_text = cols[10 + idx]
            if not re.fullmatch(r'\d{1,2}', level_text):
                continue
            if not re.fullmatch(r'\d{2,5}', notes_text.replace(',', '')):
                continue
            notes = int(notes_text.replace(',', ''))
            if 10 <= notes <= 20000:
                index[(song_title, idx, int(level_text))].add(notes)
    return index


def resolve_notes(row, index):
    choices = (row.get('title'), row.get('title_ko'), row.get('source_title'))
    for name in choices:
        key = (norm(name), int(row['difficulty_index']), int(row['level']))
        values = index.get(key, set())
        if len(values) == 1:
            return next(iter(values))
    return None


def build_row(album, source, english, korean):
    uid = str(source.get('uid') or '').strip()
    if not re.fullmatch(r'\d+-\d+', uid):
        return []
    key = str(source.get('cover') or source.get('hexieCover') or '').strip()
    korean_name = str(korean.get('name') or english.get('name') or source.get('name') or uid).strip()
    english_name = str(english.get('name') or source.get('name') or uid).strip()
    album_id = album['jsonName']
    album_title = album['album_ko']
    results = []
    for index in range(1, 6):
        level = valid_level(source.get('difficulty' + str(index)))
        if level is None:
            continue
        i = index - 1
        row = {
            'chart_id': f'{uid}:{i}', 'uid': uid,
            'title': english_name, 'title_ko': korean_name,
            'artist': str(english.get('author') or source.get('author') or '').strip(),
            'album_id': album_id, 'album_title': album_title,
            'level': level,
            'chart_type': ('EASY', 'HARD', 'MASTER', 'HIDDEN', 'EXTRA')[i],
            'difficulty_index': i,
            'cover_key': key,
            'cover_url': f'https://musedash.moe/covers/{key}.webp' if key else '',
            'cover_github_url': f'{COVER}{key}.webp' if key else '',
            'data_source': SOURCE,
            'cover_path': f'{COVER}{key}.webp' if key else '',
            'source_title': str(source.get('name') or ''),
            '_localized_ko': bool(korean.get('name')),
        }
        results.append(row)
    return results


def merge(existing, upstream, notes_index):
    old = {r['chart_id']: r for r in existing}
    if len(old) != len(existing):
        raise ValueError('Duplicate chart IDs already exist in data/songs.json; refusing to write')
    added = []
    changed_names = 0
    level_conflicts = []
    precision_count = 0
    for chart_id, source in sorted(upstream.items()):
        if chart_id not in old:
            row = {k: v for k, v in source.items() if k not in ('source_title', '_localized_ko')}
            old[chart_id] = row
            added.append(row)
        else:
            row = old[chart_id]
            if int(row['level']) != int(source['level']):
                level_conflicts.append((chart_id, row['level'], source['level']))
                # Preserve existing rank/point semantics until admin reviews changes.
            # Replace only placeholder names: protect established custom Korean titles.
            if str(row.get('album_title', '')).startswith('ALBUM') or not row.get('album_title'):
                row['album_title'] = source['album_title']
                changed_names += 1
            if not row.get('title_ko') or row.get('title_ko') == row.get('title'):
                if source.get('title_ko') and source.get('_localized_ko', True):
                    row['title_ko'] = source['title_ko']
            if not row.get('cover_path'):
                row['cover_path'] = source['cover_path']
        if not row.get('note_count'):
            count = resolve_notes(source, notes_index)
            # Never match an old record's changed Lv to a different source chart.
            if count and row.get('level') == source['level']:
                row['note_count'] = count
                row['note_count_source'] = 'https://wikiwiki.jp/musedash/楽曲一覧(一括版)'
                precision_count += 1
    return list(old.values()), added, changed_names, level_conflicts, precision_count


def load_catalog(existing):
    src = remote_json('albums.json')
    if not isinstance(src, list) or not all(isinstance(x, dict) for x in src):
        raise ValueError('Invalid upstream album catalog')
    try:
        names_ko = remote_json('albums_Korean.json')
        if not isinstance(names_ko, list) or len(src) != len(names_ko) or not all(isinstance(x, dict) for x in names_ko):
            raise ValueError('Main album list/Korean list size mismatch')
    except (OSError, ValueError) as exc:
        print(f'WARNING: {exc}; using original album names', flush=True)
        names_ko = [{} for _ in src]
    albums = [{**a, 'album_ko': names_ko[i].get('title') or a['title']}
              for i, a in enumerate(src) if a.get('jsonName')]
    if len(albums) < 100:
        raise ValueError(f'Source only has {len(albums)} packs; refusing partial update')
    print(f'Upstream MuseDash.moe album list: {len(albums)} packs; current MDKR: {len(existing)} charts')
    all_rows = {}
    for album in albums:
        album_id, source, english, korean = album_data(album)
        if album_id != album['jsonName']:
            raise ValueError('Album ID mismatch')
        for i, raw in enumerate(source):
            for entry in build_row(album, raw, english[i], korean[i]):
                key = entry['chart_id']
                if key in all_rows:
                    raise ValueError(f'Upstream duplicate chart ID: {key}')
                all_rows[key] = entry
    return all_rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--skip-note-counts', action='store_true')
    p.add_argument('--source-dir', help='Optional local api/albums directory for offline testing')
    args = p.parse_args()
    existing = json.loads(DEST.read_text(encoding='utf-8'))
    if not isinstance(existing, list):
        raise ValueError('Invalid MDKR data/songs.json: expected array')
    global ALBUM_DIR
    with tempfile.TemporaryDirectory(prefix='mdkr-moe-') as tmp:
        ALBUM_DIR = Path(args.source_dir).resolve() if args.source_dir else checkout_snapshot(Path(tmp) / 'moe')
        print('Using local album snapshot:', ALBUM_DIR, flush=True)
        try:
            all_rows = load_catalog(existing)
        finally:
            ALBUM_DIR = None
    print('Valid upstream Lv.7+ numeric charts:', len(all_rows))
    note_index = {}
    if not args.skip_note_counts:
        try:
            note_index = parse_wiki_notes(get(WIKI, tries=2, max_bytes=12_000_000))
            print('Wiki verified-note keys:', len(note_index))
        except Exception as exc:
            print('Wiki note-count source unavailable; preserving old note counts:', exc)
    merged, added, renamed, conflicts, counted = merge(existing, all_rows, note_index)
    if len(merged) < len(existing):
        raise ValueError('Chart count decreased: refusing update')
    merged.sort(key=lambda s: (str(s.get('title_ko') or s.get('title') or '').casefold(),int(s['level']),s['chart_id']))
    print(f'Preserved {len(existing)}, added {len(added)}, final {len(merged)}')
    print(f'Album title placeholders resolved {renamed}; verified note counts added {counted}')
    print('Last new packs:', Counter(x['album_id'] for x in added).most_common(12))
    if conflicts:
        print('WARNING: Level changes detected (existing records left unchanged):')
        for item in conflicts[:30]: print(' ', item)
    if args.dry_run:
        print('Dry run: no write')
        return
    if merged != existing:
        tmp = DEST.with_suffix('.json.tmp')
        tmp.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        tmp.replace(DEST)
        print('Saved', DEST)
    else:
        print('No changes')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('ERROR:', repr(e), file=sys.stderr)
        sys.exit(1)
