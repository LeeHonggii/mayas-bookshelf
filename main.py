from fastapi import FastAPI, Request, Form, UploadFile, File ,BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from model import bot, translate_to_korean, translate_to_english
import openai
from fastapi.responses import JSONResponse
from summarizer import summarize_text
from image_generator import generate_image
from image import generate_image_with_dalle
from datetime import datetime
import os
import aiofiles
import sqlite3

import io
import aiohttp
import asyncio
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
import uuid
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

# SQLite 데이터베이스 파일 경로
DATABASE_URL = os.getenv("DATABASE_URL", "./db/chroma.db")

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# SQLite 데이터베이스 연결 함수
def get_db_connection():
    conn = sqlite3.connect(DATABASE_URL, timeout=20)  # Set timeout to 20 seconds
    conn.row_factory = sqlite3.Row
    return conn


def clean_story(raw_story):
    # '---' 이전의 불필요한 내용을 제거합니다.
    if '---' in raw_story:
        raw_story = raw_story.split('---', 1)[1].strip()

    # '---'을 드려쓰기(문단 구분)로 교체합니다.
    cleaned_story = raw_story.split('---', 1)[-1].strip()  # 마지막 부분만 사용
    return cleaned_story.replace('---', '\n\n')  # 드려쓰기 적용


def generate_story(story_input):
    # 사용자의 입력이 간단한 경우 GPT-4를 사용
    if len(story_input) < 20:
        response = client.chat.completions.create(
            model="gpt-4-1106-preview",
            messages=[
                {"role": "system",
                 "content": "You are a novel-writing assistant in Korean. Continue the fantasy story based on the user's input without adding any personal comments or questions."},
                {"role": "user", "content": story_input}
            ]
        )
        story = response.choices[0].message.content
    else:
        translated_query_to_english = translate_to_english(story_input)
        story_snippet = bot(translated_query_to_english)
        story = translate_to_korean(story_snippet)

    # 생성된 스토리를 정제합니다.
    cleaned_story = clean_story(story)
    return {"story": cleaned_story}

app = FastAPI()



# "D:\book\static" 디렉토리를 "/static" 경로에 마운트
#app.mount("/static", StaticFiles(directory="D:\\book\\static"), name="static")
# Static 파일들을 서빙할 경로를 "D:\final\static"으로 설정
app.mount("/static", StaticFiles(directory="./static"), name="static")
app.mount("/images", StaticFiles(directory="./image"), name="images")

templates_directory = "./templates"
templates = Jinja2Templates(directory=templates_directory)


@app.get("/create-novel")
async def create_novel(request: Request):
    return templates.TemplateResponse("create_novel.html", {"request": request})

@app.post("/create-novel")
async def create_story_endpoint(story_input: str = Form(...)):
    result = generate_story(story_input)  # 'story_inputs.query' 대신 'story_input' 사용
    return JSONResponse(content=result)

@app.get("/summarize-novel")
async def get_summarize_novel(request: Request):
    return templates.TemplateResponse("summarize_novel.html", {"request": request})

@app.post("/summarize-novel")
async def post_summarize_novel(request: Request, novel_text: str = Form(...)):
    summary = summarize_text(novel_text)
    return {"summary": summary}
@app.get("/create-illustration")
async def get_create_illustration(request: Request):
    return templates.TemplateResponse("create_illustration.html", {"request": request})

@app.post("/create-illustration")
async def post_create_illustration(prompt: str = Form(...)):
    image_url = await generate_image(prompt)  # 비동기 함수로 변경
    return JSONResponse({"image_url": image_url})

@app.post("/create-illustration-dalle")
async def post_create_illustration_dalle(prompt: str = Form(...)):
    image_url = generate_image_with_dalle(prompt)
    return JSONResponse({"image_url": image_url})
@app.get("/save-novel-page")
async def save_novel_page(request: Request, image: str = None, content: str = None):
    return templates.TemplateResponse("save-novel-page.html", {"request": request, "image": image, "content": content})

