from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DOCUMENTS = (
    {
        "title": "Profit management",
        "content": (
            "Profit is revenue minus expenses. "
            "Review low-margin products, unnecessary costs "
            "and pricing before increasing investment."
        ),
    },
    {
        "title": "Expense management",
        "content": (
            "Separate fixed and variable expenses. "
            "Compare monthly costs, identify unusual increases "
            "and reduce spending that provides little value."
        ),
    },
    {
        "title": "Revenue growth",
        "content": (
            "Revenue is income earned from business sales. "
            "Improve revenue by understanding customer demand, "
            "retaining customers and reviewing product pricing."
        ),
    },
    {
        "title": "Cash flow management",
        "content": (
            "Cash flow measures money entering and leaving "
            "a business. A profitable business can still run "
            "out of cash when customers pay late or expenses "
            "must be paid before revenue is collected."
        ),
    },
    {
        "title": "Revenue forecasting",
        "content": (
            "Forecasting estimates future revenue using "
            "historical business data. Review trends, "
            "seasonality and prediction errors. "
            "Forecasts are estimates, not guarantees."
        ),
    },
    {
        "title": "Anomaly detection",
        "content": (
            "Anomalies are unusual changes in business data. "
            "Investigate unexpected expenses, revenue drops "
            "and sudden increases before making decisions."
        ),
    },
    {
        "title": "Inventory management",
        "content": (
            "Monitor inventory turnover and stock levels. "
            "Avoid excessive stock, identify slow-moving "
            "products and plan purchases using demand."
        ),
    },
    {
        "title": "Understanding profit margins",
        "content": (
            "Profit margin measures profit relative to "
            "revenue as a percentage. Calculate it by dividing "
            "profit by revenue and multiplying by 100. "
            "Profit margin is undefined when revenue is zero."
        ),
    },
)


@lru_cache(maxsize=1)
def build_index():
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
    )

    texts = [
        item["title"] + " " + item["content"]
        for item in DOCUMENTS
    ]

    matrix = vectorizer.fit_transform(texts)

    return vectorizer, matrix


def search_knowledge(question: str, limit: int = 3):
    vectorizer, matrix = build_index()

    query = vectorizer.transform([question])

    scores = cosine_similarity(
        query,
        matrix,
    )[0]

    ranked = sorted(
        range(len(DOCUMENTS)),
        key=lambda index: float(scores[index]),
        reverse=True,
    )

    results = []

    for index in ranked:
        score = float(scores[index])

        if score < 0.12:
            continue

        results.append({
            "title": DOCUMENTS[index]["title"],
            "content": DOCUMENTS[index]["content"],
            "similarity": round(score, 4),
        })

        if len(results) >= limit:
            break

    return results


def local_answer(question: str, notice: str = ""):
    references = search_knowledge(question)

    if not references:
        answer = (
            "The business knowledge library does not "
            "contain enough relevant information to answer "
            "this question. Try asking about profit, revenue, "
            "expenses, cash flow, forecasting or inventory."
        )

    else:
        answer = "\n\n".join(
            f"{item['title']}\n{item['content']}"
            for item in references
        )

    return {
        "answer": answer,
        "references": references,
        "model": "local-tfidf",
        "mode": "local",
        "retrieval": "local",
        "notice": notice,
    }