
from decimal import Decimal

from backend.database import get_connection
from backend.config import DEMO_MODE, DEMO_DATASET_LIMIT, DEMO_PRODUCT_LIMIT, DemoCapacityError


MAX_AMOUNT = Decimal("999999999999.99")


def save_dataset(
    dataset_name,
    products,
    owner_user_id
):

    dataset_name = dataset_name.strip()

    if not dataset_name or len(dataset_name) > 150:

        raise ValueError(
            "Invalid dataset name."
        )

    if not products:

        raise ValueError(
            "The dataset is empty."
        )

    if (
        not isinstance(owner_user_id, int)
        or owner_user_id <= 0
    ):

        raise ValueError(
            "Invalid dataset owner."
        )


    if DEMO_MODE and len(products) > DEMO_PRODUCT_LIMIT:
        raise DemoCapacityError(f"Use up to {DEMO_PRODUCT_LIMIT} products per demo dataset.")

    for product in products:

        name = product["name"]

        if not name.strip() or len(name) > 150:

            raise ValueError(
                "Invalid product name."
            )

        for field in ("revenue", "expenses"):

            amount = product[field]

            if not isinstance(amount, Decimal):

                raise ValueError(
                    "Amounts must be Decimal values."
                )

            if not amount.is_finite():

                raise ValueError(
                    "Amounts must be finite."
                )

            if amount < 0 or amount > MAX_AMOUNT:

                raise ValueError(
                    "Amount is outside the permitted range."
                )

            if amount != amount.quantize(
                Decimal("0.01")
            ):

                raise ValueError(
                    "Amounts must not exceed "
                    "two decimal places."
                )


    with get_connection() as connection:

        with connection.cursor() as cursor:

            if DEMO_MODE:
                # One lock per owner protects the quota from concurrent imports.
                cursor.execute("SELECT pg_advisory_xact_lock(%s, %s)", (813331003, owner_user_id))
                cursor.execute(
                    "SELECT count(*) FROM public.datasets WHERE owner_user_id = %s",
                    (owner_user_id,),
                )
                if cursor.fetchone()[0] >= DEMO_DATASET_LIMIT:
                    raise DemoCapacityError(f"Each demo account can import up to {DEMO_DATASET_LIMIT} datasets.")

            cursor.execute(
                """
                INSERT INTO public.datasets (
                    dataset_name,
                    owner_user_id
                )

                VALUES (%s, %s)

                RETURNING dataset_id;
                """,
                (
                    dataset_name,
                    owner_user_id
                )
            )

            dataset_id = cursor.fetchone()[0]

            records = []

            for product in products:

                records.append((
                    dataset_id,
                    product["name"],
                    product["revenue"],
                    product["expenses"]
                ))

            cursor.executemany(
                """
                INSERT INTO public.product_summaries (
                    dataset_id,
                    product_name,
                    revenue,
                    expenses
                )

                VALUES (%s, %s, %s, %s);
                """,
                records
            )

    return dataset_id


def get_all_datasets(owner_user_id):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    dataset_id,
                    dataset_name,
                    created_at

                FROM public.datasets

                WHERE owner_user_id = %s

                ORDER BY dataset_id DESC;
                """,
                (owner_user_id,)
            )

            return cursor.fetchall()


def get_products_by_dataset(
    dataset_id,
    owner_user_id
):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    p.product_name,
                    p.revenue,
                    p.expenses

                FROM public.product_summaries AS p

                INNER JOIN public.datasets AS d

                    ON p.dataset_id = d.dataset_id

                WHERE d.dataset_id = %s

                  AND d.owner_user_id = %s

                ORDER BY p.summary_id;
                """,
                (
                    dataset_id,
                    owner_user_id
                )
            )

            rows = cursor.fetchall()

    products = []

    for row in rows:

        products.append({
            "name": row[0],
            "revenue": row[1],
            "expenses": row[2]
        })

    return products
