BEGIN;

ALTER TABLE public.datasets

ADD COLUMN owner_user_id INTEGER

REFERENCES public.app_users(user_id)

ON DELETE RESTRICT;


ALTER TABLE public.datasets

ADD CONSTRAINT datasets_owner_required

CHECK (owner_user_id IS NOT NULL)

NOT VALID;


CREATE INDEX idx_datasets_owner

ON public.datasets (
    owner_user_id,
    dataset_id
);


COMMIT;