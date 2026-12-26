"""Offline safety regressions; run: python -m unittest discover -s tests -v"""
import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('sync',ROOT/'scripts'/'sync_moe_charts.py')
sync=importlib.util.module_from_spec(spec);spec.loader.exec_module(sync)

class Tests(unittest.TestCase):
    def test_json_comments_trailing(self):
        val=sync.tolerant_json('// comment\n[ {"name":"https://not-a-comment",}, ]')
        self.assertEqual(val[0]['name'],'https://not-a-comment')
    def test_moe_ids_and_levels(self):
        a={'jsonName':'ALBUM106','album_ko':'크리스마스 밤의 별을 따는 자'}
        source={'uid':'105-3','name':'ムーンライト・デライト','cover':'moonlight','difficulty1':'1','difficulty2':'7','difficulty3':'9','difficulty4':'11','difficulty5':'E'}
        rows=sync.build_row(a,source,{'name':'Moonlight Delight','author':'Test'},{'name':'ムーンライト・デライト'})
        self.assertEqual([(r['chart_id'],r['level'],r['chart_type']) for r in rows],
                         [('105-3:1',7,'HARD'),('105-3:2',9,'MASTER'),('105-3:3',11,'HIDDEN')])
    def test_unchanged_old_and_addition(self):
        old=[{'chart_id':'1-0:2','uid':'1-0','level':8,'chart_type':'MASTER','title_ko':'내가 붙인 이름','album_title':'ALBUM1','cover_path':'assets/covers/existing.webp'}]
        src={
          '1-0:2':{'chart_id':'1-0:2','uid':'1-0','level':9,'title_ko':'new','album_title':'기본 패키지','difficulty_index':2,'source_title':'Original'},
          '105-3:2':{'chart_id':'105-3:2','uid':'105-3','level':9,'title_ko':'문라이트','album_title':'신규','difficulty_index':2,'source_title':'Moonlight'}
        }
        merged,added,_,conflicts,count=sync.merge(old,src,{})
        x={r['chart_id']:r for r in merged}
        self.assertEqual(x['1-0:2']['level'],8) # Keep existing rank semantics.
        self.assertEqual(x['1-0:2']['title_ko'],'내가 붙인 이름')
        self.assertEqual(x['1-0:2']['cover_path'],'assets/covers/existing.webp')
        self.assertEqual(x['1-0:2']['album_title'],'기본 패키지')
        self.assertEqual(len(added),1)
        self.assertEqual(len(conflicts),1)
    def test_note_matching_exact_index_level(self):
        html='''<table><tr><th>Pack</th><th>Song</th><th>Artist</th><th>Time</th><th>BPM</th><th colspan=5>Lv</th><th colspan=5>Notes</th></tr>
        <tr><td>팩</td><td>Aleph-0</td><td>LeaF</td><td>2:00</td><td>200</td><td>4</td><td>7</td><td>10</td><td>12</td><td></td><td>100</td><td>200</td><td>300</td><td>1401</td><td></td></tr></table>'''
        idx=sync.parse_wiki_notes(html)
        self.assertEqual(sync.resolve_notes({'title':'Aleph-0','difficulty_index':3,'level':12},idx),1401)
        self.assertIsNone(sync.resolve_notes({'title':'Aleph-0','difficulty_index':2,'level':12},idx))
        self.assertIsNone(sync.resolve_notes({'title':'Other','difficulty_index':3,'level':12},idx))
    def test_perfect_precision(self):
        self.assertAlmostEqual(100-21/1401*10,99.85010706638,places=7)

if __name__=='__main__':unittest.main()
