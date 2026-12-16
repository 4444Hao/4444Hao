"""Offline regression tests; no external requests are made."""
import unittest
from datetime import datetime, timezone
from fetch_stats import collect

NOW = datetime(2026, 12, 16, tzinfo=timezone.utc)
USER = {'public_repos': 25, 'followers': 2, 'created_at': '2025-01-01T00:00:00Z'}
OLD = {'username': '4444Hao', 'public_repos': 24, 'followers': 1, 'since': '2025-01-01', 'contributions': 11, 'this_year': 5, 'contribution_year': 2026}

def fail(*args): raise OSError('simulated failure')

def rest_only(url, token=None, payload=None):
    if payload is not None: raise AssertionError('GraphQL must not be called')
    return USER

def gql_fail(url, token=None, payload=None):
    if payload is None: return USER
    return {'errors': [{'message': 'denied'}]}

def success(url, token=None, payload=None):
    if payload is None: return USER
    return {'data': {'user': {'contributionsCollection': {'contributionCalendar': {'totalContributions': 7}}}}}

class StatsTests(unittest.TestCase):
    def test_no_token(self):
        result=collect('4444Hao', {}, NOW, rest_only)
        self.assertEqual(result['public_repos'], 25)
        self.assertNotIn('contributions', result)
    def test_total_failure(self):
        self.assertEqual(collect('4444Hao', OLD, NOW, fail, 'dummy'), OLD)
    def test_partial_failure(self):
        result=collect('4444Hao', OLD, NOW, gql_fail, 'dummy')
        self.assertEqual(result['followers'], 2)
        self.assertEqual(result['contributions'], OLD['contributions'])
    def test_success(self):
        result=collect('4444Hao', {}, NOW, success, 'dummy')
        self.assertEqual(result['contributions'], 14)
        self.assertEqual(result['this_year'], 7)
        self.assertEqual(result['contribution_year'], 2026)

if __name__ == '__main__': unittest.main()
