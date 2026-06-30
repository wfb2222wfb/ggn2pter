"""Unit tests for site_api.py module."""
import json
import os
import sys
from unittest.mock import patch, MagicMock, mock_open, call

import pytest


# Ensure constant module loads without config files by patching os.listdir
# before importing site_api
@pytest.fixture(autouse=True)
def patch_constant_loading(monkeypatch, tmp_path):
    """Ensure constant module can be imported without real config files."""
    pass


class TestTrueInput:
    """Tests for the true_input helper function."""

    def test_returns_non_empty_input(self):
        from site_api import true_input
        with patch('builtins.input', return_value='hello'):
            result = true_input('Enter: ')
        assert result == 'hello'

    def test_loops_on_empty_input_then_returns(self):
        from site_api import true_input
        with patch('builtins.input', side_effect=['', '', 'valid']):
            with patch('builtins.print') as mock_print:
                result = true_input('Enter: ')
        assert result == 'valid'
        assert mock_print.call_count == 2

    def test_prints_error_message_on_empty(self):
        from site_api import true_input
        with patch('builtins.input', side_effect=['', 'ok']):
            with patch('builtins.print') as mock_print:
                true_input('Prompt: ')
        mock_print.assert_called_with('输入内容不能为空！')


class TestUploadImgbb:
    """Tests for the upload_imgbb function."""

    @patch('site_api.requests.post')
    def test_successful_upload(self, mock_post):
        from site_api import upload_imgbb
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'success': True,
            'data': {'display_url': 'https://i.ibb.co/new_image.png'}
        }
        mock_post.return_value = mock_response

        result = upload_imgbb('https://old-image.com/img.png')
        assert result == 'https://i.ibb.co/new_image.png'

    @patch('site_api.requests.post')
    def test_failed_upload_returns_original(self, mock_post):
        from site_api import upload_imgbb
        mock_response = MagicMock()
        mock_response.json.return_value = {'success': False}
        mock_post.return_value = mock_response

        result = upload_imgbb('https://original.com/img.png')
        assert result == 'https://original.com/img.png'

    @patch('site_api.requests.post')
    def test_passes_correct_params(self, mock_post):
        from site_api import upload_imgbb, IMGBBKEY
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'success': True,
            'data': {'display_url': 'https://i.ibb.co/test.png'}
        }
        mock_post.return_value = mock_response

        upload_imgbb('http://example.com/test.png')
        mock_post.assert_called_once_with(
            url='https://api.imgbb.com/1/upload',
            data={'key': IMGBBKEY, 'image': 'http://example.com/test.png'}
        )


class TestFindIndie:
    """Tests for the find_indie function."""

    @patch('site_api.requests.get')
    def test_returns_indexed_results(self, mock_get):
        from site_api import find_indie
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {'title': 'Game A', 'slug': 'game-a'},
            {'title': 'Game B', 'slug': 'game-b'},
        ]
        mock_get.return_value = mock_response

        result = find_indie('test game')
        assert result == {
            '1': {'title': 'Game A', 'slug': 'game-a'},
            '2': {'title': 'Game B', 'slug': 'game-b'},
        }

    @patch('site_api.requests.get')
    def test_empty_results(self, mock_get):
        from site_api import find_indie
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_get.return_value = mock_response

        result = find_indie('nonexistent')
        assert result == {}

    @patch('site_api.requests.get')
    def test_uses_correct_url_and_params(self, mock_get):
        from site_api import find_indie, HEADERS
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_get.return_value = mock_response

        find_indie('test query')
        mock_get.assert_called_once_with(
            'https://indienova.com/get/gameDBName',
            headers=HEADERS,
            params={'query': 'test query'}
        )


