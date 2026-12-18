from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Hello from the sample service"}


@app.get("/health")
def health():
    return {"status": "ok"}
