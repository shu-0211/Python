# !pip install -U ultralytics
# # [1] YOLO 사전모델 추론1
# # 0) 코랩에서 첨부파일 받기
# from google.colab import files
# upload = files.upload()
# img = list(upload.keys())[0]

# # 1) 사전학습 모델 가져오기
# from ultralytics import YOLO
# model = YOLO('yolo26m.pt')  # model = YOLO('버전')  # 공식홈페이지 참고

# # 2) 사전학습 모델 추론
# # result = model.predict(source = 이미지/동연상, conf = 임계값 )
# results = model.predict(source = img, conf = 0.5 )
# print(results)
# # names : 추론 가능한 클래스 목록
# # save_dir : '/content/runs/detect/predict'   추론결과 기본폴더

# # 3) 추론 결과 확인
# result = results[0]  # boxes
# print( len( result.boxes ) )
# for box in result.boxes :
#   label = result.names[ int(box.cls[0]) ]    # box.cls[0] 현재 박스의 가장 높은
#   conf = float(box.conf[0])     # 현재 박스의 가장 높은 확률/신뢰도
#   print( label , conf )

# # 4) 추론 결과 박스 이미지 저장
# results[0].save('result1.jpg')      # results[0].save
# # [2] YOLO 사전모델 추론2
# from google.colab import files
# upload = files.upload()
# img = list(upload.keys())[0]

# # 1) 사전학습 모델 가져오기
# from ultralytics import YOLO
# model = YOLO('yolo26m-pose.pt')  # model = YOLO('버전')  # 공식홈페이지 참고

# # 2) 사전학습 모델 추론
# # result = model.predict(source = 이미지/동연상, conf = 임계값 )
# results = model.predict( source=img, conf = 0.5 )
# # print( results )    # keypoints 관절픽셀

# # 3) 추론 결과 확인
# result = results[0]
# print( len( result.keypoints ) )  #
# for idx, kpts in enumerate( result.keypoints.xy ) :
#   kpts_int = kpts.int().tolist()
#   print( idx , '번째 사람 관절 ')
#   print( '코좌표:' , kpts[0] )  # 0~16 까지 관절 번호

# # 4) 추론 결과박스 이미지 저장
# results[0].save('results2.jpg')
# ＃[3] YOLO 사전모델 추론3 : 동영상
# # 동영상 분석이란? 동영상내 프레임 추출하여 프레임(이미지) 분석
# from google.colab import files
# upload = files.upload()
# video = list( upload.keys())[0]
# # 1) 사전학습 모델 가져오기
# from ultralytics import YOLO
# model = YOLO('yolo26m.pt')# model = YOLO( '버전' ) # 공식홈페이지 참고
# # 2) OpenCV 활용한 초당프레임 FPS
# import cv2
# cap = cv2.VideoCapture( video ) # 동영상 캡처 객체
# fps = round( cap.get( cv2.CAP_PROP_FPS ) ) # 초당 프레임 수 # 1초당 이미지 개수 뜻
# print( fps )
# cap.release()   # 캡처 객체 안전하게 닫기

# # 3) 추론하기
# results =  model.predict(
#     source=video , conf = 0.5 ,
#     vid_stride = fps ,      # 동영상 프레임 간격으로 건너뛰기 읽을지 결정하는 정수
#     save = True , # 추론한 동영상 저장
#     stream = True # 한번에 추론이 아닌 스트림(한 프레임) 단위로 추론
# )
# print(results)

# # 4) 결과
# for idx, result in enumerate( results ) : # 동영상은 여러개 이미지 이므로
#     print( idx+1 , "초의 탐지수 : " , len( result.boxes ) )
#     for box in result.boxes :
#         label = result.names[ int(box.cls[0] ) ]
#         conf = float( box.conf[0] )
#         coords = box.xyxy[0].int().tolist()
#         print( label , conf , coords )
# # 동영상 파일은 왼쪽 폴더에 runs - detect -> predict -> avi

# [4] YOLO 사전모델 전이학습
# # 0) 디바이스
# import torch
# device = 'cuda' if torch.cuda.is_available() else 'cpu'
# print(device)
# # 1) 사전학습 모델 , 대략 80여종 추론 가능
# from ultralytics import YOLO
# model = YOLO('yolo26m.pt')

# # 2) 추가적인 데이터셋 : https://docs.ultralytics.com/datasets/detect 또는 AI 허브 등등 조사 필요
# # /content/runs/detect/train/weights/best.pt 여기에 가중치 저장됨.
# dataset_yaml = 'construction-ppe.yaml'   # 건설형장 12가지 클래스

# # 3) 전이학습
# results = model.train(
#     data = dataset_yaml ,   # 모델에 추가할 데이터셋 대입
#     epochs = 5 ,            # 모델 학습 수
#     batch = 16 ,            # 처리할 데이터 이미지 수 단위
#     imgsz = 640 ,           # 학습할 이미지의 해상도
#     device = device ,       # GPU 또는 CPU
#     optimizer = 'AdamW' ,    # 옵티마이저
#     lrf = 0.001 ,            # 학습률
#     patience = 10 ,         # 조기종료 ( 성능이 개선되지 않을때 최대수 )  # 대규모 필수
# )
# [5] YOLO 사전모델 전이학습( 저장한 가중치로 추론 )
# import torch
# device = 'cuda' if torch.cuda.is_available() else 'cpu'
# # 0) 코랩에서 첨부파일 받기
# from google.colab import files
# upload = files.upload()
# img = list( upload.keys() )[0]

# # 1) 전이학습한 모델의 가중치 불러오기
# from ultralytics import YOLO
# model = YOLO('/content/best.pt')

# # 2) 전이학습한 모델로 추론
# helmet_id = [id for id, name in model.names.items() if name == 'helmet'][0]


# results = model.predict( source = img , conf = 0.5 , device = device , imgsz= 640 , classes=[helmet_id]  )
# print( results)

# # 3)
# results[0].save( 'result3.jpg')
# import torch
# device = 'cuda' if torch.cuda.is_available() else 'cpu'
# # 0) 코랩에서 첨부파일 받기
# from google.colab import files
# upload = files.upload()
# img = list( upload.keys() )[0]

# # 1) 전이학습한 모델의 가중치 불러오기
# from ultralytics import YOLO
# model = YOLO('/content/best.pt')

# # 2) 전이학습한 모델로 추론
# helmet_id = [id for id, name in model.names.items() if name == 'helmet'][0]


# results = model.predict( source = img , conf = 0.5 , device = device , imgsz= 640 , classes=[helmet_id]  )
# print( results)

# # 3)
# results[0].save( 'result3.jpg')
# # 1) 전이학습 모델 가중치 가져오기
# model = YOLO('best.pt')

# # 2) ONNX 타입으로 모델 내보내기
# model.export (
#     format = 'onnx' , #변환할 모델 포멧(ONNX)
#     imgsz = 640 , opset = 17 , device = 'cpu'
# )