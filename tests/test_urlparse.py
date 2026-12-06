import pytest

from core.urlparse import extract_video_id, target_url

@pytest.mark.parametrize("url", [
    "https://youtube.com/shorts/2bia1H4SgNc?si=-jbs9_Cn03dWnWc7",
    "youtube.com/shorts/2bia1H4SgNc/",
    "HTTPS://WWW.YOUTUBE.COM/SHORTS/2bia1H4SgNc",
    "https://www.youtube.com/watch?v=2bia1H4SgNc&t=10",
    "https://youtu.be/2bia1H4SgNc?si=x",
    "2bia1H4SgNc",
])
def test_variants(url):
    assert extract_video_id(url) == "2bia1H4SgNc"

def test_bad_host():
    with pytest.raises(ValueError):
        extract_video_id("https://vimeo.com/12345678901")

def test_target_kind():
    assert target_url("abc", "shorts").endswith("/shorts/abc")
    assert "watch?v=" in target_url("abc", "watch")