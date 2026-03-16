# src/query_gen/template_generator.py

TEMPLATES = {
    "SELECT_SIMPLE":    "SELECT * FROM {table}",
    "SELECT_FILTER":    "SELECT * FROM {table} WHERE {column} {op} '{value}'",
    "SELECT_AGGREGATE": "SELECT {agg_func}({column}) FROM {table}",
    "SELECT_GROUP":     "SELECT {column}, {agg_func}({agg_col}) FROM {table} GROUP BY {column}",
    "SELECT_JOIN":      "SELECT * FROM {t1} JOIN {t2} ON {t1}.id = {t2}.{t1}_id"
}

CONDITION_MAP = {
    "greater": ">",
    "greater than": ">",
    "above": ">",
    "more than": ">",
    "less": "<",
    "less than": "<",
    "below": "<",
    "equal": "=",
    "equal to": "=",
    "after": ">",
    "before": "<"
}

def generate_from_template(intent: str, entities: dict) -> str:
    table  = entities["TABLE"][0]              if entities["TABLE"]     else "unknown_table"
    column = entities["COLUMN"][0]             if entities["COLUMN"]    else "id"
    value  = entities["VALUE"][0]              if entities["VALUE"]     else ""
    agg    = entities["AGGREGATE"][0].upper()  if entities["AGGREGATE"] else "COUNT"
    tmpl   = TEMPLATES.get(intent, "SELECT * FROM {table}")

    # Map condition words to SQL operators
    op = "="
    if entities["CONDITION"]:
        cond = entities["CONDITION"][0].lower()
        op = CONDITION_MAP.get(cond, "=")

    # Clean aggregation word
    agg_clean = agg if agg in ["COUNT","SUM","AVG","MAX","MIN"] else "COUNT"

    try:
        sql = tmpl.format(
            table=table, column=column, value=value,
            agg_func=agg_clean, agg_col=column, op=op,
            t1=table, t2="related_table"
        )
    except KeyError:
        sql = f"SELECT * FROM {table}"

    return sql


# Test
if __name__ == "__main__":
    test_cases = [
        ("SELECT_SIMPLE",    {"TABLE":["employees"],"COLUMN":[],"VALUE":[],"AGGREGATE":[],"CONDITION":[],"ORDER":[]}),
        ("SELECT_FILTER",    {"TABLE":["students"],"COLUMN":["marks"],"VALUE":["80"],"AGGREGATE":[],"CONDITION":["greater than"],"ORDER":[]}),
        ("SELECT_AGGREGATE", {"TABLE":["orders"],"COLUMN":["amount"],"VALUE":[],"AGGREGATE":["total"],"CONDITION":[],"ORDER":[]}),
        ("SELECT_GROUP",     {"TABLE":["employees"],"COLUMN":["department"],"VALUE":[],"AGGREGATE":["count"],"CONDITION":[],"ORDER":[]}),
        ("SELECT_JOIN",      {"TABLE":["orders"],"COLUMN":[],"VALUE":[],"AGGREGATE":[],"CONDITION":[],"ORDER":[]}),
    ]

    print("Testing Template Generator...")
    print("-" * 60)
    for intent, entities in test_cases:
        sql = generate_from_template(intent, entities)
        print(f"Intent  : {intent}")
        print(f"SQL     : {sql}")
        print("-" * 60)