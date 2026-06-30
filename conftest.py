"""
Pytest configuration and fixtures.
Creates a mock scatfunc module since the real one is unavailable from its
private repository.
"""
import sys
from unittest.mock import MagicMock

# Create a mock scatfunc module so that imports of site_api and constant work
scatfunc_mock = MagicMock()
scatfunc_mock.cookie2dict = MagicMock(return_value={'session_id': 'abc123'})
scatfunc_mock.steam_api = MagicMock(return_value={
    'about': 'A game description',
    'year': '2021',
    'chinese_name': 'Test Game CN'
})
scatfunc_mock.indie_nova_api = MagicMock(return_value={
    'about': 'An indie game',
    'year': '2020',
    'chinese_name': 'Indie CN'
})
scatfunc_mock.back0day = MagicMock(return_value='GameTitle-RELOADED')
sys.modules['scatfunc'] = scatfunc_mock
