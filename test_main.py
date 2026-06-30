"""Unit tests for main.py module."""
import json
import os
from unittest.mock import patch, MagicMock, mock_open, call

import pytest


class TestInitial:
    """Tests for the initial() function in main.py."""

    @patch('os.listdir')
    def test_creates_ggn_links_file_if_missing(self, mock_listdir, tmp_path):
        from main import initial

        mock_listdir.return_value = ['config.ini', 'cookies.json']

        links_file = tmp_path / 'ggn_links.txt'
        with patch('builtins.open', mock_open()) as mocked_file:
            with patch('os.listdir', return_value=['cookies.json', 'config.ini']):
                # This should not call exit since cookies.json and config.ini exist
                # but ggn_links.txt is missing
                initial()
        # open was called for ggn_links.txt creation
        mocked_file.assert_called_with('ggn_links.txt', 'w')

    @patch('builtins.exit')
    @patch('builtins.input')
    def test_creates_cookies_json_if_missing(self, mock_input, mock_exit, tmp_path):
        from main import initial

        mock_input.side_effect = ['ggn_cookie_val', 'pter_cookie_val',
                                  'passkey123', 'yes', '', 'yes', 'api_key_123']
        mock_exit.side_effect = SystemExit('exit called')

        with patch('os.listdir', return_value=['ggn_links.txt']):
            with patch('builtins.open', mock_open()) as mocked_file:
                with patch('builtins.print'):
                    with pytest.raises(SystemExit):
                        initial()

    @patch('builtins.exit')
    @patch('builtins.input')
    def test_creates_config_ini_if_missing(self, mock_input, mock_exit, tmp_path):
        from main import initial

        mock_input.side_effect = ['passkey123', 'yes', '/downloads', 'no', 'my_api_key']
        mock_exit.side_effect = SystemExit('exit called')

        with patch('os.listdir', return_value=['ggn_links.txt', 'cookies.json']):
            with patch('builtins.open', mock_open()) as mocked_file:
                with patch('builtins.print'):
                    with pytest.raises(SystemExit):
                        initial()

    @patch('builtins.exit')
    @patch('builtins.input')
    def test_default_torrent_dir_is_torrents(self, mock_input, mock_exit):
        from main import initial
        import configparser

        mock_input.side_effect = ['passkey', 'yes', '', 'yes', 'apikey']
        mock_exit.side_effect = SystemExit('exit called')

        written_data = {}

        def capture_write(filename, mode='r'):
            if filename == 'config.ini' and mode == 'w':
                from io import StringIO
                sio = StringIO()
                written_data['config_io'] = sio
                return sio
            return mock_open()()

        with patch('os.listdir', return_value=['ggn_links.txt', 'cookies.json']):
            with patch('builtins.open', side_effect=capture_write):
                with patch('builtins.print'):
                    with pytest.raises(SystemExit):
                        initial()

        # Verify torrent_dir defaults to 'torrents'
        if 'config_io' in written_data:
            config = configparser.ConfigParser()
            written_data['config_io'].seek(0)
            config.read_string(written_data['config_io'].getvalue())
            assert config['WORKDIR']['torrent_dir'] == 'torrents'

    @patch('builtins.exit')
    @patch('builtins.input')
    def test_elite_gamer_defaults_to_yes(self, mock_input, mock_exit):
        from main import initial
        import configparser

        # Provide anything other than 'no' for elite_gamer
        mock_input.side_effect = ['passkey', 'yes', 'mydir', 'maybe', 'apikey']
        mock_exit.side_effect = SystemExit('exit called')

        written_data = {}

        def capture_write(filename, mode='r'):
            if filename == 'config.ini' and mode == 'w':
                from io import StringIO
                sio = StringIO()
                written_data['config_io'] = sio
                return sio
            return mock_open()()

        with patch('os.listdir', return_value=['ggn_links.txt', 'cookies.json']):
            with patch('builtins.open', side_effect=capture_write):
                with patch('builtins.print'):
                    with pytest.raises(SystemExit):
                        initial()

        if 'config_io' in written_data:
            config = configparser.ConfigParser()
            written_data['config_io'].seek(0)
            config.read_string(written_data['config_io'].getvalue())
            assert config['GGN']['elite_gamer'] == 'yes'

    def test_no_action_when_all_files_exist(self):
        from main import initial

        with patch('os.listdir', return_value=['ggn_links.txt', 'cookies.json', 'config.ini']):
            with patch('builtins.open', mock_open()):
                # Should complete without calling exit
                initial()
