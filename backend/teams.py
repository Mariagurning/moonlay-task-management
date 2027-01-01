from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

class TeamInput(BaseModel):
    name: str = Field(min_length=2,max_length=100)

class InviteInput(BaseModel):
    email: str = Field(max_length=150)

class Decision(BaseModel):
    accept: bool

def setup_teams(app,get_db,current_user):

    @app.post("/teams",status_code=201)
    def create_team(
        data:TeamInput,
        db:Session=Depends(get_db),
        user=Depends(current_user)
    ):
        name=data.name.strip()
        if len(name)<2:
            raise HTTPException(400,"Invalid team name")

        wid=db.execute(text("""
            INSERT INTO workspaces(name,type,owner_id)
            VALUES(:name,'team',:uid)
            RETURNING id
        """),{"name":name,"uid":user.id}).scalar_one()

        db.execute(text("""
            INSERT INTO workspace_members
            (workspace_id,user_id,role)
            VALUES(:wid,:uid,'owner')
        """),{"wid":wid,"uid":user.id})

        db.commit()
        return {"id":wid,"name":name,"type":"team"}

    @app.get("/workspaces")
    def workspaces(
        db:Session=Depends(get_db),
        user=Depends(current_user)
    ):
        rows=db.execute(text("""
            SELECT w.id,w.name,w.type,m.role
            FROM workspaces w
            JOIN workspace_members m
            ON w.id=m.workspace_id
            WHERE m.user_id=:uid
            ORDER BY w.type,w.name
        """),{"uid":user.id}).mappings().all()

        return [dict(r) for r in rows]

    @app.post("/teams/{wid}/invite")
    def invite(
        wid:int,
        data:InviteInput,
        db:Session=Depends(get_db),
        user=Depends(current_user)
    ):
        owner=db.execute(text("""
            SELECT id FROM workspaces
            WHERE id=:wid
            AND owner_id=:uid AND type='team'
        """),{"wid":wid,"uid":user.id}).scalar()

        if not owner:
            raise HTTPException(403,"Owner access required")

        target=db.execute(text("""
            SELECT id FROM users
            WHERE lower(email)=:email
        """),{"email":data.email.strip().lower()}).scalar()

        if not target:
            raise HTTPException(404,"Account not found")

        member=db.execute(text("""
            SELECT 1 FROM workspace_members
            WHERE workspace_id=:wid AND user_id=:uid
        """),{"wid":wid,"uid":target}).scalar()

        if member:
            raise HTTPException(409,"Already a member")

        result=db.execute(text("""
            INSERT INTO invitations
            (workspace_id,user_id,status)
            VALUES(:wid,:uid,'pending')
            ON CONFLICT(workspace_id,user_id)
            DO UPDATE SET status='pending'
            WHERE invitations.status='rejected'
            RETURNING id
        """),{"wid":wid,"uid":target}).scalar()

        if not result:
            raise HTTPException(409,"Invitation already exists")

        db.commit()
        return {"message":"Invitation sent"}

    @app.get("/invitations")
    def invitations(
        db:Session=Depends(get_db),
        user=Depends(current_user)
    ):
        rows=db.execute(text("""
            SELECT i.id,w.name AS team,
            u.name AS invited_by
            FROM invitations i
            JOIN workspaces w ON w.id=i.workspace_id
            JOIN users u ON u.id=w.owner_id
            WHERE i.user_id=:uid
            AND i.status='pending'
            ORDER BY i.id DESC
        """),{"uid":user.id}).mappings().all()

        return [dict(r) for r in rows]

    @app.post("/invitations/{iid}")
    def respond(
        iid:int,
        data:Decision,
        db:Session=Depends(get_db),
        user=Depends(current_user)
    ):
        status="accepted" if data.accept else "rejected"

        wid=db.execute(text("""
            UPDATE invitations SET status=:status
            WHERE id=:iid AND user_id=:uid
            AND status='pending'
            RETURNING workspace_id
        """),{
            "status":status,"iid":iid,"uid":user.id
        }).scalar()

        if not wid:
            raise HTTPException(404,"Invitation not found")

        if data.accept:
            db.execute(text("""
                INSERT INTO workspace_members
                (workspace_id,user_id,role)
                VALUES(:wid,:uid,'member')
                ON CONFLICT DO NOTHING
            """),{"wid":wid,"uid":user.id})

        db.commit()
        return {"status":status}
