# src/context/context_manager.py

class ContextManager:
    def __init__(self, max_history=5):
        self.history     = []
        self.last_table  = None
        self.last_cols   = []
        self.last_sql    = None
        self.max_history = max_history

    def update(self, question, sql, entities):
        self.history.append({
            "q":        question,
            "sql":      sql,
            "entities": entities
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)
        if entities.get("TABLE"):
            self.last_table = entities["TABLE"][0]
        if entities.get("COLUMN"):
            self.last_cols = entities["COLUMN"]
        self.last_sql = sql

    def resolve(self, question, entities):
        pronouns = ["them","those","it","these","that","they","its"]
        q_lower  = question.lower()

        # Resolve pronouns to last table
        if any(p in q_lower for p in pronouns):
            if not entities["TABLE"] and self.last_table:
                entities["TABLE"] = [self.last_table]
                print(f"[Context] Resolved pronoun -> {self.last_table}")

        # Resolve empty column from last column
        if not entities["COLUMN"] and self.last_cols:
            entities["COLUMN"] = self.last_cols
            print(f"[Context] Resolved column -> {self.last_cols}")

        return entities

    def get_history(self):
        return [{"q": h["q"], "sql": h["sql"]} for h in self.history[-3:]]

    def clear(self):
        self.history    = []
        self.last_table = None
        self.last_cols  = []
        self.last_sql   = None
        print("[Context] History cleared!")


# Test
if __name__ == "__main__":
    ctx = ContextManager()

    print("Testing Context Manager...")
    print("-" * 60)

    # Turn 1
    q1 = "Show all employees in Delhi"
    e1 = {"TABLE":["employees"],"COLUMN":["city"],"VALUE":["Delhi"],"AGGREGATE":[],"CONDITION":[],"ORDER":[]}
    sql1 = "SELECT * FROM employees WHERE city = 'Delhi'"
    ctx.update(q1, sql1, e1)
    print(f"Turn 1 Question : {q1}")
    print(f"Turn 1 SQL      : {sql1}")
    print(f"Last Table      : {ctx.last_table}")
    print("-" * 60)

    # Turn 2 — uses pronoun "them"
    q2 = "Filter them by salary greater than 50000"
    e2 = {"TABLE":[],"COLUMN":["salary"],"VALUE":["50000"],"AGGREGATE":[],"CONDITION":["greater than"],"ORDER":[]}
    e2 = ctx.resolve(q2, e2)
    print(f"Turn 2 Question : {q2}")
    print(f"Resolved TABLE  : {e2['TABLE']}")
    print(f"Resolved COLUMN : {e2['COLUMN']}")
    print("-" * 60)

    # Turn 3 — uses pronoun "those"
    q3 = "Sort those by highest salary"
    e3 = {"TABLE":[],"COLUMN":[],"VALUE":[],"AGGREGATE":[],"CONDITION":[],"ORDER":["highest"]}
    e3 = ctx.resolve(q3, e3)
    print(f"Turn 3 Question : {q3}")
    print(f"Resolved TABLE  : {e3['TABLE']}")
    print(f"Resolved COLUMN : {e3['COLUMN']}")
    print("-" * 60)

    # Show history
    print("Conversation History:")
    for h in ctx.get_history():
        print(f"  Q: {h['q']}")
        print(f"  SQL: {h['sql']}")
    print("-" * 60)