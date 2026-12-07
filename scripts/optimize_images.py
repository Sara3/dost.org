"""Optimise team portraits and gallery thumbnails. Requires Pillow; originals are never changed.

  python3 scripts/optimize_images.py                       refresh every portrait and gallery thumbnail
  python3 scripts/optimize_images.py portrait ID SOURCE    replace one person's portrait, e.g.
  python3 scripts/optimize_images.py portrait sara-daqiq ~/Downloads/linkedin.jpg

Portraits are written to assets/team/ID.jpg (long edge capped at 800 px, metadata removed) and the
size recorded in content/team.json. Run python3 scripts/build.py afterwards.
"""
from pathlib import Path
import json
import sys
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
TEAM = ROOT / 'content/team.json'
MEDIA = ROOT / 'content/media.json'
PORTRAIT_EDGE = 800
THUMB_WIDTH = 480


def clean(source, edge):
    """Return an RGB copy with orientation applied, metadata dropped and the long edge capped."""
    with Image.open(source) as picture:
        picture = ImageOps.exif_transpose(picture)
        if picture.mode in ('RGBA', 'LA', 'P'):
            flat = Image.new('RGB', picture.size, '#f1f0e8')
            rgba = picture.convert('RGBA')
            flat.paste(rgba, mask=rgba.split()[-1])
            picture = flat
        picture = picture.convert('RGB')
        picture.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        output = Image.new('RGB', picture.size)
        output.paste(picture)
        return output


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def portrait(person, source, note=None):
    destination = ROOT / 'assets/team' / f'{person["id"]}.jpg'
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = clean(source, PORTRAIT_EDGE)
    image.save(destination, 'JPEG', quality=86, optimize=True, progressive=True)
    person.update(image=str(destination.relative_to(ROOT)), width=image.width, height=image.height)
    if note:
        person['imageSource'] = note
    print(f'{person["name"]}: {destination.relative_to(ROOT)} {image.width}x{image.height}, {destination.stat().st_size // 1024} KB')


def thumbnails():
    items = json.loads(MEDIA.read_text())
    folder = ROOT / 'assets/gallery/thumbs'
    folder.mkdir(parents=True, exist_ok=True)
    for item in items:
        if item['type'] != 'photo':
            continue
        source = ROOT / item['src']
        name = '-'.join(Path(item['src']).with_suffix('').parts[-2:]) + '.jpg'
        image = clean(source, 4000)
        image.thumbnail((THUMB_WIDTH, THUMB_WIDTH), Image.Resampling.LANCZOS)
        image.save(folder / name, 'JPEG', quality=78, optimize=True, progressive=True)
        item['thumbnail'] = f'assets/gallery/thumbs/{name}'
        item['thumbnailWidth'] = image.width
    write_json(MEDIA, items)
    print(f'{sum(i["type"] == "photo" for i in items)} gallery thumbnails written to assets/gallery/thumbs/')


def social_card():
    """1200x630 preview image for links shared in messages and on social media."""
    source = ROOT / 'api/content/images/5.jpg'
    with Image.open(source) as picture:
        card = ImageOps.fit(picture.convert('RGB'), (1200, 630), Image.Resampling.LANCZOS, centering=(0.5, 0.62))
    destination = ROOT / 'assets/social-card.jpg'
    card.save(destination, 'JPEG', quality=84, optimize=True, progressive=True)
    print(f'{destination.relative_to(ROOT)} {destination.stat().st_size // 1024} KB')


def main(arguments):
    team = json.loads(TEAM.read_text())
    if arguments[:1] == ['portrait']:
        if len(arguments) != 3:
            sys.exit('Usage: python3 scripts/optimize_images.py portrait ID SOURCE')
        person = next((p for p in team if p['id'] == arguments[1]), None)
        source = Path(arguments[2]).expanduser()
        if person is None or not source.is_file():
            sys.exit(f'Unknown person id or missing file. Ids: {", ".join(p["id"] for p in team)}')
        portrait(person, source, f'Supplied file {source.name}')
        write_json(TEAM, team)
        return
    for person in team:
        original = ROOT / person.get('imageOriginal', person['image'])
        person.setdefault('imageOriginal', str(original.relative_to(ROOT)))
        portrait(person, original)
    write_json(TEAM, team)
    thumbnails()
    social_card()


if __name__ == '__main__':
    main(sys.argv[1:])
