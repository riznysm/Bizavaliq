BEGIN;

CREATE TABLE IF NOT EXISTS public.user_sessions (

    session_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    user_id INTEGER
        NOT NULL
        REFERENCES public.app_users(user_id)
        ON DELETE CASCADE,

    token_hash CHAR(64)
        NOT NULL
        UNIQUE,

    created_at TIMESTAMPTZ
        NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    expires_at TIMESTAMPTZ
        NOT NULL,

    CHECK (expires_at > created_at)

);


CREATE INDEX IF NOT EXISTS idx_sessions_user_id
ON public.user_sessions(user_id);


CREATE INDEX IF NOT EXISTS idx_sessions_expires_at
ON public.user_sessions(expires_at);


GRANT SELECT, INSERT, DELETE
ON TABLE public.user_sessions
TO bizavaliq_app;


COMMIT;