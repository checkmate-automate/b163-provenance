`seeds.csv` is the seed corpus used by `generators/sessions.py`: 108 entries (one per document
occurrence) covering 102 distinct seed values. The six duplicates are the same seed printed in
more than one standard or draft; they are kept as separate entries because reuse across documents
is itself provenance information. Deduplicate on the `seed` column for unique values.
