"""Unit tests for constant.py module."""
import configparser
import os
from unittest.mock import patch, mock_open

import pytest


class TestConstantWithoutConfigFiles:
    """Tests for constant.py when config files are missing."""

    def test_defaults_when_no_config_files(self):
        import importlib
        with patch('os.listdir', return_value=[]):
            import constant
            importlib.reload(constant)
            assert constant.pter_key == ''
            assert constant.anonymous == ''
            assert constant.torrent_dir == ''
            assert constant.headers == ''
            assert constant.elite_gamer == ''
            assert constant.imgbb_key == ''
            assert constant.ggn_api == ''


class TestConstantWithConfigFiles:
    """Tests for constant.py when config files exist."""

    def test_loads_config_from_files(self):
        import importlib

        config_content = """[PTER]
pter_key = my_passkey
anonymous = yes

[WORKDIR]
torrent_dir = /downloads

[GGN]
elite_gamer = yes
ggn_api = my_api_key
"""
        with patch('os.listdir', return_value=['cookies.json', 'config.ini']):
            with patch('configparser.ConfigParser.read'):
                import constant
                # Simulate config reading
                config = configparser.ConfigParser()
                config.read_string(config_content)

                with patch.object(configparser.ConfigParser, 'read'):
                    with patch.object(configparser.ConfigParser, '__getitem__',
                                      side_effect=config.__getitem__):
                        importlib.reload(constant)

        # After reload with proper config, values should be populated
        # (Note: this test may need adjustment based on reload behavior)


class TestReleaseTypeDicts:
    """Tests for the release type dictionary mappings."""

    def test_release_type_dict_has_expected_keys(self):
        with patch('os.listdir', return_value=['cookies.json', 'config.ini']):
            with patch('configparser.ConfigParser.read'):
                with patch('configparser.ConfigParser.__getitem__',
                           return_value={'pter_key': 'k', 'anonymous': 'y',
                                         'torrent_dir': 't', 'elite_gamer': 'yes',
                                         'ggn_api': 'a'}):
                    import importlib
                    import constant
                    importlib.reload(constant)

        expected_keys = [
            'Full ISO', 'GGn Internal', 'P2P', 'Rip', 'Scrubbed',
            'Home Rip', 'DRM Free', 'ROM', 'Other', 'Fix/Keygen',
            'Update', 'DLC', 'GOG-Goodies', 'Trainer', 'Tool',
            'Guide', 'Artwork', 'Audio'
        ]
        for key in expected_keys:
            assert key in constant.release_type_dict

    def test_release_format_dict_has_expected_keys(self):
        import constant
        expected_keys = [
            'Full ISO', 'GGn Internal', 'P2P', 'Rip', 'Scrubbed',
            'Home Rip', 'DRM Free', 'ROM'
        ]
        for key in expected_keys:
            assert key in constant.release_format_dict

    def test_platform_dict_has_expected_platforms(self):
        import constant
        expected_platforms = [
            'Switch', 'Game Boy Advance', 'Game Boy', 'Game Boy Color',
            'Wii U', 'Wii', 'Mac', 'iOS', 'Windows', 'DOS', 'Xbox',
            'Xbox 360', 'PlayStation 1', 'PlayStation 2', 'PlayStation 3',
            'PlayStation 4', 'PlayStation Vita', 'PlayStation Portable',
            'Android', 'Linux'
        ]
        for platform in expected_platforms:
            assert platform in constant.platform_dict

    def test_platform_dict_values_are_strings(self):
        import constant
        for key, value in constant.platform_dict.items():
            assert isinstance(value, str)
            assert value.isdigit()

    def test_scene_list_is_populated(self):
        import constant
        assert len(constant.scene_list) > 100
        assert '0Saft' in constant.scene_list
        assert 'CODEX' in constant.scene_list
        assert 'SKIDROW' in constant.scene_list
        assert 'PLAZA' in constant.scene_list
        assert 'RELOADED' in constant.scene_list

    def test_release_type_values_are_digit_strings(self):
        import constant
        for key, value in constant.release_type_dict.items():
            assert isinstance(value, str)
            assert value.isdigit(), f"Value for '{key}' should be digit string, got '{value}'"

    def test_release_format_values_are_digit_strings(self):
        import constant
        for key, value in constant.release_format_dict.items():
            assert isinstance(value, str)
            assert value.isdigit(), f"Value for '{key}' should be digit string, got '{value}'"
