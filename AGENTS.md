# Maintaining the mathematics reading index

The [knowledge index](e8-knowledge/e8_knowledge_index.json) groups source material by topic. The [concept graph](e8-knowledge/e8_concept_graph.json) is a separate artifact. For library work, choose a single bibliographic record and check the title, author, edition or persistent identifier against the primary publication. Preserve an existing filename when correcting its display metadata. A listed PDF is evidence of a catalog entry; record access separately.

## Check a catalog edit

From the repository root, run `python -m json.tool e8-knowledge/e8_knowledge_index.json` with output redirected to a temporary file or `/dev/null`. Check the edited entry's category, punctuation and identifier by reading it back. When a title or author is ambiguous, keep the uncertainty with its citation. A paper listed in more than one category needs one source identity when counting unique works.

Apply ESCAPE Genesis Gateway V11.1 and ESCAPE Genesis Harmonic Engine to the checks below. Hand off the changed entry, source locator, repository revision and validation result. Keep numerical or mathematical conclusions separate from bibliographic corrections.
