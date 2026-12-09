# 0) 공통 모델 
import onnxruntime as ort 
import numpy as np
session = ort.InferenceSession( "model.onnx")
from transformers import AutoTokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter
tokenizer =  AutoTokenizer.from_pretrained('jhgan/ko-sroberta-multitask') 
splitter = RecursiveCharacterTextSplitter(chunk_size=150 , chunk_overlap=25, separators=['\n\n','\n','.',' ',''])

# 0-1) 토큰나이즈/임베딩/평균풀링
def get_embedding( chunks ) :
    encoded = tokenizer( chunks , padding=True , truncation=True , max_length=128, return_tensors='np' )
    onnx_inputs = {   'input_ids' : encoded['input_ids'].astype( np.int64 ), 'attention_mask': encoded['attention_mask'].astype( np.int64 ) }
    embedding = session.run( None , onnx_inputs )[0]  
    mask_expanded = np.expand_dims( onnx_inputs['attention_mask'] , axis = -1 ).astype( np.float32 )
    sum_embeded = np.sum( embedding * mask_expanded,axis=1)
    sum_mask = np.clip( np.sum( mask_expanded, axis=1 )  , a_min=1e-9 , a_max=None )
    chunk_vectors = sum_embeded / sum_mask 
    return chunk_vectors # 벡터값 반환한다. 

# 0-2) 벡터 DB 연동 , pip install psycopg2-binary pgvector
import psycopg2
from pgvector.psycopg2 import register_vector
DB_CONFIG = { }#DB관련 설정 }

# 3) LLM API 호출하여 RAG 
# 제미나이 모델 API 설치, pip install langchain_google_genai 
from langchain_google_genai import ChatGoogleGenerativeAI
# 3-1) 키 발급( 강의자료 참고 )
GEMINI_API_KEY = ""
# 3-2) 모델 설정
LLM = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    google_api_key = GEMINI_API_KEY, 
    temperature=0.0 # 창의성 억제 0으로 하여금 내부 자료만 참고  
)
# 3-3) RAG 서비스 
def rag_gemini( contents ) : 
    results = search_chunks( contents ) # 1. LLM 참고할 유사한 청크 찾기 
    # 2. 청크자료 정리 - 유사도,원문,출처 포함하면 좋다. 
    content_text = ""
    for r in results :
        content_text += f'-[청크 {r['청크번호']} 유사도:{r['유사도']} 원문:{r['원문']} ] \n'
    # 3. 프롬프트 작성
    prompt_text = f""" 아래 [참고 문서] 만을 근거로 사용자의 [질문] 에 정확하게 답변한다.
    참고 문서에 없는 내용은 추측하지 말고 '제공된 문서에서 관련 정보를 찾을 수 없습니다'라고 답변한다.
    [참고 문서] {content_text}
    [질문] { contents }"""
    # 4. LLM 실행 ,  
    response  = LLM.invoke( prompt_text )   # LLM 실행 , response = LLM.invoke( 프롬프트 )  
    answer = response.content[0]['text']               # LLM 답변 , response.content[0]['text']
    return {'질문' : contents , '답변':answer , '참고문서' : results }






# 2) 유사도 조회 
def search_chunks( contents ) :
    # 0) 질문은 하나라서 2차원리스트 전달하고 1개만 받는다.
    vector = get_embedding( [contents] )[0] 
    # 1. DB 연동 <--> conn
    conn = psycopg2.connect( **DB_CONFIG )
    register_vector(conn)
    # 2. SQL 조작 <--> Prepared 
    with conn.cursor() as cur :
        # cur.execute( SQL , (값) )
        # 기존임베딩 <=> 비교임베딩 , 유사도 기호 ,  1:높음. 0:낮음.
        cur.execute(
            """ select chunk_no, content, 1 - ( embedding <=> %s )
             from rag_chunks order by embedding <=> %s limit 3
            """, ( vector , vector )  )
    # 3. SQL 결과 <--> ResultSet 
        rows = cur.fetchall() 
    conn.close()
    # 4. 반환 # 조회된 레코드들을 리스트내포 로 딕서너리 리스트 
    # row[0] : 현재 반복중인 레코드들의 첫번째 열 , row[1] = 두번째 열 , :row[2] = 세번째 열 
    return [ {  '청크번호':row[0], '원문':row[1],
            '유사도':row[2]  } for row in rows  ]

# 1) 원문 -> 벡터 저장 서비스 
def ingest_doc( content ) :
    chunks = splitter.split_text( content ) # 1. 청킹 
    vectors = get_embedding( chunks ) # 2. 토큰나이즈/임베딩/평균풀링
    # 3. 벡터 DB 연동
    conn = psycopg2.connect( **DB_CONFIG )  
    register_vector( conn )
    # 4. SQL 작성 
    # # DAO: 연결Conn -> 조작Prepared -> 결과ResultSet 
    # # py: 연결Conn -> 조작cursor
    with conn.cursor() as cur : 
        # cur.executemany( SQL , [ (값,값),(값,값)] ) # execute( SQL, ( 값 ) )
        cur.executemany( "insert into rag_chunks(chunk_no,content,embedding)values( %s, %s, %s )",
                        [ (i+1, chunks[i] , vectors[i]) for i in range( len(chunks ))] )
    conn.commit() # SQL 실행 완료 
    # 5. 벡터 DB 연결 종료 
    conn.close()
    return { "저장건수" : len(chunks) }


# 4) 파이프 라인 만들기 
# 프롬프트 -> LLM -> 파싱 
# pip install langchain core
# 4-1) 프롬프트 : 시스템과 질문 구분하는 템플릿 지원
from langchain_core.prompts import ChatPromptTemplate
# ChatPromptTemplate.from messages([('system','AI해야할것') , ('human' , '질문' ) ] )
rag_prompt = ChatPromptTemplate.from_messages([
    ("system","아래 참고 문서 만을 근거로 사용자의 [질문]에 정확하게 답변한다. 참고문서에 없는 내용은 추축하지 말고 '제공된 문서에서 관련정보를 찾을 수 없습니다. 라고 답변한다. [참고 문서]{content_text}" ),
    ('human',"{contents}")
])

# 4-2 체인 순서 정하기 , 프롬프트 -> LLM -> 파싱(StrOutputparser) 
from langchain_core.output_parsers import StrOutputParser
lang_chain = rag_prompt | LLM | StrOutputParser()

# 4) 
def rag_chain(contents):
    results = search_chunks( contents ) # 1. LLM 참고할 유사한 청크 찾기 
        # 2. 청크자료 정리 - 유사도,원문,출처 포함하면 좋다. 
    content_text = ""
    for r in results :
        content_text += f'-[청크 {r['청크번호']} 유사도:{r['유사도']} 원문:{r['원문']} ] \n'
    # 3. 3-3) 4와 다르게 체인사용
    answer = rag_chain.invoke( {'content_text' : content_text , 'contents' : contents } )
    # 4. 결과
    return {'질문' : contents , '답변':answer , '참고문서' : results }