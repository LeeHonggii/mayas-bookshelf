# 마야의 책장 (Maya's Bookshelf)

AI 기반 소설 생성 및 삽화 제작 웹 애플리케이션

## 프로젝트 정보

- **개발 기간**: 2023.10.02 - 2023.11.30 (8주)
- **팀 구성**: 7명 (서버 2명, 기획 2명, AI 2명, 언리얼 1명)
- **개발 배경**: GPT-4 출시 직후, GPT의 한국어 소설 생성 품질이 충분하지 않았던 시기에 영어 소설 학습 모델과 GPT 번역을 결합한 하이브리드 방식 구현

## 주요 기능

### 1. AI 소설 생성
![Main](main.JPG)
- PlotBot-V2-13b로 영어 소설 생성 → GPT로 한글 번역 및 원하는 문체로 다듬기

### 2. 소설 요약
![Summarizer](summarizer.JPG)
- KoNLPy 형태소 분석 기반 LSA 요약

### 3. AI 삽화 생성
![Illustration](illustration.JPG)
- Stable Diffusion API / DALL-E 3 활용

### 4. 소설 저장 및 관리
- SQLite 기반 데이터 저장 및 페이지네이션

## 기술 스택

**Backend**
- FastAPI, Python 3.8+, SQLite

**AI/ML**
- LangChain, CTransformers
- PlotBot-V2-13b (GGUF 9GB) - 영어 소설 생성용 로컬 LLaMA 모델
- OpenAI GPT-3.5/4 - 영어→한글 번역 및 원하는 문체로 다듬기
- KoNLPy, Sumy - 한국어 NLP 및 요약
- Stable Diffusion API, DALL-E 3 - 이미지 생성

**Frontend**
- Jinja2 Templates, Bootstrap 5, JavaScript

## 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env.example`을 `.env`로 복사 후 API 키 설정:

```env
OPENAI_API_KEY=your_openai_api_key_here
STABLEDIFFUSION_API_KEY=your_stablediffusion_api_key_here
DATABASE_URL=./db/chroma.db
```

### 3. 데이터베이스 초기화

```bash
python db.py
```

### 4. 서버 실행

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

접속: http://localhost:8000

## 프로젝트 구조

```
├── main.py                   # FastAPI 메인 애플리케이션
├── model.py                  # PlotBot 모델 및 GPT 번역
├── summarizer.py             # 텍스트 요약
├── image_generator.py        # Stable Diffusion 이미지 생성
├── image.py                  # DALL-E 이미지 생성
├── db.py                     # 데이터베이스 설정
├── templates/                # HTML 템플릿
├── static/                   # 정적 파일
├── model/                    # PlotBot-V2-13b_Q5_K_M.gguf (9GB)
├── db/                       # SQLite 데이터베이스
└── image/                    # 생성된 이미지 저장
```

## 하이브리드 AI 구조

```
사용자 입력 (한글 프롬프트)
         ↓
   한→영 번역 (GPT)
         ↓
PlotBot 영어 소설 생성
         ↓
   영→한 번역 (GPT)
         ↓
원하는 문체로 다듬기 (GPT)
         ↓
        완료
```

## 개발 배경

2023년 중반, GPT-4가 막 출시된 시점으로 한국어 소설 생성 품질이 제한적이었습니다. 이에 영어 소설 데이터로 학습된 PlotBot 모델로 영어 소설을 생성하고, GPT를 번역 및 문체 다듬기 용도로만 활용하는 방식을 채택했습니다. RAG 개념이 대중화되기 이전 시기의 프로젝트입니다.

## 문제 해결

**KoNLPy 설치 오류 (Windows)**
- Java JDK 11 이상 필요
- `pip install JPype1` 수동 설치

**모델 로딩 시간**
- PlotBot 모델(9GB) 초기 로딩 시간 소요
- 짧은 프롬프트만 사용 시 모델 파일 없이도 가능

## 라이선스

MIT License
