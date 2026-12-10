ALTER TABLE public.datasets
    ADD COLUMN IF NOT EXISTS owner_user_id INTEGER
    REFERENCES public.app_users(user_id) ON DELETE RESTRICT;

-- Existing unassigned rows stay hidden. New writes must always have an owner.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.datasets'::regclass
          AND conname = 'datasets_owner_required'
    ) THEN
        ALTER TABLE public.datasets ADD CONSTRAINT datasets_owner_required
            CHECK (owner_user_id IS NOT NULL) NOT VALID;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM public.datasets WHERE owner_user_id IS NULL) THEN
        ALTER TABLE public.datasets VALIDATE CONSTRAINT datasets_owner_required;
    END IF;
END
$$;

CREATE INDEX IF NOT EXISTS idx_datasets_owner
    ON public.datasets (owner_user_id, dataset_id);
