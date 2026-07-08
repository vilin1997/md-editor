# DESIGN

## Part 2: Retrieval-Augmented Q&A

The first version would use a local-first hybrid retrieval pipeline rather than an embeddings-only design. The goal is to let the user ask questions about the selected Markdown folder while keeping indexing data on the user's machine and preserving source citations.

### Indexing and Chunking

When a folder is opened, a background indexer scans Markdown files and converts them into retrieval chunks. Each chunk stores both text and metadata:

- file path
- file modified time
- chunk id
- chunk start and end line
- nearest heading context
- content hash

Chunking should be line-aware but not mechanically split every fixed number of lines. A target size of roughly 50 lines is reasonable for the first version, but the splitter should float around that boundary to preserve paragraph and section semantics. For example, it should prefer splitting on headings, blank-line paragraph boundaries, or list boundaries instead of cutting a paragraph in half.

### Embedding Model

Because this is a desktop app, the default design should support a local open-source embedding model. A good candidate is `BAAI/bge-m3`, because it supports multilingual retrieval and works well for general document search. The app should treat the embedding model as a replaceable component so users can later choose a smaller local model, a remote embedding API, or disable vector search entirely.

### Storage

For a lightweight desktop app, SQLite is the default storage choice. It can store:

- document records
- chunk metadata
- chunk text
- BM25/full-text index, using SQLite FTS5
- vector data, using a SQLite vector extension or a simple local vector table for the MVP

This keeps the index portable and easy to delete or rebuild. The index should live inside an app-managed cache directory and be scoped to the selected folder.

### Retrieval

Retrieval should combine keyword search and semantic search:

1. Run BM25/FTS search against chunk text and metadata.
2. Run vector similarity search against chunk embeddings.
3. Merge and normalize the two result sets.
4. Return the top 20 ranked chunks.

This hybrid approach is useful because Markdown folders often contain exact names, APIs, companies, headings, and code-like terms where BM25 is stronger, while vector search helps with natural-language questions and paraphrases.

### Prompt Construction

The prompt should pass structured context to the LLM rather than a loose blob of text. Each retrieved chunk should include its source path, heading, line range, and content. The system instruction should require the model to:

- answer only from the provided chunks
- cite source paths and line ranges
- say when the retrieved context is insufficient
- avoid inventing facts or unsupported conclusions

The UI should show both the answer and the cited chunks so users can inspect the source material directly.

### Index Updates

The app can watch the selected folder for file changes and update the index asynchronously. On file create, edit, rename, or delete, the indexer should recompute affected chunks and embeddings without blocking the GUI.

Updates should be chunk-oriented rather than blindly rebuilding an entire file every time. The content hash for each chunk can identify unchanged chunks and avoid unnecessary embedding work. If a file changes heavily, rebuilding all chunks for that file is acceptable, but the storage model should still track changes at chunk granularity.

Stub in the current app: the disabled `Intelligence > Ask Questions...` menu item.

## Part 3: Customer Profiling Over Documents 


Stub in the current app: the disabled `Intelligence > Profile Documents...` menu item.
