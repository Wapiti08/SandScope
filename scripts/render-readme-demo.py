#!/usr/bin/env python3
"""Render a terminal GIF from a real minimal scan (Python 3 + FFmpeg with drawtext).

Build the release scanner first, then run:
  python3 scripts/render-readme-demo.py --font /path/to/monospace.ttf
SANDSCOPE_BIN can select another scanner build, as in examples/minimal.sh.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', required=True, type=Path)
    args = parser.parse_args()
    font = args.font.resolve()
    if not font.is_file():
        parser.error(f'Font not found: {font}')
    result = subprocess.run([str(ROOT / 'examples/minimal.sh')], cwd=ROOT,
                            check=True, capture_output=True, text=True)
    report = json.loads(result.stdout)
    summary = json.dumps(report['summary'], indent=2)
    # Only render the summary, never raw source values or protocol payloads.
    command = '$ ./examples/minimal.sh > report.json'
    inspect = "$ jq '.summary' report.json"
    with tempfile.TemporaryDirectory(prefix='sandscope-demo-') as tmp:
        work = Path(tmp)
        (work / 'font.ttf').write_bytes(font.read_bytes())
        lines = [('SandScope  /  WASM scan', 30, 28, 'a5b4fc', 0)]
        lines += [(command, 30, 96, '6ee7b7', 0.5),
                  (inspect, 30, 140, '6ee7b7', 2)]
        lines += [(line, 30, 202 + i * 34, 'e2e8f0', 3 + i * .2)
                  for i, line in enumerate(summary.splitlines())]
        lines += [('Observed flow != confirmed vulnerability', 30, 462, 'fbbf24', 5)]
        filters = []
        for i, (line, x, y, color, start) in enumerate(lines):
            (work / f'line{i}.txt').write_text(line)
            filters.append(f"drawtext=fontfile=font.ttf:textfile=line{i}.txt:"
                           f"expansion=none:fontsize=23:fontcolor=0x{color}:"
                           f"x={x}:y={y}:enable='gte(t,{start})'")
        filters.append('split[a][b];[a]palettegen=stats_mode=diff[p];'
                       '[b][p]paletteuse=dither=bayer')
        output = ROOT / 'docs/assets/quickstart.gif'
        output.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                        '-f', 'lavfi', '-i', 'color=c=0x0f172a:s=880x520:r=10:d=9',
                        '-filter_complex', ','.join(filters), '-loop', '0',
                        str(output)], cwd=work, check=True)
    print(f'Created {output}')


if __name__ == '__main__':
    main()
