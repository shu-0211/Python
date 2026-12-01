import onnxruntime as ort
import uvicorn
from fastapi import FastAPI , UploadFile
from PIL import Image,ImageOps
import io
import numpy as np

app = FastAPI()
if __name__ == "__main__" :
    uvicorn.run('onnx:app' , host="127.0.0.1" , port= 8000 , reload= True)

session = ort.InferenceSession("./day27/best.onnx")
model_name = session.get_inputs()[0].name


@app.post("/onnx")
async def check( file : UploadFile ) :
    image_bytes = await file.read()

    img = Image.open( io.BytesIO(image_bytes)).convert("RGB")
    img = ImageOps.pad( img , (640,640) , color = (114,114,114))
    img = np.array( img , dtype = np.float32) / 255.0
    img = np.transpose( img , ( 2,0,1) ) 
    tensor = np.expand_dims( img , axis= 0 )

    preds = session.run( None , {model_name:tensor})[0][0]
    detections = []

    for row in preds : 
        score = float(row[4])
        class_id = int( row[5] )
        if score >= 0.6 and class_id == 0 :
            detections.append(score)
    
    return { "사진내 헬멧 수 반환" : len(detections)}