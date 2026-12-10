REVOKE CREATE ON SCHEMA public FROM PUBLIC, bizavaliq_app;
GRANT USAGE ON SCHEMA public TO bizavaliq_app;
GRANT SELECT, INSERT ON public.app_users, public.datasets, public.product_summaries
    TO bizavaliq_app;
GRANT SELECT, INSERT, DELETE ON public.user_sessions TO bizavaliq_app;
