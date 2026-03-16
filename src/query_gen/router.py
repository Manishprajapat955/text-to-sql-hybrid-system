# src/query_gen/router.py
from template_generator import generate_from_template

COMPLEX_INTENTS = ["SELECT_JOIN", "SELECT_GROUP"]

def route_and_generate(question, intent, entities):
    is_complex = (intent in COMPLEX_INTENTS) or (len(entities["CONDITION"]) > 2)
    if is_complex:
        print("[Router] Complex query -> Template with best effort")
        return generate_from_template(intent, entities)
    else:
        print("[Router] Simple query -> Template path")
        return generate_from_template(intent, entities)

# Test
if __name__ == "__main__":
    test_cases = [
        ("Show all employees",
         "SELECT_SIMPLE",
         {"TABLE":["employees"],"COLUMN":[],"VALUE":[],"AGGREGATE":[],"CONDITION":[],"ORDER":[]}),
        ("Count students with marks greater than 80",
         "SELECT_FILTER",
         {"TABLE":["students"],"COLUMN":["marks"],"VALUE":["80"],"AGGREGATE":[],"CONDITION":["greater than"],"ORDER":[]}),
        ("Show total sales by department",
         "SELECT_GROUP",
         {"TABLE":["employees"],"COLUMN":["department"],"VALUE":[],"AGGREGATE":["total"],"CONDITION":[],"ORDER":[]}),
    ]

    print("Testing Query Router...")
    print("-" * 60)
    for question, intent, entities in test_cases:
        sql = route_and_generate(question, intent, entities)
        print(f"Question: {question}")
        print(f"Intent  : {intent}")
        print(f"SQL     : {sql}")
        print("-" * 60)
