# 크크디 홈페이지 (크크디.com)

정적 사이트입니다. 내용은 `_build/` 의 md 파일을 고치고 `python3 _build/build.py` 로 다시 만듭니다.

페이지를 다시 만든 뒤에는 `python3 _build/inject_tags.py` 로 메타 픽셀·GA4 태그를 다시 넣습니다 (이미 있으면 건너뜀).
