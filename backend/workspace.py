from sqlalchemy import text
from fastapi import HTTPException

def personal_workspace(db,user_id):
    workspace_id=db.execute(
        text("""
        SELECT id FROM workspaces
        WHERE owner_id=:uid
        AND type='personal'
        """),
        {"uid":user_id}
    ).scalar()

    if workspace_id is None:
        raise HTTPException(403,"Workspace unavailable")

    return workspace_id

def active_workspace(db,user_id,workspace_id=None):
    if workspace_id is None:
        return personal_workspace(db,user_id)

    member=db.execute(text("""
        SELECT 1 FROM workspace_members
        WHERE workspace_id=:wid AND user_id=:uid
    """),{
        "wid":workspace_id,
        "uid":user_id
    }).scalar()

    if not member:
        raise HTTPException(403,"Workspace access denied")

    return workspace_id

def workspace_users(db,wid):
    from models import User

    ids=db.execute(text("""
        SELECT user_id FROM workspace_members
        WHERE workspace_id=:wid
    """),{"wid":wid}).scalars().all()

    return db.query(User).filter(
        User.id.in_(ids)
    ).order_by(User.name).all()


def valid_member(db,wid,uid):
    return db.execute(text("""
        SELECT 1 FROM workspace_members
        WHERE workspace_id=:wid AND user_id=:uid
    """),{"wid":wid,"uid":uid}).scalar()
