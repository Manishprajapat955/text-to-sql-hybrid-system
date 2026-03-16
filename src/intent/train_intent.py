import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import BertTokenizer, BertForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset
import torch
import os

# Load intent labels
df = pd.read_csv("data/intent_labels.csv")
print("Total samples:", len(df))
print("Intent categories:", df['intent'].unique())

# Create label mappings
label2id = {l: i for i, l in enumerate(df['intent'].unique())}
id2label  = {v: k for k, v in label2id.items()}
df['label'] = df['intent'].map(label2id)

print("Label mapping:", label2id)

# Load BERT tokenizer
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')

# Tokenize function
def tokenize(batch):
    return tokenizer(batch['question'], padding=True, truncation=True, max_length=128)

# Create dataset
dataset = Dataset.from_pandas(df[['question', 'label']])
dataset = dataset.map(tokenize, batched=True)
split   = dataset.train_test_split(test_size=0.2)

print("Train size:", len(split['train']))
print("Test size:", len(split['test']))

# Load BERT model
model = BertForSequenceClassification.from_pretrained(
    'bert-base-uncased',
    num_labels=len(label2id),
    id2label=id2label,
    label2id=label2id
)

# Training arguments
args = TrainingArguments(
    output_dir='models/intent_classifier',
    num_train_epochs=5,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    eval_strategy='epoch',
    save_strategy='epoch',
    load_best_model_at_end=True,
    logging_dir='models/logs',
    logging_steps=10,
)

# Trainer
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=split['train'],
    eval_dataset=split['test']
)

print("Starting BERT training...")
trainer.train()

# Save model
model.save_pretrained('models/intent_classifier')
tokenizer.save_pretrained('models/intent_classifier')
print("Model saved to models/intent_classifier!")
