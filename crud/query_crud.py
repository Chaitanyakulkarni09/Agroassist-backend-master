from sqlalchemy.orm import Session
from models.query_model import Query
from datetime import datetime, timezone

def create_query(db: Session, question: str, answer: str):
    db_query = Query(
        question=question,
        answer=answer,
        created_at=datetime.now(timezone.utc)
    )
    db.add(db_query)
    db.commit()
    db.refresh(db_query)
    return db_query

def get_queries(db: Session, skip: int = 0, limit: int = 20):
    return db.query(Query).order_by(Query.created_at.desc()).offset(skip).limit(limit).all()
