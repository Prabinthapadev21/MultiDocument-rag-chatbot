# Security Policy

If you find a security issue, please **don't open a public issue**. Instead, use
GitHub's [private vulnerability reporting](https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/security/advisories/new)
for this repository. You'll get a reply as soon as possible.

Notes for people deploying this app:

- Keep API keys in `.env` or Streamlit secrets, never in the code.
- The app stores data in a local SQLite file; protect that file like any database.
- Uploaded documents are sent to the LLM provider you choose (and PDFs to LlamaParse).
