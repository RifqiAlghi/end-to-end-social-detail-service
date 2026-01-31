import requests
import re


def get_final_url(short_url):
    resp = requests.get(
        short_url,
        headers={"User-Agent": "Mozilla/5.0"},
        allow_redirects=True,
        timeout=10
    )
    return resp.url


def get_post_id(url):
    pattern = r"/(video|photo)/(\d+)"

    match = re.search(pattern, url)
    if match:
        return match.group(2)

    final_url = get_final_url(url)
    match = re.search(pattern, final_url)
    if match:
        return match.group(2)

    return None


if __name__ == "__main__":
    full_url = get_final_url("https://vt.tiktok.com/ZS59X6SrW/")
    post_id = get_post_id(full_url)

    print(f"full_url: {full_url}")
    print(f"post_id: {post_id}")