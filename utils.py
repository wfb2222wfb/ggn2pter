"""Shared utilities for ggn2pter.

Consolidates duplicated patterns:
- Cookie loading and session creation
- Release title normalization
- Verified status determination
- Non-empty input prompts
- Image hosting uploads
- Indienova game lookup
- File existence helpers
"""

import json
import os

import requests
import scatfunc

import constant

HEADERS = constant.headers


def file_exists(filename):
    """Check if a file exists in the current working directory."""
    return filename in os.listdir()


def load_cookies(site_key):
    """Load cookies for a given site from cookies.json.

    Args:
        site_key: Key in cookies.json ('ggn' or 'pter').

    Returns:
        A cookiejar suitable for requests.Session.
    """
    with open('cookies.json', 'r') as r:
        cookies = json.load(r)
    cookie_dict = scatfunc.cookie2dict(cookies[site_key])
    return requests.utils.cookiejar_from_dict(cookie_dict)


def create_session(cookies=None, site_key=None):
    """Create a requests.Session with standard headers and optional cookies.

    Args:
        cookies: Pre-built cookie jar to use directly.
        site_key: If cookies is None, load cookies for this site from cookies.json.

    Returns:
        A configured requests.Session instance.
    """
    session = requests.Session()
    session.headers = HEADERS
    if cookies:
        session.cookies = cookies
    elif site_key:
        session.cookies = load_cookies(site_key)
    return session


def clean_release_title(title):
    """Normalize a release title by removing slashes and FitGirl tags.

    Args:
        title: Raw release title string.

    Returns:
        Cleaned title string.
    """
    return title.replace('/', '').replace('[FitGirl Repack]', '-Fitgirl')


def is_verified_release(release_type):
    """Determine if a release type qualifies as verified.

    Args:
        release_type: The release type string (e.g. 'P2P', 'DRM Free').

    Returns:
        'yes' if verified, 'no' otherwise.
    """
    return 'yes' if release_type in 'P2P DRM Free' else 'no'


def true_input(content):
    """Prompt user for input, rejecting empty responses.

    Args:
        content: The prompt string to display.

    Returns:
        Non-empty user input string.
    """
    while True:
        output = input(content)
        if output == '':
            print('输入内容不能为空！')
        else:
            return output


def upload_imgbb(img):
    """Upload an image URL to imgbb hosting.

    Args:
        img: Image URL to upload.

    Returns:
        The hosted image display URL, or original URL on failure.
    """
    api = 'https://api.imgbb.com/1/upload'
    data = {'key': constant.imgbb_key, 'image': img}
    response = requests.post(url=api, data=data).json()
    if response['success']:
        img = response['data']['display_url']
    return img


def find_indie(game_name):
    """Search indienova for game entries.

    Args:
        game_name: Name of the game to search for.

    Returns:
        Dict mapping index strings to game data entries.
    """
    api_url = 'https://indienova.com/get/gameDBName'
    num = 1
    params = {'query': game_name}
    data = {}
    res = requests.get(api_url, headers=HEADERS, params=params).json()
    for i in res:
        data[str(num)] = i
        num += 1
    return data
