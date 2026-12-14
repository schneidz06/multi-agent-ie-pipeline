# Extraction prompts and agent instructions

The following strings are reproduced verbatim from the supplied notebook configuration. The runtime prepends the stage instruction, includes the prior summary table when available, then appends the numbered prompts.

## Standardized extraction questions

1. Tell me the features (or inputs) that are considered in this study.
2. Give me the target variable(s) or outputs for this study.
3. Give me the number of data points used in this study.
4. Give me the names of the models used in this study along with their respective accuracies (1 column).
5. Give me the type of problem the model is solving. (ex. classification, regression, clustering, etc.)
6. Combine your responses to Questions 1–5 into a single table with five columns (1 for each question) and create a separate row for each unique target variable; do not combine multiple targets into one row.

## Stage-specific instructions

### Gemini — initial extraction

> Answer the following prompts based on this paper.

### Claude — refinement

> This is a response to the following prompts based on the paper provided. You may update them to what you feel is more accurate if you would like. Read all figures and graphics in your analysis.

### GPT — correctness audit

> This is a response to the following prompts based on the paper provided. Please check and validate the correctness of the values. Only make changes to the values based purely on accuracy if necessary. Do not alter any structure or content.
