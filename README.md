# 아랍 뉴스 트래커 (Arab News Tracker)

네이버 뉴스 API를 활용하여 아랍 17개국 관련 뉴스를 수집하고 분석하여 시각화하는 웹 애플리케이션입니다.

## 주요 기능

1. **국가별 데이터 조회**: 17개 아랍 국가별로 최근 1개월간 가장 많이 언급된 기업 Top 5 및 주요 사회 이슈 제공
2. **전체 아랍권 통합 데이터**: 아랍권 전체에서 가장 많이 언급된 기업 및 주요 사회 이슈 분석
3. **주요 국가 이슈**: 사우디아라비아, UAE, 이집트의 주요 이슈 제공
4. **실시간 뉴스 수집**: 네이버 뉴스 API를 통한 최신 뉴스 자동 수집
5. **뉴스 제목 기반 이슈 추출**: 실제 뉴스 제목을 요약하여 사회 이슈로 표시

## 프로젝트 구조

```
crawling/
├── app.py                      # Flask 메인 애플리케이션 (실행 파일)
├── backend/
│   ├── api.py                  # Flask API 서버
│   ├── analyzer.py             # 데이터 분석 (기업명, 사회 이슈 추출)
│   ├── config.py               # 설정 파일 (국가 목록 등)
│   └── naver_api_crawler.py    # 네이버 뉴스 API 크롤러
├── frontend/
│   ├── index.html              # 메인 페이지
│   ├── styles.css              # 스타일시트
│   ├── script.js               # 프론트엔드 로직
│   └── images/
│       └── logo.png            # 로고 이미지
├── data/                       # 수집된 데이터 저장 디렉토리
├── .env.example                # 환경 변수 예제 파일
├── .env                        # 환경 변수 파일 (직접 생성 필요)
├── requirements.txt            # Python 패키지 의존성
└── README.md                   # 프로젝트 설명서
```

## 설치 및 실행

### 1. 저장소 클론

```bash
git clone <repository-url>
cd crawling
```

### 2. 가상환경 생성 및 활성화

```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### 3. 패키지 설치

```bash
pip install -r requirements.txt
```

### 4. 네이버 API 키 발급 및 설정

#### 네이버 개발자 센터에서 API 키 발급

1. [네이버 개발자 센터](https://developers.naver.com/) 접속
2. 로그인 후 "오픈 API 이용 신청" → "어플리케이션 등록" 클릭
3. 어플리케이션 정보 입력:
   - **이름**: 원하는 이름 (예: "Arab News Tracker")
   - **사용 API**: "검색" 선택
   - **비로그인 오픈 API 서비스 환경**: "Web" 선택
   - **서비스 URL**: `http://localhost:5000` (또는 실제 도메인)
4. 등록 완료 후 **Client ID**와 **Client Secret** 확인

#### 환경 변수 설정

프로젝트 루트 디렉토리에 `.env` 파일을 생성하고 다음 내용을 입력하세요:

**방법 1: .env.example 파일 복사 (권장)**

```bash
# .env.example 파일을 복사하여 .env 파일 생성
cp .env.example .env

# .env 파일 편집 (텍스트 에디터 사용)
# Windows: notepad .env
# Mac/Linux: nano .env 또는 vim .env
```

**방법 2: 직접 생성**

프로젝트 루트에 `.env` 파일을 생성하고 다음 형식으로 입력:

```env
NAVER_CLIENT_ID=발급받은_Client_ID
NAVER_CLIENT_SECRET=발급받은_Client_Secret
```

**주의사항:**
- ✅ `.env` 파일은 Git에 커밋하지 마세요 (`.gitignore`에 이미 포함됨)
- ✅ 실제 API 키는 절대 공개 저장소에 업로드하지 마세요
- ✅ `.env.example` 파일은 예제용이므로 실제 키를 입력하지 마세요
- ✅ API 키는 개인별로 발급받아야 하며, 다른 사람의 키를 사용할 수 없습니다

