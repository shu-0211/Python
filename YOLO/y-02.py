

# !pip install -q langchain-text-splitters transformers


# sample_sentences = [
#     '1. 클라우드 서버 비용을 절감하기 위해 야간 유휴 시간대에는 오토스케일링 최소 인스턴스 수를 1대로 축소 운영한다.',
#     '2. 해외 직구 결제 시 원화 결제(DCC)를 차단하고 현지 통화로 결제해야 이중 환전 수수료 약 3~8%를 아낄 수 있다.',
#     '3. 신선식품 새벽 배송 물류센터는 상품 입출고 전 과정에서 냉장 0~5도, 냉동 영하 18도 이하의 콜드체인을 유지한다.',
#     '4. 건강검진 공복 혈당 수치가 126mg/dL 이상으로 2회 이상 측정될 경우 당뇨병 정밀 진단을 위한 내분비내과 진료가 권장된다.',
#     '5. 전기차 리튬인산철(LFP) 배터리는 삼원계(NCM) 배터리에 비해 에너지 밀도는 낮지만 열안정성이 높고 제조 원가가 저렴하다.',
# ]

# # 0) 청킹할 문자들을 하나의 문장으로 만들기
# document = '\n'.join(sample_sentences)
# print(document)

# # 1) 청킹라이브러리 가져오기 
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# # 2) 청킹 객체 생성/설정
# splitter = RecursiveCharacterTextSplitter ( 
#     # 하나의 청크가 가질 수 있는 최대 글자수 # 너무크면 노이즈 , # 너무 작으면 문맥 유실
#     chunk_size = 150 , 
#     # 인접한 앞뒤 청크 간 겹치게 되는 글자 수 # 주어/목적어 등 문맥이 단절 현상 방지 
#     chunk_overlap = 25 , 
#     # 분할 우선순위 : 문단 -> 줄바꿈 -> 어절 ' '  ->  글자
#     separators = [ '\n\n' , '\n' , '.' ,' ' , '']
# )

# # 3) 청킹 실행 
# chunk = splitter.split_text( document )

# # 4) 청킹 확인 
# for idx, c in enumerate(chunk) :
#   print( idx , " : " , len(c) , ' : ' ,c)

# # 0) !pip install -q transformers
# # 1) 허깅페이스내 특정 모델 가져오기 # https://huggingface.co/
# from transformers import AutoTokenizer
# model_name = "jhgan/ko-sroberta-multitask"    # 추후에 원하는 모델 조사해서 대입

# # 2) 토큰나이즈 객체 만들기
# tokenizer = AutoTokenizer.from_pretrained( model_name )

# # 3) 토크나이즈 설정
# encoded =  tokenizer(
#     chunk , #토큰화할 청크 리스트 배치 / 넣기
#     max_length = 128 , # 청크 최대길이 
#     padding = True ,    # 최대 길이 보다 작으면 0으로 채우기 # 길이 맞추기 
#     truncation = True ,   # 최대 길이 초과하면 자르기 /버림 
#     return_tensors = 'np'     # 토큰화 결과 넘파이( np vs pt토치) 배열로 반환하기 
# )

# # 4) 토큰나이즈 결과 확인 
# 청크1정수ID = encoded['input_ids'][0]
# print( 청크1정수ID )                                    # 첫번째 청크의 단어 정수ID
# print( encoded['attention_mask'][0] )                   # 첫번째 청크의 어텐션마스크
# print( tokenizer.convert_ids_to_tokens( 청크1정수ID ) ) # 정수ID -> 단어로 매칭
# # 정수ID 란? 학습된 단어들(단어 사전) 중에 해당 단어의 식별번호
# # 어텐션마스크 란? 일정한 길이 맞추기 위해 단어 존재하면 1 없으면 0
# # [PAD] : 단어가 없는 자리 뜻 , [CLS] 청크내 문장 시작 [SEP] 청크내 문장 끝
# # 예] 클라우드 단어는 11079 정수 id 갖는다.

# # 1) 임베딩 모델 가져오기 , 주의할점 : 토큰나이즈 모델과 동일 
# from transformers import AutoModel, AutoTokenizer
# model_name = 'jhgan/ko-sroberta-multitask' 
# tokenizer = AutoTokenizer.from_pretrained( model_name )
# model = AutoModel.from_pretrained(model_name)

