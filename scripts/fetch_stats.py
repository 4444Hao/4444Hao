"""Fetch public profile metrics. Keep valid cached values on failure."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data/stats.json'

def load_cache(path=CACHE):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('Invalid stats cache')
    return data

def request(url, token=None, payload=None):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'ReachFor-Profile'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    if payload is not None:
        headers['Content-Type'] = 'application/json'
    req = Request(url, data=json.dumps(payload).encode() if payload is not None else None, headers=headers)
    with urlopen(req, timeout=20) as response:
        return json.load(response)

def number(value):
    if type(value) is not int or value < 0:
        raise ValueError('Invalid count')
    return value

def collect(username, old, now=None, requester=request, token=None):
    now = now or datetime.now(timezone.utc)
    out = dict(old) if old.get('username') == username else {'username': username}
    url = 'https://api.github.com/users/' + quote(username, safe='')
    for credential in ([token, None] if token else [None]):
        try:
            user = requester(url, credential)
            since = datetime.fromisoformat(user['created_at'].replace('Z', '+00:00'))
            values = {'public_repos': number(user['public_repos']), 'followers': number(user['followers']), 'since': since.date().isoformat()}
            out.update(values)
            break
        except Exception as exc:
            print('Public profile request failed:', type(exc).__name__)
    if not token:
        print('No API token; contribution cache retained (or unavailable).')
        return out
    if 'since' not in out:
        print('Creation date unavailable; contributions not queried.')
        return out
    try:
        first = int(out['since'][:4])
        if first < 2008 or first > now.year:
            raise ValueError('Invalid account year')
        counts = {}
        query = '''query($login: String!, $from: DateTime!, $to: DateTime!) {
          user(login: $login) { contributionsCollection(from: $from, to: $to) {
            contributionCalendar { totalContributions }
          } }
        }'''
        for year in range(first, now.year + 1):
            start = datetime(year, 1, 1, tzinfo=timezone.utc)
            end = min(now, datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
            stamp = lambda t: t.strftime('%Y-%m-%dT%H:%M:%SZ')
            data = requester('https://api.github.com/graphql', token, {'query': query, 'variables': {'login': username, 'from': stamp(start), 'to': stamp(end)}})
            if data.get('errors'):
                raise ValueError('GraphQL returned errors')
            counts[year] = number(data['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions'])
        out.update(contributions=sum(counts.values()), this_year=counts[now.year], contribution_year=now.year)
    except Exception as exc:
        print('Contribution query failed; retaining previous valid counts:', type(exc).__name__)
    return out

def refresh(username):
    old = load_cache()
    token = os.environ.get('PROFILE_STATS_TOKEN') or os.environ.get('GITHUB_TOKEN') or None
    data = collect(username, old, token=token)
    if data != old:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        tmp.replace(CACHE)
    return data
