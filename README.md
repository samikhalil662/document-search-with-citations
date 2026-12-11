# Document Search with Citations

Upload UTF-8 Markdown files and search their sections with BM25. Each result shows the filename, heading, exact line range, and excerpt. Optional local generation adds links from answer claims to the retrieved passages.

## Run locally

Use Python 3.10 or newer.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Try **How do I install dependencies?** in the included sample. Upload one or more Markdown files to search your own documents.

## Optional cited answers

If you have Ollama running locally on its default port, install a model with `ollama pull qwen2.5:3b`. Enable **Generate a cited answer with local Ollama** in the app and enter the installed model name. The app sends the question and retrieved excerpts to the local Ollama process. Search works without a model.

The app validates source numbers and shows the passages beside the result. Read each passage to check whether it supports the corresponding claim.

## Evaluate the search

Label the expected file and line range for a set of test questions. Measure how many questions retrieve a matching passage in the top five. Include unrelated questions and inspect when BM25 returns a weak match. For generated answers, manually label whether each cited passage supports its claim.

Run the starter checks with `python -m unittest -v`.
