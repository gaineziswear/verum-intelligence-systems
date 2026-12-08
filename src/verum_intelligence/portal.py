from __future__ import annotations
import json, os, secrets, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

class PortalRepository:
    """SQLite-backed public trends, publication approvals and Telegram delivery ledger."""
    def __init__(self, path: Path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True); self.init()
    def db(self):
        c=sqlite3.connect(self.path); c.row_factory=sqlite3.Row; return c
    def init(self):
        with self.db() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS trends(id TEXT PRIMARY KEY,title TEXT NOT NULL,domain TEXT NOT NULL,summary TEXT NOT NULL,score REAL NOT NULL,source_urls TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL)""")
            c.execute("""CREATE TABLE IF NOT EXISTS publications(id TEXT PRIMARY KEY,forecast_id TEXT NOT NULL,title TEXT NOT NULL,body TEXT NOT NULL,domain TEXT NOT NULL,visibility TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,approved_at TEXT)""")
            c.execute("""CREATE TABLE IF NOT EXISTS deliveries(id TEXT PRIMARY KEY,publication_id TEXT NOT NULL,destination TEXT NOT NULL,status TEXT NOT NULL,remote_message_id TEXT,error TEXT,created_at TEXT NOT NULL)""")
    def add_trend(self, title:str, domain:str, summary:str, score:float, source_urls:list[str]):
        tid=str(uuid4()); now=datetime.now(timezone.utc).isoformat()
        with self.db() as c: c.execute("INSERT INTO trends VALUES(?,?,?,?,?,?,?,?)",(tid,title,domain,summary,score,json.dumps(source_urls),"published",now))
        return self.get_trend(tid)
    def get_trend(self,tid):
        with self.db() as c: r=c.execute("SELECT * FROM trends WHERE id=?",(tid,)).fetchone()
        return self.decode_trend(r) if r else None
    def trends(self,limit=30):
        with self.db() as c: rows=c.execute("SELECT * FROM trends ORDER BY score DESC,created_at DESC LIMIT ?",(limit,)).fetchall()
        return [self.decode_trend(r) for r in rows]
    @staticmethod
    def decode_trend(r):
        d=dict(r); d["source_urls"]=json.loads(d["source_urls"]); return d
    def queue_publication(self,forecast_id,title,body,domain,visibility="public"):
        pid=str(uuid4()); now=datetime.now(timezone.utc).isoformat()
        with self.db() as c: c.execute("INSERT INTO publications VALUES(?,?,?,?,?,?,?,?,NULL)",(pid,forecast_id,title,body,domain,visibility,"pending_approval",now))
        return self.get_publication(pid)
    def get_publication(self,pid):
        with self.db() as c: r=c.execute("SELECT * FROM publications WHERE id=?",(pid,)).fetchone()
        return dict(r) if r else None
    def publications(self,public_only=True,limit=30):
        q="SELECT * FROM publications WHERE status='approved'"; args=[]
        if public_only: q+=" AND visibility='public'"
        q+=" ORDER BY approved_at DESC LIMIT ?"; args.append(limit)
        with self.db() as c: return [dict(r) for r in c.execute(q,args).fetchall()]
    def approve(self,pid):
        now=datetime.now(timezone.utc).isoformat()
        with self.db() as c:
            r=c.execute("SELECT status FROM publications WHERE id=?",(pid,)).fetchone()
            if not r: return None
            if r["status"]!="pending_approval": raise ValueError("Only pending publications can be approved.")
            c.execute("UPDATE publications SET status='approved',approved_at=? WHERE id=?",(now,pid))
        return self.get_publication(pid)
    def log_delivery(self,pid,destination,status,remote_id=None,error=None):
        did=str(uuid4()); now=datetime.now(timezone.utc).isoformat()
        with self.db() as c: c.execute("INSERT INTO deliveries VALUES(?,?,?,?,?,?,?)",(did,pid,destination,status,remote_id,error,now))
        return {"id":did,"publication_id":pid,"destination":destination,"status":status,"remote_message_id":remote_id,"error":error,"created_at":now}

def require_admin(token:str|None):
    expected=os.getenv("VERUM_ADMIN_TOKEN","")
    if not expected or not token or not secrets.compare_digest(token,expected):
        from fastapi import HTTPException
        raise HTTPException(status_code=401,detail="Valid VERUM admin bearer token required.")
