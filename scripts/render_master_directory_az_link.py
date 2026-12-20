"""Keep the same-language A–Z shortcut in the five static Master Directory pages."""

from html import escape
from pathlib import Path
import re


LABELS = {
    'en': ("en", "Browse the A–Z showcase"),
    'pt': ("pt-BR", "Explorar a vitrine de A a Z"),
    'es': ("es", "Explorar la vitrina de la A a la Z"),
    'fr': ("fr", "Explorer la vitrine de A à Z"),
    'de': ("de", "Die Übersicht von A bis Z ansehen"),
}
OPEN = '<!-- master-directory:az:start -->'
CLOSE = '<!-- master-directory:az:end -->'
GENERATED = re.compile(re.escape(OPEN) + '.*?' + re.escape(CLOSE), re.DOTALL)


def render(source, code):
    language, label = LABELS[code]
    suffix = '' if code == 'en' else '-' + code
    href = 'https://ziontechgroup.com/zion-app-network/app/network-complete-a-z-2026-showcase' + suffix + '.html'
    if f'<html lang="{language}">' not in source:
        raise ValueError(f'Unexpected Master Directory locale: {code}')
    block = (
        f'{OPEN}<p><a href="{href}" hreflang="{language}">{escape(label)}</a></p>{CLOSE}'
    )
    if OPEN in source or CLOSE in source:
        if source.count(OPEN) != 1 or source.count(CLOSE) != 1:
            raise ValueError(f'Unexpected A–Z link markers: {code}')
        output, count = GENERATED.subn(block, source)
        if count != 1:
            raise ValueError(f'Malformed A–Z link markers: {code}')
        return output
    before, heading, tail = source.partition('<h2>')
    if not heading or '<main>' not in before:
        raise ValueError(f'Missing Master Directory section: {code}')
    return before + block + heading + tail


if __name__ == '__main__':
    app = Path(__file__).resolve().parents[1] / 'app'
    for code in LABELS:
        suffix = '' if code == 'en' else '-' + code
        page = app / f'network-master-directory-2026{suffix}.html'
        page.write_text(render(page.read_text(encoding='utf-8'), code), encoding='utf-8')
