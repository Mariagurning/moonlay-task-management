BEGIN;

CREATE TABLE IF NOT EXISTS workspaces (
 id SERIAL PRIMARY KEY,
 name VARCHAR(100) NOT NULL,
 type VARCHAR(20) NOT NULL
 CHECK(type IN ('personal','team')),
 owner_id INTEGER NOT NULL REFERENCES users(id)
);

CREATE UNIQUE INDEX IF NOT EXISTS unique_personal
ON workspaces(owner_id)
WHERE type='personal';

CREATE TABLE IF NOT EXISTS workspace_members (
 workspace_id INTEGER REFERENCES workspaces(id),
 user_id INTEGER REFERENCES users(id),
 role VARCHAR(20) NOT NULL
 CHECK(role IN ('owner','member')),
 PRIMARY KEY(workspace_id,user_id)
);

CREATE TABLE IF NOT EXISTS invitations (
 id SERIAL PRIMARY KEY,
 workspace_id INTEGER NOT NULL REFERENCES workspaces(id),
 user_id INTEGER NOT NULL REFERENCES users(id),
 status VARCHAR(20) DEFAULT 'pending' NOT NULL
 CHECK(status IN ('pending','accepted','rejected')),
 UNIQUE(workspace_id,user_id)
);

INSERT INTO workspaces(name,type,owner_id)
SELECT 'Personal Workspace','personal',id
FROM users
ON CONFLICT DO NOTHING;

INSERT INTO workspace_members(workspace_id,user_id,role)
SELECT id,owner_id,'owner'
FROM workspaces
ON CONFLICT DO NOTHING;

ALTER TABLE tasks
ADD COLUMN IF NOT EXISTS workspace_id INTEGER
REFERENCES workspaces(id);

COMMIT;

CREATE OR REPLACE FUNCTION create_personal_workspace()
RETURNS TRIGGER AS $$
DECLARE
    new_workspace_id INTEGER;
BEGIN
    INSERT INTO workspaces(name,type,owner_id)
    VALUES ('Personal Workspace','personal',NEW.id)
    RETURNING id INTO new_workspace_id;

    INSERT INTO workspace_members(workspace_id,user_id,role)
    VALUES(new_workspace_id,NEW.id,'owner');

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER auto_personal_workspace
AFTER INSERT ON users
FOR EACH ROW
EXECUTE FUNCTION create_personal_workspace();
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS deadline_time TIME;
