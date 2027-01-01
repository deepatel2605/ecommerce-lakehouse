# Provenance and engineering decisions

The recovered educational bundle contains setup_catalog plus dimension and fact notebooks for each of Bronze, Silver and Gold. It also contains two architecture illustrations, a denormalized view and seven Genie prompts. Stored outputs document exploratory transformations and a final count of 183,378. They do not establish who executed the notebooks or whether a dashboard, job or Genie space ran.

The original assets may include third-party teaching material. Instructor and teammate ownership could not be separated. No exclusive authorship is claimed. Raw files, notebook outputs, original artwork and verbatim course scripts are excluded. Verify permission before publishing derived work, including the region mapping and FX assumptions.

The portfolio rewrite consolidates seven notebooks into one entry point and a reusable module. It keeps full-table refresh, source business rules, region mappings and fixed FX. Changes include reading Bronze as strings, normalizing category case before deduplication, a private catalog prerequisite, standardized lineage names, tolerant timestamp fallback, excluding phone from Gold, broadcasting FX and failing on incomplete pricing. Bronze and Silver still require restricted access for authorized real customer data.

The local decimal audit, synthetic fixtures, SQL checks, example analytics and CI configuration are new. The Spark version uses doubles as in the academic solution. No production deployment, incremental processing, measured speedup or dashboard implementation is claimed.
