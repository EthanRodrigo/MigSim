from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .migsim import Migration

app = FastAPI(title="migsim API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

@app.get("/compare")
def compare(mem: float = 8192, bw: float = 1000, dirty: float = 80):
    m = Migration(mem_mib=mem, bw_mbps=bw, dirty_mibs=dirty)
    return {
        "inputs": {"mem_mib": mem, "bw_mbps": bw, "dirty_mibs": dirty},
        "results": m.compare(),
    }