# # 2) 임베딩모델은 파이토치 사용
# import torch
# model.eval() # 추론모드 활성화 # 파인튜닝 안함

# # 3) 토크나이즈
# encoded = tokenizer(
#     chunk,padding=True, truncation=True, max_length=128, 
#     return_tensors='pt' # 넘파이(np)가 아닌 pt(토치) 타입으로 결과 받기 
# )
# print( encoded )    # input_ids : 단어사전 ID # attention_mask : 단어존재 여부

# # 4) 토크나이즈 결과 임베딩하기 
# with torch.no_grad() :
#   # 파이썬에서는 리스트/딕셔너리 앞에 *(전개연산자)
#   model_output = model(**encoded)   # 순전파

# # 5) 결과 확인
# print( model_output.last_hidden_state.size())   # 768개  # 현재 사전학습 모델 토큰수 
# # torch.Size([3, 74, 768]) : 3[청킹수] , 74[청킹내 단어수]  768[임베딩차원]
# attention_mask = encoded['attention_mask']
# mask_expanded = attention_mask.unsqueeze( -1 ).expand( model_output.last_hidden_state.size() ).float()
# print( mask_expanded )


# print( '토큰 단위 출력 은닉 상태 : ' , model_output.last_hidden_state.size() )

# # ==================================================================================== #
# # 임베디에서 학습에 필요한 차원/빈칸 맞추기 == 패딩(0)
# # 패딩제거 
# token_embedd = model_output.last_hidden_state
# # torch.sum( 텐서배열 * 텐서배열 , dim = 컬럼번호  )
# sum_embeded = torch.sum( token_embedd * mask_expanded , dim = 1 )
# print( sum_embeded.shape) # torch.Size([3,768]) # 
 
# # 평균 풀링 , torch.clamp( max =  , min = ) 최소값 / 최대값 제외 
# # 임베딩된 실수값이 특정값보다 작으면 제거 ( 이상치 제거 , 오류 공백 등)
# # 1e-9 -> 0.000000001 , 1e-4 -> 0.0001
# sum_mask = torch.clamp( mask_expanded.sum( dim=1 ) , min=1e-9 )
# chunk_embedding = sum_embeded/sum_mask
# print( chunk_embedding )

# print( '벡터 출력: ' , chunk_embedding[0][ :5 ].numpy() )

# # 원문 -> 청킹( 여러개 문장으로 추출 ) -> 토크나이즈( 단어장 추출 / 패딩 )
# # -> 임베딩 -> 평균풀링( 유효단어추출/유효토큰수 ) -> [ 청크수 , (단어 이거 제거함)  , 벡터 ]
# # DB 저장


#=========================================

# [4] 임베딩 모델 ONNX 저장 ( 서빙 , 토치를 사용하지 않기위해 )

# !pip install -q onnx onnxscript

# # 0) 더미 데이터 토큰나이즈 / 설정 # 임의값으로 진행하고 onnx 테스트 위한 데이터
# dummy = tokenizer( '샘플문장' , return_tensors = 'pt')
# dyn = { 0 : 'batch' , 1 : 'seq' } # 배치 크기 # 시퀀스 / 단어수 길이 정의

# # 1) tokenizer 결과 input_is( 단어 ID = 임베딩 모델 학습시 단어가 아닌 ID 식별하여 빠르게 찾기 )
# # tokenizer 결과 attention_mask(단어 존재 여부) = 임베딩 모델 학습시 빠르게 가중치 계산
# torch.onnx.export(
#     model ,     # onnx 변환할 모델
#     ( dummy['input_ids'] , dummy['attention_mask'] ),
#     'model.onnx' ,   # 저장되는 경로 및 파일명
#     input_names = ['input_ids' , 'attention_mask'],
#     output_names = ['last_hidden_state'] ,                 # 사전모델 임베딩 모델이 최종으로
#     dynamic_axes = { 'input_ids' : dyn , 'attention_mask' : dyn , 'last_hidden_state' : dyn},
#     opset_version = 17                                   # onnx 버전
# )