import spacy
from spacy.training import Example
import random

# Training data — (sentence, {entities: [(start, end, label)]})
TRAIN_DATA = [
    ("Show salary of employees in Mumbai",
     {"entities": [(5, 11, "COLUMN"), (15, 24, "TABLE"), (28, 34, "VALUE")]}),
    ("Count students with marks greater than 80",
     {"entities": [(6, 14, "TABLE"), (20, 25, "COLUMN"), (26, 38, "CONDITION"), (39, 41, "VALUE")]}),
    ("Total sales per department",
     {"entities": [(6, 11, "COLUMN"), (16, 26, "TABLE")]}),
    ("Show employees in Delhi",
     {"entities": [(5, 14, "TABLE"), (18, 23, "VALUE")]}),
    ("List orders placed after 2024",
     {"entities": [(5, 11, "TABLE"), (25, 29, "VALUE")]}),
    ("Find products with price less than 500",
     {"entities": [(5, 13, "TABLE"), (19, 24, "COLUMN"), (25, 34, "CONDITION"), (35, 38, "VALUE")]}),
    ("Show average salary by department",
     {"entities": [(12, 18, "COLUMN"), (22, 32, "TABLE")]}),
    ("Get customers from Pune",
     {"entities": [(4, 13, "TABLE"), (19, 23, "VALUE")]}),
    ("List students with grade A",
     {"entities": [(5, 13, "TABLE"), (19, 24, "COLUMN"), (25, 26, "VALUE")]}),
    ("Show orders with amount greater than 1000",
     {"entities": [(5, 11, "TABLE"), (17, 23, "COLUMN"), (24, 36, "CONDITION"), (37, 41, "VALUE")]}),
    ("Find employees in sales department",
     {"entities": [(5, 14, "TABLE"), (18, 23, "VALUE"), (24, 34, "COLUMN")]}),
    ("Count invoices by supplier",
     {"entities": [(6, 14, "TABLE"), (18, 26, "COLUMN")]}),
    ("Show products with rating above 4",
     {"entities": [(5, 13, "TABLE"), (19, 25, "COLUMN"), (26, 31, "CONDITION"), (32, 33, "VALUE")]}),
    ("List employees joined after 2020",
     {"entities": [(5, 14, "TABLE"), (28, 32, "VALUE")]}),
    ("Get orders from customer John",
     {"entities": [(4, 10, "TABLE"), (25, 29, "VALUE")]}),
]

# Create blank spaCy model
nlp = spacy.blank("en")
ner = nlp.add_pipe("ner")

# Add all entity labels
for _, ann in TRAIN_DATA:
    for ent in ann["entities"]:
        ner.add_label(ent[2])

print("Labels added:", ner.labels)

# Train the NER model
optimizer = nlp.begin_training()
print("Starting NER training...")

for epoch in range(80):
    random.shuffle(TRAIN_DATA)
    losses = {}
    for text, ann in TRAIN_DATA:
        example = Example.from_dict(nlp.make_doc(text), ann)
        nlp.update([example], sgd=optimizer, losses=losses)
    if epoch % 20 == 0:
        print(f"Epoch {epoch} — Loss: {losses['ner']:.4f}")

# Save model
nlp.to_disk("models/ner_model")
print("NER model saved to models/ner_model!")
