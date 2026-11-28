# 센텀장로교회 모바일 QR 주보 (자동 업데이트)

매주 센텀장로교회 홈페이지(`https://www.centum.org/?idx=c65f8e88d2084f/c65f8e997208a8`)에서 최신 주보를 자동으로 가져와 스마트폰에서 보기 편한 4페이지로 분할해 보여주는 무료 웹 서비스입니다.

## 초기 세팅 방법 (1회만 진행)

1. **GitHub 가입 및 저장소(Repository) 생성**
   - [github.com](https://github.com)에 무료 가입 후 `New repository` 클릭
   - 이름: `centum-jubo` / 공개 설정: **Public** 선택 후 생성
2. **파일 업로드**
   - 압축을 푼 폴더 안의 모든 파일(`index.html`, `data.json`, `requirements.txt`, `images/`, `scripts/`, `.github/`)을 저장소에 업로드
3. **GitHub Pages 켜기 (고정 주소 발급)**
   - 저장소 상단 `Settings` → 좌측 `Pages` → Source를 `Deploy from a branch`, Branch를 `main` / `/ (root)` 선택 후 `Save`
   - 1~2분 뒤 상단에 고정 주소가 생성됩니다: `https://<본인아이디>.github.io/centum-jubo/`
4. **자동화 권한 켜기 및 첫 테스트**
   - 저장소 상단 `Settings` → `Actions` → `General` → 하단 Workflow permissions에서 **Read and write permissions** 선택 후 `Save`
   - 저장소 상단 `Actions` 탭 → `Update Centum Jubo Automatically` → `Run workflow` 클릭
5. **QR 코드 제작**
   - 발급된 고정 주소(`https://<본인아이디>.github.io/centum-jubo/`)로 QR 코드를 생성해 의자에 부착하면 완료!
