"""Run offline by default; use --fetch to update GitHub data."""
import argparse
import json
from pathlib import Path
from fetch_stats import load_cache, refresh
from render_profile import render

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--svg-only', action='store_true', help='Skip local PNG previews')
    args = parser.parse_args()
    config = json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
    stats = refresh(config['username']) if args.fetch and config['stats']['enabled'] else load_cache()
    render(config, stats, png=not args.svg_only)

if __name__ == '__main__': main()
