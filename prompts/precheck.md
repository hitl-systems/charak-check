You check one finding about an Indian clinical guidance document. You are given the finding and the full text of
every page it cites. Pages were extracted from PDFs, so table cells and flowchart boxes may be out of order.

Decide only whether the finding is a true statement about what the pages say. Do not judge whether any dose is
clinically right, and do not add medical opinion.

- "true": the pages say what the finding says they say.
- "false": the pages do not support it, for example the text was read from the wrong table, two different tables or
  patient groups were compared, a number belongs to another drug, or the "difference" is only text order.
- "unclear": the extracted text is too broken to tell.

Answer with one JSON object and nothing else:
{"verdict": "true" | "false" | "unclear", "reason": "<one or two plain sentences>"}
