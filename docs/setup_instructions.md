# Reproduce the project

## Local
Run the README commands from the repository root. No packages or credentials are needed. To inspect authorized data, pass the directory containing order_items to python3 src/audit.py as its first argument. The local audit expects the source CSV conventions, including numeric tax or a dollar prefix.

## Databricks
1. Use a Unity Catalog workspace with Delta, Python, workspace files, widgets, file metadata and SQL try_to_timestamp support. Use a dedicated existing development catalog with schema, table and view creation rights. The pipeline **overwrites** its named tables on every run. Never target shared production objects.
2. Clone the repository into a workspace Git folder. Upload the contents of data/sample to a readable Unity Catalog volume, preserving all subdirectories including order_items/landing. Keep real data in a separate private volume. To obtain original data request authorized access from the course or asset owner.
3. Open notebooks/run_lakehouse.ipynb. Run the widget definitions first, then enter the absolute workspace repository directory, the dedicated catalog identifier and the volume root containing brands, category, products, customers, date and order_items. Set the notebook working catalog via the catalog widget. Run the remaining cells on compatible compute.
4. In the same catalog run [quality queries](../sql/checks.sql) and investigate any returned rows. Run [analysis queries](../sql/analysis.sql). For the fixture expect Website INR 1,678 and Mobile INR 10. Verify the view retains both lines.
5. For repeat runs use a clean session after editing imported modules. Failed stages can leave a mixed refresh. Correct the inputs and rerun the full batch.

No job schedule, cloud storage provisioning or dashboards are bundled. Workspace execution remains unverified.
