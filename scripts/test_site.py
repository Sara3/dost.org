"""Checks on the built site. Run `python3 scripts/build.py` first.

The total on the homepage and Impact page is added up from the reports, so
these tests fail if a figure is typed in by hand or drifts from its report.
"""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
REPORTS = json.loads((ROOT / 'content/reports.json').read_text())
SITE = json.loads((ROOT / 'content/site.json').read_text())
COUNTED = {r['year']: r['counted'] for r in REPORTS if r.get('counted')}
TOTAL = sum(c['n'] for c in COUNTED.values())
PER_HOUSEHOLD = SITE['total']['perHousehold']
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
BUILT = [p for p in ROOT.rglob('*.html')
         if not {'content', 'node_modules', '.git'} & set(p.relative_to(ROOT).parts)]


def read(name):
    return (ROOT / name).read_text()


class TotalTests(unittest.TestCase):
    def test_every_report_page_has_a_count_and_shows_it(self):
        paged = [r['year'] for r in REPORTS if r.get('page', True)]
        self.assertEqual(sorted(paged), sorted(COUNTED), 'a report page without a count, or a count without a page')
        for record in REPORTS:
            if not record.get('counted'):
                continue
            count = str(record['counted']['n'])
            self.assertIn(record['counted']['unit'], ('families', 'households'))
            self.assertIn(count, [metric[0] for metric in record['metrics']])
            self.assertRegex(read(f'reports/{record["year"]}.html'),
                             rf'<strong>{count}</strong><span>[^<]*(Families|Households)')

    def test_published_total_is_the_sum_of_the_reports(self):
        for name in ('index.html', 'impact.html'):
            page = read(name)
            shown = re.search(r'<dd class="numbers-value">([\d,]+)</dd>', page)
            self.assertIsNotNone(shown, f'no counted total on {name}')
            self.assertEqual(int(shown.group(1).replace(',', '')), TOTAL)
            self.assertIn(' + '.join(str(COUNTED[year]['n']) for year in sorted(COUNTED)), page)
            self.assertIn(f'across {WORDS[len(COUNTED)]} distributions', page)
        impact = read('impact.html')
        self.assertIn('id="count"', impact)
        self.assertIn(f'in the {WORDS[len(COUNTED)]} distribution reports', impact)
        for year, counted in COUNTED.items():
            unit = '' if counted['unit'] == 'families' else ' ' + counted['unit']
            self.assertIn(f'<a href="reports/{year}.html">{year}</a> ({counted["n"]}{unit})', impact)
        self.assertIn(f'{TOTAL * PER_HOUSEHOLD:,}', impact)

    def test_estimate_is_labeled_and_rounded_down(self):
        product = TOTAL * PER_HOUSEHOLD
        for name in ('index.html', 'impact.html'):
            page = read(name)
            self.assertIn('<dd class="numbers-tag is-estimate">Estimated</dd>', page)
            self.assertIn('<dd class="numbers-tag">Counted</dd>', page)
            shown = re.search(r'≈ ([\d,]+)', page)
            self.assertIsNotNone(shown, f'no estimate on {name}')
            people = int(shown.group(1).replace(',', ''))
            self.assertEqual(people % 100, 0)
            self.assertLess(people, product)
            self.assertLess(product - people, 100)
            self.assertIn(f'About {people:,}', page)

    def test_2025_dollar_figures_stay_in_the_2025_report(self):
        self.assertGreater(len(BUILT), 15)
        for page in BUILT:
            if page.relative_to(ROOT).as_posix() == 'reports/2025.html':
                continue
            text = page.read_text()
            for figure in ('5,226', '4,496', '86%', '86 percent'):
                self.assertNotIn(figure, text, f'{figure} appears in {page.relative_to(ROOT)}')


if __name__ == '__main__':
    unittest.main()
