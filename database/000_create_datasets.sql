CREATE TABLE IF NOT EXISTS public.datasets (
    dataset_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_name VARCHAR(150) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.product_summaries (
    summary_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_id INTEGER NOT NULL REFERENCES public.datasets(dataset_id),
    product_name VARCHAR(150) NOT NULL,
    revenue NUMERIC(14, 2) NOT NULL CHECK (revenue BETWEEN 0 AND 999999999999.99),
    expenses NUMERIC(14, 2) NOT NULL CHECK (expenses BETWEEN 0 AND 999999999999.99),
    UNIQUE (dataset_id, product_name)
);
