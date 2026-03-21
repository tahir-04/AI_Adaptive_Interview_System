from fastapi import FastAPI
from routes import resume
from fastapi.middleware.cors import CORSMiddleware
from routes import interview
from routes import interview_flow

app = FastAPI()

app.include_router(interview.router)

app.include_router(interview_flow.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resume.router)

@app.get("/")
def home():
    return {"message": "Backend running"}