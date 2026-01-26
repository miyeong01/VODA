from fastapi import FastAPI
from app.api import rtc_router, openvidu_router

app = FastAPI(title="VODA AI RTC Server")

app.include_router(rtc_router.router, prefix="/rtc", tags=["WebRTC"])
app.include_router(openvidu_router.router, prefix="/openvidu", tags=["OpenVidu"])


@app.get("/")
async def root():
    return {"message": "VODA AI RTC Server is running"}

# 테스트용 로컬 실행 코드
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)