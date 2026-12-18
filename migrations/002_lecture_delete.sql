BEGIN;

ALTER TABLE public.ai_history
ALTER COLUMN lecture_id DROP NOT NULL;

ALTER TABLE public.ai_history
DROP CONSTRAINT ai_history_lecture_id_fkey;

ALTER TABLE public.ai_history
ADD CONSTRAINT ai_history_lecture_id_fkey
FOREIGN KEY (lecture_id)
REFERENCES public.lectures(id)
ON DELETE SET NULL;

COMMIT;