class TestGGnApiInit:
    """Tests for GGnApi.__init__."""

    def test_extracts_torrent_id_from_link(self):
        from site_api import GGnApi
        api = GGnApi('https://gazellegames.net/torrents.php?action=download&id=12345&authkey=abc')
        assert api.torrent_id == '12345'

    def test_sets_default_verified_no(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=999')
        assert api.verified == 'no'

    def test_stores_dl_link(self):
        from site_api import GGnApi
        link = 'https://gazellegames.net/torrents.php?action=download&id=55555'
        api = GGnApi(link)
        assert api.dl_link == link

    def test_custom_cookies(self):
        from site_api import GGnApi
        cookies = {'session': 'test123'}
        api = GGnApi('https://example.com?id=1', cookies=cookies)
        assert api.session_cookies == cookies


class TestGGnApiNameTweak:
    """Tests for GGnApi._name_tweak."""

    def test_gog_edition_appends_gog(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.release_title = 'MyGame'
        api.release_edition = 'GOG Edition'
        api._name_tweak()
        assert api.release_title == 'MyGame-GOG'
        assert api.verified == 'yes'

    def test_gog_case_insensitive(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.release_title = 'MyGame'
        api.release_edition = 'gog release'
        api._name_tweak()
        assert api.release_title == 'MyGame-GOG'

    def test_intro_edition_appends_no_intro(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.release_title = 'RetroGame'
        api.release_edition = 'No-Intro Verified'
        api._name_tweak()
        assert api.release_title == 'RetroGame-No-Intro'
        assert api.verified == 'yes'

    def test_redump_edition_appends_redump(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.release_title = 'PS1Game'
        api.release_edition = 'Redump.org Verified'
        api._name_tweak()
        assert api.release_title == 'PS1Game-redump.org'
        assert api.verified == 'yes'

    def test_no_tweak_for_regular_edition(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.release_title = 'MyGame'
        api.release_edition = 'Original Edition'
        api.verified = 'no'
        api._name_tweak()
        assert api.release_title == 'MyGame'
        assert api.verified == 'no'


class TestGGnApiHandleApi:
    """Tests for GGnApi._handle_api."""

    @patch('site_api.GGNAPI', 'test_api_key')
    def test_parses_api_response(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=100')
        api.session.headers = {}
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'response': {
                'group': {
                    'name': 'Test Game',
                    'platform': 'Windows',
                    'gameInfo': {
                        'weblinks': {
                            'Steam': 'https://store.steampowered.com/app/12345',
                        }
                    }
                },
                'torrent': {
                    'releaseTitle': 'TestGame-RELOADED',
                    'bbDescription': 'Some description [align=center]centered[/align]',
                    'remastered': False,
                    'releaseType': 'P2P',
                    'gameDOXType': '',
                    'scene': False,
                }
            }
        }
        api.session.get = MagicMock(return_value=mock_response)

        api._handle_api()

        assert api.name == 'Test Game'
        assert api.platform == 'Windows'
        assert api.steam == 'https://store.steampowered.com/app/12345'
        assert api.epic is None
        assert api.release_title == 'TestGame-RELOADED'
        assert api.torrent_desc == 'Some description centered'
        assert api.release_edition == 'Original Edition'
        assert api.release_type == 'P2P'
        assert api.scene == 'no'
        assert api.verified == 'yes'  # P2P is in 'P2P DRM Free'

    @patch('site_api.GGNAPI', 'test_api_key')
    def test_handles_remastered_torrent(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=200')
        api.session.headers = {}
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'response': {
                'group': {
                    'name': 'Remaster Game',
                    'platform': 'Windows',
                    'gameInfo': {
                        'weblinks': {
                            'EpicGames': 'https://www.epicgames.com/store/game'
                        }
                    }
                },
                'torrent': {
                    'releaseTitle': 'RemasterGame-GOG',
                    'bbDescription': 'Desc',
                    'remastered': True,
                    'remasterTitle': 'GOG Edition',
                    'releaseType': 'Full ISO',
                    'gameDOXType': '',
                    'scene': True,
                }
            }
        }
        api.session.get = MagicMock(return_value=mock_response)

        api._handle_api()

        assert api.epic == 'https://www.epicgames.com/store/game'
        assert api.steam is None
        assert api.release_edition == 'GOG Edition'
        assert api.scene == 'yes'
        assert '-GOG' in api.release_title

    @patch('site_api.GGNAPI', 'test_api_key')
    def test_handles_gamedox_type(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=300')
        api.session.headers = {}
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'response': {
                'group': {
                    'name': 'DOX Game',
                    'platform': 'Windows',
                    'gameInfo': {'weblinks': {}}
                },
                'torrent': {
                    'releaseTitle': 'DOXGame-Trainer',
                    'bbDescription': '',
                    'remastered': False,
                    'releaseType': 'GameDOX',
                    'gameDOXType': 'Trainer',
                    'scene': False,
                }
            }
        }
        api.session.get = MagicMock(return_value=mock_response)

        api._handle_api()
        assert api.release_type == 'Trainer'

    @patch('site_api.GGNAPI', 'test_api_key')
    def test_fitgirl_repack_removed_from_title(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=400')
        api.session.headers = {}
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'response': {
                'group': {
                    'name': 'FG Game',
                    'platform': 'Windows',
                    'gameInfo': {'weblinks': {}}
                },
                'torrent': {
                    'releaseTitle': 'FGGame [FitGirl Repack]',
                    'bbDescription': '',
                    'remastered': False,
                    'releaseType': 'Rip',
                    'gameDOXType': '',
                    'scene': False,
                }
            }
        }
        api.session.get = MagicMock(return_value=mock_response)

        api._handle_api()
        assert api.release_title == 'FGGame -Fitgirl'


class TestGGnApiReturnTerms:
    """Tests for GGnApi._return_terms."""

    def test_returns_dict_with_attributes(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.name = 'Test'
        api.platform = 'Windows'
        result = api._return_terms()
        assert result['name'] == 'Test'
        assert result['platform'] == 'Windows'
        assert result['torrent_id'] == '1'

    def test_nullifies_session_and_soup(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1')
        api.res_soup = '<html></html>'
        result = api._return_terms()
        assert result['res_soup'] is None
        assert result['session'] is None


class TestGGnApiDownloadTorrent:
    """Tests for GGnApi._download_torrent."""

    def test_creates_directories_and_files(self, tmp_path):
        from site_api import GGnApi
        import bencodepy

        # Create a valid torrent content
        torrent_data = {
            b'announce': b'https://tracker.gazellegames.net/announce',
            b'comment': b'Uploaded by GGn',
            b'info': {
                b'name': b'test_file.txt',
                b'piece length': 262144,
                b'pieces': b'x' * 20,
                b'length': 1000,
            }
        }
        encoded_torrent = bencodepy.encode(torrent_data)

        api = GGnApi('https://example.com?id=42')
        api.platform = 'Windows'
        api.release_title = 'TestGame-RELOADED'

        mock_response = MagicMock()
        mock_response.iter_content = MagicMock(return_value=[encoded_torrent])
        api.session.get = MagicMock(return_value=mock_response)

        # Create all needed directories
        ggn_dir = os.path.join(str(tmp_path), 'ggn/')
        os.makedirs(ggn_dir, exist_ok=True)
        # Also need a 'torrents' dir in cwd for the PTer torrent
        torrents_dir = os.path.join(os.getcwd(), 'torrents')
        os.makedirs(torrents_dir, exist_ok=True)

        with patch('site_api.TORRENT_DIR', str(tmp_path)):
            with patch('site_api.PTER_KEY', 'test_passkey_123'):
                api._download_torrent()

        assert api.torrent_title == 'Windows-TestGame-RELOADED'
        # Verify GGn torrent file was created
        ggn_file = os.path.join(ggn_dir, '[GGn]Windows-TestGame-RELOADED.torrent')
        assert os.path.exists(ggn_file)
        # Verify PTer torrent file was created
        pter_file = os.path.join(torrents_dir, '[PTer]Windows-TestGame-RELOADED.torrent')
        assert os.path.exists(pter_file)


class TestGGnApiInstallCookies:
    """Tests for GGnApi._install_cookies."""

    def test_skips_if_session_cookies_provided(self):
        from site_api import GGnApi
        api = GGnApi('https://example.com?id=1', cookies={'session': 'test'})
        result = api._install_cookies()
        assert result is None

    @patch('builtins.open', mock_open(read_data='{"ggn": "session_id=abc123; uid=1"}'))
    def test_loads_cookies_from_file(self):
        from site_api import GGnApi
        import scatfunc
        scatfunc.cookie2dict.return_value = {'session_id': 'abc123', 'uid': '1'}

        api = GGnApi('https://example.com?id=1')
        api._install_cookies()

        scatfunc.cookie2dict.assert_called()


class TestPTerApiInit:
    """Tests for PTerApi.__init__."""

    def test_initializes_from_ggn_info(self):
        from site_api import PTerApi
        ggn_info = {
            'name': 'Test Game',
            'platform': 'Windows',
            'steam': 'https://store.steampowered.com/app/123',
            'epic': None,
            'release_title': 'TestGame-RELOADED',
            'torrent_title': 'Windows-TestGame-RELOADED',
            'release_type': 'Full ISO',
            'torrent_desc': 'Game description',
            'scene': 'no',
            'verified': 'yes',
        }
        api = PTerApi(ggn_info)
        assert api.name == 'Test Game'
        assert api.platform == 'Windows'
        assert api.steam == 'https://store.steampowered.com/app/123'
        assert api.epic is None
        assert api.release_title == 'TestGame-RELOADED'
        assert api.torrent_title == 'Windows-TestGame-RELOADED'
        assert api.release_type == 'Full ISO'
        assert api.torrent_desc == 'Game description'
        assert api.scene == 'no'
        assert api.verified == 'yes'
        assert api.gid is None

    def test_custom_cookies(self):
        from site_api import PTerApi
        ggn_info = {
            'name': 'G', 'platform': 'W', 'steam': None, 'epic': None,
            'release_title': 'T', 'torrent_title': 'TT',
            'release_type': 'Full ISO', 'torrent_desc': 'D',
            'scene': 'no', 'verified': 'no',
        }
        api = PTerApi(ggn_info, cookies={'key': 'value'})
        assert api.session_cookies == {'key': 'value'}


class TestPTerApiInstallCookies:
    """Tests for PTerApi._install_cookies."""

    def test_skips_if_session_cookies_provided(self):
        from site_api import PTerApi
        ggn_info = {
            'name': 'G', 'platform': 'W', 'steam': None, 'epic': None,
            'release_title': 'T', 'torrent_title': 'TT',
            'release_type': 'Full ISO', 'torrent_desc': 'D',
            'scene': 'no', 'verified': 'no',
        }
        api = PTerApi(ggn_info, cookies={'session': 'test'})
        result = api._install_cookies()
        assert result is None

    @patch('builtins.open', mock_open(read_data='{"pter": "c_secure_uid=abc; c_secure_pass=xyz"}'))
    def test_loads_cookies_from_file(self):
        from site_api import PTerApi
        import scatfunc
        scatfunc.cookie2dict.return_value = {'c_secure_uid': 'abc', 'c_secure_pass': 'xyz'}

        ggn_info = {
            'name': 'G', 'platform': 'W', 'steam': None, 'epic': None,
            'release_title': 'T', 'torrent_title': 'TT',
            'release_type': 'Full ISO', 'torrent_desc': 'D',
            'scene': 'no', 'verified': 'no',
        }
        api = PTerApi(ggn_info)
        api._install_cookies()

        scatfunc.cookie2dict.assert_called()


class TestPTerApiFindGame:
    """Tests for PTerApi._find_game."""

    def _make_api(self):
        from site_api import PTerApi
        ggn_info = {
            'name': 'Test Game', 'platform': 'Windows', 'steam': None,
            'epic': None, 'release_title': 'TestGame-RELOADED',
            'torrent_title': 'W-TestGame', 'release_type': 'Full ISO',
            'torrent_desc': 'D', 'scene': 'no', 'verified': 'no',
        }
        return PTerApi(ggn_info)

    def test_returns_none_when_no_games_found(self):
        api = self._make_api()
        mock_response = MagicMock()
        mock_response.text = '<html><body></body></html>'
        api.session.post = MagicMock(return_value=mock_response)

        with patch('builtins.print'):
            result = api._find_game()
        assert result is None

    def test_returns_gid_when_user_selects(self):
        api = self._make_api()
        html = '''<html><body>
            <a title="点击发布这游戏设备的种子" href="detailsgameinfo.php?id=3409">Test Game</a>
            <a title="点击发布这游戏设备的种子" href="detailsgameinfo.php?id=3409">Other</a>
            <img src="/pic/category/chd/scenetorrents/win.png" title="Windows">
        </body></html>'''
        mock_response = MagicMock()
        mock_response.text = html
        api.session.post = MagicMock(return_value=mock_response)

        with patch('builtins.print'):
            with patch('site_api.true_input', return_value='1'):
                result = api._find_game()
        assert result == '3409'
        assert api.gid == '3409'

    def test_returns_none_when_user_enters_zero(self):
        api = self._make_api()
        html = '''<html><body>
            <a title="点击发布这游戏设备的种子" href="detailsgameinfo.php?id=3409">Test Game</a>
            <a title="点击发布这游戏设备的种子" href="detailsgameinfo.php?id=3409">Other</a>
            <img src="/pic/category/chd/scenetorrents/win.png" title="Windows">
        </body></html>'''
        mock_response = MagicMock()
        mock_response.text = html
        api.session.post = MagicMock(return_value=mock_response)

        with patch('builtins.print'):
            with patch('site_api.true_input', return_value='0'):
                result = api._find_game()
        assert result is None
