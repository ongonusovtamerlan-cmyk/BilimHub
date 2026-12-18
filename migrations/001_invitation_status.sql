BEGIN;

ALTER TABLE invitations
DROP CONSTRAINT invitations_status_check;

ALTER TABLE invitations
ADD CONSTRAINT invitations_status_check
CHECK (status IN ('pending', 'requested', 'accepted', 'rejected', 'expired'));

COMMIT;
