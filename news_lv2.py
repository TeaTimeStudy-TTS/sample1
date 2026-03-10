# 1. 모듈 가져오기
import urllib.request
import json
import pandas as pd
import re
import pymysql
from sqlalchemy import create_engine
import html
from dotenv import load_dotenv 
import os

# 2. 환경변수 로드 -> .env 생성, dotenv로 불러온다 전략수립
load_dotenv()
NAVER_URL = os.getenv('NAVER_URL')
NAVER_CLIENT_ID = os.getenv('NAVER_CLIENT_ID')
NAVER_CLIENT_SECRET = os.getenv('NAVER_CLIENT_SECRET')
PROTOCAL = os.getenv('PROTOCAL')
USER = os.getenv('USER')
PW = os.getenv('PW')
HOST = os.getenv('HOST')
PORT = os.getenv('PORT') # 정수타입이 맞지만 연결문자열에서는 관계없음 처리x
DB_NAME = os.getenv('DB_NAME')
TABLE_NAME = os.getenv('TABLE_NAME')

def get_naver_url( keyword : str ) -> str:
  return f'{NAVER_URL}?query={urllib.parse.quote(keyword)}'

# 3. Extract
def get_news(keyword:str) -> list:
  req = urllib.request.Request( get_naver_url(keyword) )

  req.add_header('X-Naver-Client-Id', NAVER_CLIENT_ID)
  req.add_header('X-Naver-Client-Secret', NAVER_CLIENT_SECRET)
  res = urllib.request.urlopen( req )
  res_code = res.getcode()
  if res_code == 200:
  # 정상 처리(통신 성공)
    return json.load(res)['items'] # 통신성공
  else:
    print('통신 실패')
    return []

news = get_news('오픈 클로드')

# 4. Transform 
pattern = re.compile("<[a-z0-9]+>|</[a-z0-9]+>", re.IGNORECASE) # 대소문자 모두해당
def data_clean(src : str) -> str:
  '''
    - 결측치, 이상치 처리
    - 노이즈 처리 (제거 or 대체)
    - ...
  '''
  # 1. &quot; 등 표현 대체(원래 문자로)
  src = html.unescape(src)
  # 2. 정규식을 통해서 html 태그 제거
  src = pattern.sub('', src) # HTML 태그가 발견되면 ''로 대체
  # 3. 좌우 공백 제거
  return src.strip()

# 필요한 데이터만 추출/정제 -> 전처리함
today_news = [
  {
    # 실제값으로 채우기 -> 실습
    'title': data_clean(item['title']),
   'description': data_clean(item['description']),
   'pubDate':data_clean(item['pubDate'])
  }
  for item in news
]

# 5. Load
df = pd.DataFrame.from_dict(today_news)
db_url = f'{PROTOCAL}://{USER}:{PW}@{HOST}:{PORT}/{DB_NAME}'

# 엔진생성
engine = create_engine(db_url)

# 실제 접속
conn = engine.connect()

# 데이터 적재
# 테이블명, 연결정보, 기존데이터가존재하면 추가, 인덱스데이터 제거
df.to_sql(name=TABLE_NAME, con=conn, if_exists='append', index=False )

# 연결종료(접속 해제, 커넥션 반납)
conn.close()