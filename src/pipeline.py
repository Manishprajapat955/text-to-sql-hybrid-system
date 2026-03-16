# src/pipeline.py
import sys
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

sys.path.append(os.path.join(os.path.dirname(__file__), "query_gen"))
sys.path.append(os.path.join(os.path.dirname(__file__), "context"))
sys.path.append(os.path.join(os.path.dirname(__file__), "intent"))
sys.path.append(os.path.join(os.path.dirname(__file__), "entity"))

from transformers import pipeline as hf_pipeline
import spacy
from spacy.matcher import Matcher
from template_generator import generate_from_template
from context_manager import ContextManager

# ── Load Models ──────────────────────────────────────
print("Loading BERT intent classifier...")
classifier = hf_pipeline("text-classification", model="models/intent_classifier")

print("Loading spaCy NER model...")
nlp     = spacy.load("models/ner_model")
matcher = Matcher(nlp.vocab)

# Rule patterns
agg_words  = ["total","sum","average","avg","count","maximum","minimum","max","min"]
cond_words = ["greater","less","equal","between","above","below","after","before"]
matcher.add("AGGREGATE", [[{"LOWER": {"IN": agg_words}}]])
matcher.add("CONDITION",  [[{"LOWER": {"IN": cond_words}}]])

# Context manager
context = ContextManager()

# ── Entity Extractor ─────────────────────────────────
def extract_entities(question: str) -> dict:
    doc      = nlp(question)
    entities = {"TABLE":[],"COLUMN":[],"VALUE":[],"AGGREGATE":[],"CONDITION":[],"ORDER":[]}
    for ent in doc.ents:
        if ent.label_ in entities:
            entities[ent.label_].append(ent.text)
    for _, start, end in matcher(doc):
        span = doc[start:end].text
        for key in ["AGGREGATE","CONDITION"]:
            if span not in entities[key]:
                entities[key].append(span)
    return entities

# ── Main Pipeline ────────────────────────────────────
def process_query(user_question: str) -> dict:
    print(f"\n[Pipeline] Processing: {user_question}")

    # Step 1: Intent Classification
    intent = classifier(user_question)[0]["label"]
    print(f"[Step 1] Intent: {intent}")

    # Step 2: Entity Extraction
    entities = extract_entities(user_question)
    print(f"[Step 2] Entities: {entities}")

   # Step 3: Context Resolution
    # Fix: remove pronouns from TABLE entities
    pronouns = ["them","those","it","these","that","they"]
    entities["TABLE"] = [t for t in entities["TABLE"] if t.lower() not in pronouns]
    entities = context.resolve(user_question, entities)
    print(f"[Step 3] Resolved Entities: {entities}")

    # Fix: if TABLE still empty use last known table
    if not entities["TABLE"] and context.last_table:
        entities["TABLE"] = [context.last_table]
        print(f"[Step 3] Using last table: {context.last_table}")

    # Step 4: SQL Generation
    sql = generate_from_template(intent, entities)
    print(f"[Step 4] SQL: {sql}")

    # Step 5: Update Context
    context.update(user_question, sql, entities)
    print(f"[Step 5] Context updated!")

    return {
        "question": user_question,
        "intent":   intent,
        "entities": entities,
        "sql":      sql
    }


# ── Test Pipeline ─────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("TEXT-TO-SQL PIPELINE TEST")
    print("=" * 60)

    # Multi-turn conversation test
    questions = [
        "Show all employees in Delhi",
        "Filter them by salary greater than 50000",
        "How many students passed?",
        "Show total sales by department",
        "Find products with price less than 500"
    ]

    for q in questions:
        result = process_query(q)
        print(f"\nFINAL RESULT:")
        print(f"  Question : {result['question']}")
        print(f"  Intent   : {result['intent']}")
        print(f"  SQL      : {result['sql']}")
        print("-" * 60)
