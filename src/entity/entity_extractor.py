import spacy
from spacy.matcher import Matcher
import os

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# Load trained NER model
nlp = spacy.load("models/ner_model")
matcher = Matcher(nlp.vocab)

# Rule-based patterns
agg_words  = ["total","sum","average","avg","count","maximum","minimum","max","min"]
cond_words = ["greater","less","equal","between","above","below","after","before"]
matcher.add("AGGREGATE", [[{"LOWER": {"IN": agg_words}}]])
matcher.add("CONDITION",  [[{"LOWER": {"IN": cond_words}}]])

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

# Test questions
test_questions = [
    "Show salary of employees in Mumbai",
    "Count students with marks greater than 80",
    "List orders placed after 2024",
    "Show total sales by department",
    "Find products with price less than 500"
]

print("Testing Entity Extractor...")
print("-" * 50)
for question in test_questions:
    result = extract_entities(question)
    print(f"Question : {question}")
    print(f"Entities : {result}")
    print("-" * 50)