import uvicorn
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
import cv2
import numpy as np
import pyembroidery
import os

app = FastAPI()

@app.get("/")
async def index():
    return HTMLResponse("<html><body style='background:#111;color:white;text-align:center;padding-top:100px;font-family:sans-serif;'><h1>AI Embroidery System (Cloud v1)</h1><input type='file' id='f'><br><br><button onclick='go()' style='padding:10px 40px;background:#0984e3;color:white;border:none;border-radius:10px;cursor:pointer;'>START CONVERT</button><script>async function go(){let f=document.getElementById('f').files;if(!f)return;let d=new FormData();d.append('file',f[0]);let r=await fetch('/do',{method:'POST',body:d});if(r.ok){let b=await r.blob();let u=URL.createObjectURL(b);let a=document.createElement('a');a.href=u;a.download='stitch.dst';a.click();}}</script></body></html>")

@app.post("/do")
async def do(file: UploadFile = File(...)):
    img = cv2.imdecode(np.frombuffer(await file.read(), np.uint8), cv2.IMREAD_COLOR)
    img = cv2.resize(img, (80, 80))
    p = pyembroidery.EmbPattern()
    for y in range(img.shape[0]):
        row = range(img.shape[1]) if y % 2 == 0 else range(img.shape[1]-1, -1, -1)
        for x in row:
            if np.mean(img[y,x]) < 200:
                p.add_stitch_absolute(pyembroidery.STITCH, x*10, y*10)
    p.add_command(pyembroidery.END)
    p.write("out.dst")
    return FileResponse("out.dst")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