**GitHub에서 클론한 경우:**
1. `.env.example` 파일을 `.env`로 복사
2. 네이버 개발자 센터에서 본인의 API 키 발급
3. `.env` 파일에 발급받은 키 입력

### 5. 애플리케이션 실행

```bash
python app.py
```

또는

```bash
python3 app.py
```

서버가 시작되면 다음 주소로 접속할 수 있습니다:
- 메인 페이지: `http://127.0.0.1:5000`
- HW1 페이지: `http://127.0.0.1:5000/hw1`

## 사용 방법

### 웹 인터페이스 사용

1. 브라우저에서 `http://127.0.0.1:5000` 접속
2. 메인 페이지에서 자동으로 크롤링이 시작됩니다
3. 로딩이 완료되면:
   - **첫 번째 섹션**: 17개 국가 버튼 클릭 시 해당 국가의 데이터 확인
   - **두 번째 섹션**: 아랍권 전체 통합 데이터 확인
   - **세 번째 섹션**: 주요 국가(사우디, UAE, 이집트) 이슈 확인

### API 엔드포인트

- `GET /api/countries`: 아랍 17개국 목록 반환
- `GET /api/country/<country>`: 특정 국가의 데이터 반환
- `GET /api/overall`: 전체 아랍권 통합 데이터 반환
- `GET /api/major-issues`: 주요 국가 이슈 반환
- `GET /api/crawling/status`: 크롤링 진행 상황 확인
- `POST /api/crawling/start`: 크롤링 시작
- `POST /api/crawling/stop`: 크롤링 중지

## 아랍 17개국 목록

이집트, 사우디아라비아, 요르단, 이라크, 시리아, 레바논, 알제리, 튀니지, 카타르, 쿠웨이트, 바레인, 아랍에미리트, 오만, 예멘, 모로코, 리비아, 팔레스타인

## 기술 스택

- **Backend**: Flask, Python 3.9+
- **Frontend**: HTML, CSS, JavaScript
- **API**: 네이버 뉴스 검색 API
- **데이터 분석**: 정규표현식, Counter를 활용한 빈도 분석

## 주요 특징

- **실시간 뉴스 수집**: 네이버 뉴스 API를 통한 최신 뉴스 자동 수집
- **정확한 기업명 추출**: 일반 단어, 조사기업, 기구 약어 등을 필터링하여 실제 기업명만 추출
- **실제 사회 이슈 추출**: 뉴스 제목을 요약하여 실제 발생한 사회 이슈로 표시
- **날짜 분산 수집**: 최근 1개월간의 뉴스를 날짜별로 골고루 수집
- **오만 국가 필터링**: "오만하다"와 같은 일반 단어와 구분하여 오만 국가 관련 뉴스만 수집

## 문제 해결

### API 키 오류

```
에러: 네이버 API 인증 정보가 없습니다.
```

**해결 방법:**
1. `.env` 파일이 프로젝트 루트에 있는지 확인
2. `.env` 파일에 `NAVER_CLIENT_ID`와 `NAVER_CLIENT_SECRET`이 올바르게 설정되었는지 확인
3. 네이버 개발자 센터에서 API 키가 정상적으로 발급되었는지 확인

### 포트 충돌

```
에러: Address already in use
```

**해결 방법:**
```bash
# 포트 5000을 사용하는 프로세스 종료
# Mac/Linux
lsof -ti:5000 | xargs kill

# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### 패키지 설치 오류

**해결 방법:**
```bash
# pip 업그레이드
pip install --upgrade pip

# 가상환경 재생성
python -m venv venv --clear
source venv/bin/activate  # 또는 venv\Scripts\activate (Windows)
pip install -r requirements.txt
```

## 라이선스

이 프로젝트는 교육 및 연구 목적으로 제작되었습니다.

## 기여

버그 리포트나 기능 제안은 이슈로 등록해주세요.
