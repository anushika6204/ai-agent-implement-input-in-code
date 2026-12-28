# Reproducible defect record

**ID:** DEF-INPUT-001  
**Status:** Closed by regression test  
**Area:** Unicode and whitespace normalization

**Tempting unsafe behavior:** trim only ASCII whitespace and compare raw Unicode strings. Compatibility characters could create visually equivalent but byte-distinct identifiers and inconsistent validation.

**Reproduction:** Submit `case_id="Ｃ-１"` and `request="  Ｎｅｅｄ   help  "`.

**Expected after fix:** NFKC normalization yields `C-1` and `Need help`; the input remains data and is never executed.

**Regression:** `tests/boundary/test_regression.py::test_regression_unicode_compatibility_and_whitespace`.

**Residual limitation:** NFKC does not solve every confusable-character or multilingual spoofing problem; high-risk identifiers need a stricter allowlist and human review.