@app.post("/save-novel")
async def save_novel(request: Request, title: str = Form(...), content: str = Form(...), image: UploadFile = File(None), imageUrl: str = Form(None)):
    # 로컬에 이미지 저장하기 위한 경로 설정
    image_path = None

    if imageUrl and imageUrl != 'none':
        if imageUrl.startswith('http'):
            image_filename = os.path.basename(imageUrl.split('?')[0])
            # 상대 경로로 변경
            image_path = f"./image/{image_filename}"
            # 이미지 데이터 다운로드 및 저장
            async with aiohttp.ClientSession() as session:
                async with session.get(imageUrl) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        async with aiofiles.open(image_path, "wb") as img_file:
                            await img_file.write(image_data)
        else:
            image_path = imageUrl

    elif image:
        image_filename = image.filename
        # 상대 경로로 변경
        image_path = f"./image/{image_filename}"
        image_data = await image.read()
        async with aiofiles.open(image_path, "wb") as img_file:
            await img_file.write(image_data)

    elif imageUrl == 'none':
        # 상대 경로로 변경
        image_path = "./image/이미지없음.png"

    # 데이터베이스에 저장
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO book (title, content, illustration_image)
        VALUES (?, ?, ?)
    ''', (title, content, image_path))
    conn.commit()
    conn.close()

    return JSONResponse({"message": "Novel and illustration saved successfully"})



@app.get("/novel/{novel_id}")
async def get_novel(request: Request, novel_id: int):
    # 데이터베이스에서 소설 정보를 가져옵니다.
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT title, content FROM book WHERE id = ?', (novel_id,))
    novel_info = cursor.fetchone()
    conn.close()

    if novel_info:
        title, content = novel_info
        return templates.TemplateResponse("novel.html", {"request": request, "title": title, "content": content})
    else:
        return JSONResponse(content={"message": "Novel not found"}, status_code=404)



@app.get("/")
async def read_index(request: Request, page: int = 1):
    novels_per_page = 3
    conn = get_db_connection()
    cursor = conn.cursor()

    # 총 소설 수를 구합니다.
    total_novels = cursor.execute('SELECT COUNT(*) FROM book').fetchone()[0]
    total_pages = (total_novels + novels_per_page - 1) // novels_per_page

    # 첫 페이지의 소설을 가져옵니다.
    offset = (page - 1) * novels_per_page
    novels = cursor.execute('SELECT * FROM book ORDER BY id LIMIT ? OFFSET ?', (novels_per_page, offset)).fetchall()
    conn.close()

    # 템플릿에 필요한 변수들을 전달합니다.
    return templates.TemplateResponse("index.html", {
        "request": request,
        "novels": novels,
        "current_page": page,
        "total_pages": total_pages
    })


@app.get("/novels/")
async def read_novels(request: Request, page: int = 1):
    novels_per_page = 3
    conn = get_db_connection()
    cursor = conn.cursor()

    # 총 소설 수를 구합니다.
    total_novels = cursor.execute('SELECT COUNT(*) FROM book').fetchone()[0]
    total_pages = (total_novels + novels_per_page - 1) // novels_per_page

    # 페이지 번호가 범위를 벗어나지 않게 합니다.
    page = max(1, min(page, total_pages))
    offset = (page - 1) * novels_per_page
    novels = cursor.execute('SELECT * FROM book ORDER BY id LIMIT ? OFFSET ?', (novels_per_page, offset)).fetchall()
    conn.close()

    return templates.TemplateResponse("index.html", {
        "request": request,
        "novels": novels,
        "current_page": page,
        "total_pages": total_pages
    })


# 요청을 위한 Pydantic 모델 정의
class StoryRequest(BaseModel):
    query: str

class ImageRequest(BaseModel):
    query2: str

def create_new_story_id():
    # UUID를 사용하여 고유한 스토리 ID를 생성합니다.
    return str(uuid.uuid4())

def save_story_to_database(story_id, story_content):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()

    # 'book' 테이블에 스토리를 저장합니다. 여기서 story_id는 user_id 필드에 저장됩니다.
    cursor.execute("""
        INSERT INTO book (title, content, user_id, illustration_image, created_at, category)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ("Story Title", story_content, story_id, "Illustration Path", datetime.now(), "Category"))
    conn.commit()
    conn.close()
MAX_TOKENS = 512  # 모델이 처리할 수 있는 최대 토큰 수

def truncate_text(text, max_tokens):
    # 텍스트를 토큰으로 분할
    tokens = text.split()
    # 최대 토큰 수를 초과하지 않도록 텍스트를 자릅니다.
    return ' '.join(tokens[:max_tokens])
async def async_bot(query, story_id):
    # 여기에서 story_id는 생성된 스토리를 식별하는 고유 ID입니다.

    # 쿼리를 최대 토큰 수에 맞게 자릅니다.
    truncated_query = truncate_text(query, MAX_TOKENS)

    # 한글 쿼리를 영어로 번역
    translated_query_to_english = translate_to_english(truncated_query)

    # 영어 쿼리로 스토리 생성
    story_snippet = bot(translated_query_to_english)

    # 생성된 스토리를 한글로 번역
    translated_story_snippet = translate_to_korean(story_snippet)

    # 생성된 스토리를 데이터베이스에 저장합니다.
    save_story_to_database(story_id, translated_story_snippet)


@app.post("/generate_story/")
async def generate_story_endpoint(request: StoryRequest, background_tasks: BackgroundTasks):
    story_input = request.query

    if len(story_input) < 20:    story_input = request.query
    if len(story_input) < 20:
        # 20자 미만의 입력에 대한 처리
        response = client.chat.completions.create(
            model="gpt-4-1106-preview",
            messages=[
                {"role": "system",
                 "content": "You are a novel-writing assistant in Korean. Continue the fantasy story based on the user's input without adding any personal comments or questions."},
                {"role": "user", "content": story_input}
            ]
        )
        story = response.choices[0].message.content
        cleaned_story = clean_story(story)
        return {"story": cleaned_story}
    else:
        # 20자 이상의 입력에 대한 비동기 처리
        story_id = create_new_story_id()  # 새 스토리 ID를 생성합니다.
        background_tasks.add_task(async_bot, story_input, story_id)
        return {"message": "Story generation in progress. Please check back later for the result.",
                "story_id": story_id}

# 스토리 검색 엔드포인트
@app.get("/get_story/{story_id}")
async def get_story(story_id: str):
    story = fetch_story_from_database(story_id)
    if story:
        return {"story": story}
    else:
        return {"message": "Story not found or still being generated", "story_id": story_id}

# 데이터베이스에서 스토리를 검색하는 함수
def fetch_story_from_database(story_id):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()

    # 'book' 테이블에서 user_id에 해당하는 content를 검색합니다.
    cursor.execute("SELECT content FROM book WHERE user_id = ?", (story_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0]
    else:
        return None

# 이미지 URL에서 바이너리 데이터를 가져오는 비동기 함수
async def fetch_image_data(image_url):
    async with aiohttp.ClientSession() as session:
        async with session.get(image_url) as response:
            if response.status == 200:
                return await response.read()

# 이미지 생성 엔드포인트
@app.post("/generate_image2/")
async def generate_image_endpoint(request: ImageRequest):
    prompt = request.query2
    image_url = await generate_image(prompt)  # 이 부분은 실제 이미지 URL을 반환하는 로직으로 구현되어야 합니다.
    image_data = await fetch_image_data(image_url)
    return StreamingResponse(io.BytesIO(image_data), media_type="image/jpeg")

# DALL-E 이미지 생성 엔드포인트
@app.post("/generate_image_dalle2/")
async def generate_image_dalle_endpoint(request: ImageRequest):
    prompt = request.query2
    image_url = generate_image_with_dalle(prompt)  # 이 부분은 실제 DALL-E 이미지 URL을 반환하는 로직으로 구현되어야 합니다.
    image_data = await fetch_image_data(image_url)
    return StreamingResponse(io.BytesIO(image_data), media_type="image/jpeg")

@app.post("/generate_image2/")
async def generate_image_endpoint(request: ImageRequest):
    prompt = request.query2
    # 이미지 생성 함수 호출
    image_data = await generate_image(prompt)  # generate_image 함수가 바이너리 데이터를 반환하도록 수정
    return StreamingResponse(io.BytesIO(image_data), media_type="image/jpeg")

@app.post("/generate_image_dalle3/")
async def generate_image_dalle_endpoint(request: ImageRequest):
    prompt = request.query2
    # DALL-E 이미지 생성 함수 호출
    image_data = generate_image_with_dalle(prompt)  # generate_image_with_dalle 함수가 바이너리 데이터를 반환하도록 수정
    return StreamingResponse(io.BytesIO(image_data), media_type="image/jpeg")

