# Quality controls

| Check | Status | Response |
|---|---|---|
| Original line keys | Local scan found 183,378 unique pairs and zero repeated pairs | Compare against saved Gold count, then reconcile individual keys |
| Fixture repeat, fee rounding and unknown currency | Three local unit tests passed | Fix rules before publishing |
| Missing rate, timestamp or converted amount | Spark guard implemented, untested | Stops fact replacement, earlier tables may have refreshed |
| Missing dimension links and repeated fact/view keys | Manual SQL checks supplied, untested on Databricks | Inspect unmatched IDs and duplicate lookups before reporting |

The local audit retains the first repeated key. Spark dropDuplicates can retain any conflicting row. The fixture uses identical duplicates. Establish a source version field and quarantine conflicting records before incremental adoption. A missing customer can remain in the fact. Product or calendar gaps remove lines from the inner-join reporting view. Check every exception instead of silently adjusting totals.

The local source check found zero order lines missing a product ID match or a parsed calendar date match. Recheck cardinality after enrichment in Spark.
