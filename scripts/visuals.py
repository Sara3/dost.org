"""Charts, map and diagrams for the Dost site.

Standard library only. Everything is static HTML or inline SVG, so pages keep working offline
and without JavaScript. Values shown in a figure are always repeated as text or in a table.
"""
from html import escape as e

STATUS_LABEL = {
    'completed': 'Completed distribution',
    'planned': 'Planned target, no completion record yet',
    'progress': 'Distribution in progress',
    'none': 'No household count published',
}


def _scale(top):
    """Smallest tidy axis maximum at or above the largest value."""
    return next(value for value in (10, 20, 40, 60, 80, 120, 160, 200, 300, 400, 600, 800, 1000) if value >= top)


def record_table(reports, prefix=''):
    """The table twin of the record chart: one row per year, every figure labelled by kind."""
    rows = []
    for r in reports:
        rec = r['record']
        if rec['households']:
            count = f'{rec["households"]} {e(rec["unit"])}' + (' (planned)' if rec['status'] == 'planned' else '')
        else:
            count = '<span class="quiet">' + e(rec['short']) + '</span>'
        if rec.get('countNote'):
            count += f'<small>{e(rec["countNote"])}</small>'
        rows.append(
            f'<tr><th scope="row"><a href="{prefix}reports/{r["year"]}.html">{r["year"]}</a></th>'
            f'<td>{e(r["label"])}</td><td>{count}</td><td>{e(rec["funds"])}</td><td>{e(rec["where"])}</td></tr>')
    return ('<div class="record-table-wrap"><table class="record-table year-table"><caption class="sr-only">Dost’s record, year by year</caption>'
            '<thead><tr><th scope="col">Year</th><th scope="col">Record</th><th scope="col">Families or households</th>'
            '<th scope="col">Funds, as reported</th><th scope="col">Where</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def record_chart(reports, prefix='', heading='h3', table=True):
    """Column chart of households reached per year, oldest year first.

    One accent hue marks completed distributions; a neutral marks the one planned target.
    Years without a count show a labelled gap rather than a bar.
    """
    ordered = sorted(reports, key=lambda r: r['year'])
    top = _scale(max(r['record']['households'] or 0 for r in ordered))
    columns = []
    for r in ordered:
        rec, year = r['record'], r['year']
        status = STATUS_LABEL[rec['status']]
        if rec['households']:
            height = rec['households'] / top * 100
            mark = (f'<span class="chart-value">{rec["households"]}</span>'
                    f'<span class="chart-bar" style="height:{height:.2f}%"></span>')
            spoken = f'{year}: {rec["households"]} {rec["unit"]}. {status}.'
            tip = f'<strong>{rec["households"]} {e(rec["unit"])}</strong>{e(status)}<br>{e(rec["funds"])}'
        else:
            mark = '<span class="chart-gap" aria-hidden="true"></span>'
            spoken = f'{year}: {rec["short"]}.'
            tip = f'<strong>{e(rec["short"])}</strong>{e(rec["funds"])}'
        columns.append(
            f'<li class="chart-col is-{rec["status"]}"><a href="{prefix}reports/{year}.html" aria-label="{e(spoken)} Open the {year} record">'
            f'<span class="chart-track">{mark}</span><span class="chart-year">{year}</span>'
            + (f'<span class="chart-note"><span class="note-long">{e(rec["short"])}</span><span class="note-short">{e(rec["brief"])}</span></span>'
               if rec.get('brief') else '<span class="chart-note"></span>') +
            f'<span class="chart-tip" aria-hidden="true">{tip}</span></a></li>')
    ticks = ''.join(f'<span style="bottom:{value / top * 100:.2f}%">{value}</span>' for value in (0, top // 2, top))
    twin = (f'<details class="chart-table"><summary>View these figures as a table <span aria-hidden="true">＋</span></summary>{record_table(reports, prefix)}</details>'
            if table else '')
    return (
        f'<figure class="record-chart"><figcaption><{heading}>Families or households, as recorded each year</{heading}>'
        '<p>Counts come from each year’s own record and are not added together. Select a year to open its record.</p></figcaption>'
        '<p class="chart-legend"><span><i class="key key-done"></i>Completed distribution</span>'
        '<span><i class="key key-plan"></i>Planned target, no completion record yet</span></p>'
        f'<div class="chart-plot"><div class="chart-grid" aria-hidden="true">{ticks}</div><ol class="chart-columns">{"".join(columns)}</ol></div>'
        f'{twin}</figure>')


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
        spoken.append(f'{part["label"]}: {part["display"]}, {share:.1f} per cent')
    return (
        f'<figure class="split"><figcaption><{heading}>{e(spec["title"])}</{heading}><p>{e(spec["total"])}</p></figcaption>'
        f'<div class="split-bar" role="img" aria-label="{e("; ".join(spoken))}">{"".join(segments)}</div>'
        f'<ul class="split-legend">{"".join(legend)}</ul>'
        + (f'<p class="split-note">{e(spec["note"])}</p>' if spec.get('note') else '') + '</figure>')


def locator_map(data, places, prefix=''):
    """Afghanistan with the provinces named in Dost's reports picked out. Labels are HTML so they stay legible on phones."""
    width, height = data['width'], data['height']
    focus = {place['id']: place for place in places}
    base, top, labels = [], [], []
    for province in data['provinces']:
        if province['id'] in focus:
            place = focus[province['id']]
            top.append(f'<path class="map-focus" d="{province["d"]}"><title>{e(place["name"])} province</title></path>')
            side = ' is-side' if place.get('label') == 'side' else ''
            labels.append(f'<span class="map-label{side}" style="left:{province["cx"] / width * 100:.2f}%;top:{province["cy"] / height * 100:.2f}%">{e(place["name"])}</span>')
        else:
            base.append(f'<path d="{province["d"]}"/>')
    names = ' and '.join(place['name'] for place in places)
    return (
        '<figure class="locator"><div class="locator-map">'
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="locator-title locator-desc">'
        f'<title id="locator-title">Map of Afghanistan highlighting {e(names)}</title>'
        f'<desc id="locator-desc">Province outlines of Afghanistan. {e(names)} provinces, named in Dost’s reports, are highlighted.</desc>'
        f'<g class="map-base">{"".join(base)}</g>{"".join(top)}</svg>{"".join(labels)}</div>'
        '<figcaption>Provinces named in Dost’s reports. Outlines: Natural Earth.</figcaption></figure>')


def timeline(items, prefix=''):
    rows = ''.join(
        f'<li><span class="timeline-year">{e(item["year"])}</span><div><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p>'
        f'<a class="text-link" href="{prefix}{e(item["href"])}">{e(item["link"])} <span aria-hidden="true">→</span></a></div></li>'
        for item in items)
    return f'<ol class="timeline">{rows}</ol>'


def flow(steps):
    items = ''.join(
        f'<li><span class="flow-number" aria-hidden="true">{index:02}</span><h3>{e(step["title"])}</h3><p>{e(step["text"])}</p></li>'
        for index, step in enumerate(steps, 1))
    return f'<ol class="flow">{items}</ol>'
