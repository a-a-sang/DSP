"""One hint and one short comparison per question. Older drafts stay in worked/*.txt."""
from pathlib import Path


def load():
    tips, variants = {}, {}
    for path in sorted(Path('worked').glob('core*.tex')):
        for line in path.read_text().splitlines():
            code, tip, variant = line.split('|', 2)
            assert code not in tips and tip and variant, code
            assert tip.count('$')%2 == variant.count('$')%2 == 0, code
            tips[code], variants[code] = tip, variant
    assert len(tips) == 135, len(tips)
    return tips, variants
