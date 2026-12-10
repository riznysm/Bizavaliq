
BEGIN;

CREATE TABLE IF NOT EXISTS public.app_users (

    user_id INTEGER
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    full_name VARCHAR(100)
        NOT NULL
        CHECK (
            char_length(trim(full_name))
            BETWEEN 1 AND 100
        ),

    email VARCHAR(254)
        NOT NULL
        UNIQUE
        CHECK (
            email = lower(trim(email))
            AND char_length(email) > 0
        ),

    password_hash TEXT
        NOT NULL,

    created_at TIMESTAMPTZ
        NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);

GRANT SELECT, INSERT
ON TABLE public.app_users
TO bizavaliq_app;

COMMIT;
