"""Tables, money bars and diagrams for the Dost site.

Standard library only. Everything is static HTML or inline SVG, so pages keep working offline
and without JavaScript. Values shown in a figure are always repeated as text or in a table.
"""
from html import escape as e

def breakdown(spec, heading='h2'):
    """Tall segmented bar: one whole split into a few parts, with a legend that carries every amount."""
    parts = spec['parts']
    total = sum(part['amount'] for part in parts)
    segments, legend, spoken = [], [], []
    for part in parts:
        share = part['amount'] / total * 100
        label = f'<b>{share:.0f}%</b>' if share >= 14 else ''
        segments.append(f'<span class="split-part part-{part["role"]}" style="flex:{part["amount"]:g} 1 0">{label}</span>')
        legend.append(f'<li><i class="key part-{part["role"]}"></i><span>{e(part["label"])}</span><b>{e(part["display"])}</b><em>{share:.1f}%</em></li>')
        spoken.append(f'{part["label"]}: {part["display"]}, {share:.1f} percent')
    return (
        f'<figure class="split"><figcaption><{heading}>{e(spec["title"])}</{heading}><p>{e(spec["total"])}</p></figcaption>'
        f'<div class="split-bar" role="img" aria-label="{e("; ".join(spoken))}">{"".join(segments)}</div>'
        f'<ul class="split-legend">{"".join(legend)}</ul>'
        + (f'<p class="split-note">{e(spec["note"])}</p>' if spec.get('note') else '') + '</figure>')


def timeline(items, prefix=''):
    rows = ''.join(
        f'<li><span class="timeline-year">{e(item["year"])}</span><div><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p>'
        + (f'<a class="text-link" href="{prefix}{e(item["href"])}">{e(item["link"])} <span aria-hidden="true">→</span></a>' if item.get('href') else '')
        + '</div></li>'
        for item in items)
    return f'<ol class="timeline">{rows}</ol>'


def flow(steps):
    items = ''.join(
        f'<li><span class="flow-number" aria-hidden="true">{index:02}</span><h3>{e(step["title"])}</h3><p>{e(step["text"])}</p></li>'
        for index, step in enumerate(steps, 1))
    return f'<ol class="flow">{items}</ol>'
