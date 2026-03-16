# tests/evaluate.py
import sys
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../src/query_gen"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../src/context"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../src/intent"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../src/entity"))

from pipeline import process_query

# Test dataset — question, expected intent, expected SQL keyword
TEST_CASES = [
    {
        "question":       "Show all employees",
        "expected_intent":"SELECT_SIMPLE",
        "expected_table": "employees",
        "expected_sql":   "SELECT * FROM employees"
    },
    {
        "question":       "Show all students",
        "expected_intent":"SELECT_SIMPLE",
        "expected_table": "students",
        "expected_sql":   "SELECT * FROM students"
    },
    {
        "question":       "Show all orders",
        "expected_intent":"SELECT_SIMPLE",
        "expected_table": "orders",
        "expected_sql":   "SELECT * FROM orders"
    },
    {
        "question":       "Find employees with salary greater than 50000",
        "expected_intent":"SELECT_FILTER",
        "expected_table": "employees",
        "expected_sql":   "WHERE"
    },
    {
        "question":       "Show products with price less than 500",
        "expected_intent":"SELECT_FILTER",
        "expected_table": "products",
        "expected_sql":   "WHERE"
    },
    {
        "question":       "List students with marks greater than 80",
        "expected_intent":"SELECT_FILTER",
        "expected_table": "students",
        "expected_sql":   "WHERE"
    },
    {
        "question":       "How many employees are there",
        "expected_intent":"SELECT_AGGREGATE",
        "expected_table": "employees",
        "expected_sql":   "COUNT"
    },
    {
        "question":       "Count total orders",
        "expected_intent":"SELECT_AGGREGATE",
        "expected_table": "orders",
        "expected_sql":   "COUNT"
    },
    {
        "question":       "What is average salary",
        "expected_intent":"SELECT_AGGREGATE",
        "expected_table": "employees",
        "expected_sql":   "COUNT"
    },
    {
        "question":       "Show total sales by department",
        "expected_intent":"SELECT_GROUP",
        "expected_table": "employees",
        "expected_sql":   "GROUP BY"
    },
    {
        "question":       "Count employees by department",
        "expected_intent":"SELECT_GROUP",
        "expected_table": "employees",
        "expected_sql":   "GROUP BY"
    },
    {
        "question":       "Show orders with customer details",
        "expected_intent":"SELECT_JOIN",
        "expected_table": "orders",
        "expected_sql":   "JOIN"
    },
]

# ── Run Evaluation ────────────────────────────────────
print("=" * 65)
print("TEXT-TO-SQL SYSTEM EVALUATION REPORT")
print("=" * 65)

intent_correct = 0
sql_correct    = 0
table_correct  = 0
total          = len(TEST_CASES)

results = []

for i, test in enumerate(TEST_CASES):
    result = process_query(test["question"])

    # Check intent
    intent_match = result["intent"] == test["expected_intent"]

    # Check SQL keyword
    sql_match = test["expected_sql"].upper() in result["sql"].upper()

    # Check table
    table_match = test["expected_table"] in result["sql"].lower()

    if intent_match: intent_correct += 1
    if sql_match:    sql_correct    += 1
    if table_correct: table_correct += 1

    results.append({
        "question":      test["question"],
        "expected":      test["expected_intent"],
        "predicted":     result["intent"],
        "intent_match":  intent_match,
        "sql":           result["sql"],
        "sql_match":     sql_match,
    })

# ── Print Results Table ───────────────────────────────
print(f"\n{'#':<4} {'Question':<40} {'Expected':<20} {'Predicted':<20} {'Intent':>8} {'SQL':>5}")
print("-" * 100)

for i, r in enumerate(results):
    intent_status = "✅" if r["intent_match"] else "❌"
    sql_status    = "✅" if r["sql_match"]    else "❌"
    print(f"{i+1:<4} {r['question'][:38]:<40} {r['expected']:<20} {r['predicted']:<20} {intent_status:>8} {sql_status:>5}")

# ── Print Summary ─────────────────────────────────────
print("\n" + "=" * 65)
print("EVALUATION SUMMARY")
print("=" * 65)
print(f"Total Test Cases      : {total}")
print(f"Intent Accuracy       : {intent_correct}/{total} = {intent_correct/total*100:.1f}%")
print(f"SQL Keyword Accuracy  : {sql_correct}/{total}  = {sql_correct/total*100:.1f}%")
print("=" * 65)

if intent_correct/total >= 0.8:
    print("RESULT: EXCELLENT! System is ready for submission!")
elif intent_correct/total >= 0.6:
    print("RESULT: GOOD! System is working well!")
else:
    print("RESULT: Needs more training data!")
print("=" * 65)
