# n8n Workflows

Exported workflow definitions for the Skin Condition Classifier.

## Files

| File | Purpose |
|---|---|
| `skin-condition-ingestion.json` | Scrapes DermNet NZ, embeds with BAAI/bge-base-en-v1.5, stores 609 vectors in Pinecone |
| `skin-condition-recommendation.json` | Webhook → Pinecone retrieval → Gemini 1.5 Flash → returns recommendation |

## Import Instructions

1. Install n8n: `npm install -g n8n`
2. Start n8n: `n8n start` → open `http://localhost:5678`
3. **Workflows** → **Add Workflow** → **Import from File**
4. Import `skin-condition-ingestion.json`
5. Repeat for `skin-condition-recommendation.json`
6. Re-add credentials (not exported for security):
   - Pinecone API key
   - Hugging Face API token
   - Google Gemini API key
7. The ingestion workflow has already run — **609 vectors** are in Pinecone.
   Do **not** re-run it unless you want to re-ingest.
8. Activate the **Skin Condition Recommendation** workflow.

## Webhook Contract

**POST** `http://localhost:5678/webhook/skin-recommend`

Request:
```json
{ "condition": "Acne", "language": "English" }
```

Response:
```json
{ "recommendation": "Acne is a common skin condition..." }
```

Supported languages: `English`, `Urdu`, `Roman Urdu`

## Pinecone Index

| Property | Value |
|---|---|
| Index name | skin-disease |
| Dimensions | 768 |
| Metric | cosine |
| Cloud | AWS us-east-1 |
| Vectors stored | 609 |
| Embedding model | BAAI/bge-base-en-v1.5 |
| Source | DermNet NZ (25 topic pages) |