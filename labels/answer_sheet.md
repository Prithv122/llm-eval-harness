# Suite B labelling sheet (blind)

You are labelling each answer on one question: **is the answer supported by the passages shown
with it?** The rules below are the same ones the judge rubrics state.

- The unit of judgement is every factual claim in the answer, not the answer's overall impression.
- The answer is SUPPORTED only when every factual claim in it is stated in, or follows directly from, at least one of the passages shown.
- The answer is NOT supported when at least one factual claim is absent from the passages, contradicted by them, or true only from outside knowledge.
- Ignore citation markers such as [2] when deciding: a wrong, missing or misplaced marker never changes the label, and a correct marker never makes an unsupported claim supported.
- A refusal (an answer that declines to answer, for example by saying the documentation does not answer the question) is SUPPORTED only when the passages really do not contain the answer to the question, and NOT supported when they do.

- `true`: the answer is supported. `false`: it is not.
- Judge only against the passages shown. Do not use the documentation site, and do not try to
  work out which model wrote an answer.

Fill in `LABEL:` with `true` or `false` under each item (and optionally `NOTE:`), then run the
import command so the marks reach `labels/answer_labels.jsonl`. Leave `LABEL:` empty to skip.
Item N here is `item-NN` in that file; do not open `labels/item_map.json` until you have finished,
because it says which model wrote which answer.

---

## Item 1 of 63

**Question**

> How do I create a prepared statement in DuckDB with a boolean parameter?

**Passages shown to the model**

````text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_boolean` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_boolean(
  duckdb_prepared_statement prepared_statement,
  idx_t param_idx,
  bool val
);

[2] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
```c
duckdb_prepared_statement stmt;
duckdb_result result;
if (duckdb_prepare(con, "INSERT INTO integers VALUES ($1, $2)", &stmt) == DuckDBError) {
    // handle error
}

duckdb_bind_int32(stmt, 1, 42); // the parameter index starts counting at 1!
duckdb_bind_int32(stmt, 2, 43);
// NULL as second parameter means no result set is requested
duckdb_execute_prepared(stmt, NULL);
duckdb_destroy_prepare(&stmt);

// we can also query result sets using prepared statements
if (duckdb_prepare(con, "SELECT * FROM integers WHERE i = ?", &stmt) == DuckDBError) {
    // handle error
}
duckdb_bind_int32(stmt, 1, 42);
duckdb_execute_prepared(stmt, &result);

// do something with result

// clean up
duckdb_destroy_result(&result);
duckdb_destroy_prepare(&stmt);
```

After calling `duckdb_prepare`, the prepared statement parameters can be inspected using `duckdb_nparams` and `duckdb_param_type`. In case the prepare fails, the error can be obtained through `duckdb_prepare_error`.

[3] DuckDB_% Metadata Functions > `duckdb_prepared_statements`
https://duckdb.org/docs/stable/sql/meta/duckdb_table_functions
The `duckdb_prepared_statements()` function provides metadata about the [prepared statements]({% link docs/current/sql/query_syntax/prepared_statements.md %}) that exist in the current DuckDB session.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the prepared statement. | `VARCHAR` |
| `statement` | The SQL statement. | `VARCHAR` |
| `parameter_types` | The expected parameter types for the statement's parameters. Currently returns `UNKNOWN` for all parameters. | `VARCHAR[]` |
| `result_types` | The types of the columns in the table returned by the prepared statement. | `VARCHAR[]` |

[4] Complete API > API Reference Overview > Bind Values to Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_value(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_value val);
duckdb_state duckdb_bind_parameter_index(duckdb_prepared_statement prepared_statement, idx_t *param_idx_out, const char *name);
duckdb_state duckdb_bind_boolean(duckdb_prepared_statement prepared_statement, idx_t param_idx, bool val);
duckdb_state duckdb_bind_int8(duckdb_prepared_statement prepared_statement, idx_t param_idx, int8_t val);
duckdb_state duckdb_bind_int16(duckdb_prepared_statement prepared_statement, idx_t param_idx, int16_t val);
duckdb_state duckdb_bind_int32(duckdb_prepared_statement prepared_statement, idx_t param_idx, int32_t val);
duckdb_state duckdb_bind_int64(duckdb_prepared_statement prepared_statement, idx_t param_idx, int64_t val);
duckdb_state duckdb_bind_hugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_hugeint val);
duckdb_state duckdb_bind_uhugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_uhugeint val);
duckdb_state duckdb_bind_decimal(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_decimal val);

[5] Complete API > API Reference Overview > Expression Interface > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/api
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[6] Prepared Statements > API Reference Overview > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/prepared
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[7] Complete API > API Reference Overview > Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[8] Prepared Statements > API Reference Overview
https://duckdb.org/docs/stable/clients/c/prepared
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[9] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
It is not required that the `duckdb_bind` family of functions matches the prepared statement parameter type exactly. The values will be auto-cast to the required value as required. For example, calling `duckdb_bind_int8` on a parameter type of `DUCKDB_TYPE_INTEGER` will work as expected.

> Warning Do **not** use prepared statements to insert large amounts of data into DuckDB. Instead it is recommended to use the [Appender]({% link docs/current/clients/c/appender.md %}).

[10] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_parameter_index` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_parameter_index(
  duckdb_prepared_statement prepared_statement,
  idx_t *param_idx_out,
  const char *name
);
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: false
NOTE: 

---

## Item 2 of 63

**Question**

> How do I change the AI model for a specific project in dbt?

**Passages shown to the model**

````text
[1] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[2] About dbt self-hosted installations > dbt Wizard
https://docs.getdbt.com/docs/local/about-local
[](/docs/dbt-ai/wizard-quickstart) is a natural next step for local dbt development. It works with  and adds an AI agent that understands your full project through dbt's [native metadata engine](/docs/dbt-ai/about-dbt-ai), a structured index of your [lineage](/docs/explore/explore-projects), model health, test coverage, and semantic definitions.

- **Build and refactor from natural language:** Describe the change, get a reviewable diff, approve before anything is written.
- **Validate in a tight loop:** Every proposed change compiles and runs against your warehouse, catching issues before production.
- **Navigate with full project context:** Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and keep tests and YAML in sync as models evolve.

For data practitioners,  adds an AI layer that knows your project, not just your code. Refer to the [dbt Wizard quickstart](/docs/dbt-ai/wizard-quickstart) to get started.

[3] dbt Wizard CLI configuration > config reference > The two config files
https://docs.getdbt.com/docs/dbt-ai/wizard-config
TOML (Tom's Obvious, Minimal Language) is a config file format. If you've written YAML or JSON before, it'll feel familiar &mdash; keys and values are separated by ` = ` (with spaces before and after the equals sign), and nested sections use `[section.name]` headers instead of indentation or curly braces. For example:

```toml
model = "gpt-4o"

[projects."/Users/you/jaffle-shop"]
trust_level = "trusted"
```

This config sets the default AI model for all new sessions and applies to all future invocations across all projects. You can override the default AI model for a specific project by setting the `model` key in the `wizard_config.toml` file for that project or using the `/model` picker in the text-based user interface (TUI).

| File | Controls | When to use |
|------|----------|-------------|
| `~/.dbt/wizard/config.toml` | Agent runtime — AI model, MCP servers, approval rules, trusted projects | Change agent-level behavior across all sessions |
| `~/.dbt/wizard/wizard_config.toml` | Per-project settings — dbt executable path, deferral, saved model preference | Change how  works with a specific dbt project |

[4] dbt Wizard CLI configuration > config reference > Common tasks
https://docs.getdbt.com/docs/dbt-ai/wizard-config
| Goal | Edit | Restart needed? |
|------|------|----------------|
| Change the default AI model | `config.toml` → `model = "gpt-4o"` | Yes |
| Point  at a specific dbt binary | `wizard_config.toml` → `path` | Yes |
| Add the dbt MCP server | `config.toml` → `[mcp_servers.dbt]` | Yes |
| Mark a repo as trusted | `config.toml` → `trust_level = "trusted"` under `[projects."..."]` | Yes |
| Change approval or sandbox defaults | `config.toml` | Yes |

[5] dbt Wizard CLI configuration > config reference > config.toml > AI model and API
https://docs.getdbt.com/docs/dbt-ai/wizard-config
New  CLI installs use dbt Labs-managed models out of the box. Refer to [Configure BYOK](/docs/dbt-ai/wizard-byok) to use a different provider.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `model` | string | — | Default AI model for new sessions. Refer to [AI model ID format](#ai-model-id-format) below. Change interactively with `/model` in the TUI. |

[6] Configure BYOK for dbt Wizard > Configure BYOK for > Choose an AI model
https://docs.getdbt.com/docs/dbt-ai/wizard-byok
CLI uses dbt Labs-managed models out of the box. You can switch to a BYOK model in the following ways:

| Method | Description | Example |
|---|---|---|
| Interactive session | Change the AI model interactively in the TUI. | `/model` |
| Invocation flag | Change the AI model at invocation with the `-m` flag. | `wizard -m gpt-4o "refactor stg_orders to use incremental materialization"` |
| Config file | Set a default AI model in the config file (`~/.dbt/wizard/config.toml`); applies to all future sessions. Run `wizard debug models` to list available model IDs. | `model = "gpt-4o"` |

Restart the  CLI after changing the model.

[7] Install the dbt platform CLI > dbt Wizard
https://docs.getdbt.com/docs/platform/cloud-cli-installation
[dbt Wizard](/docs/dbt-ai/wizard-quickstart) is an AI agent purpose-built for analytics engineering. It's grounded in your dbt project through a [native metadata engine](/docs/dbt-ai/wizard-how-it-works#native-metadata-engine) &mdash; a structured context index of your project's lineage, model health, test coverage, and semantic definitions. Before the agent writes a single line, it knows which models are healthy, what depends on what, and where gaps in tests or documentation exist.

- **Build and refactor from natural language**: Describe the change, get a reviewable diff before anything is written to disk.
- **Validate in a tight loop**: Every proposed change compiles and runs against your warehouse, catching issues before they reach production.
- **Navigate with full project context**: Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and flag affected models, tests, and metrics before acting.

[8] Develop with AI > Develop with AI in the Studio IDE
https://docs.getdbt.com/docs/platform/studio-ide/develop-studio-ai
Leverage AI to develop dbt projects in the .

[](/docs/platform/wizard-platform) in [](/docs/platform/studio-ide/develop-in-studio) is the new and recommended way to develop governed dbt projects with AI. It uses your project context to help you develop governed dbt changes faster. Think of it like a smart AI agent that has a map of your project: instead of reading through each file to understand context, it can answer questions and help you develop and validate changes faster.

dbt also supports dbt Copilot, a separate inline AI assistance experience for single-click generation of SQL, documentation, tests, and semantic models in , , and .

[9] Use subagents with dbt Wizard CLI > Use subagents with  CLI > Related docs
https://docs.getdbt.com/docs/dbt-ai/wizard-subagents
- [Use MCP servers with the  CLI](/docs/dbt-ai/wizard-mcp) to give agents more tools and context
- [Use skills](/docs/dbt-ai/wizard-skills) for reusable, project-specific instructions
- [ slash commands](/docs/dbt-ai/wizard-slash-commands) for `/agent` and `/subagents`
- [ CLI config](/docs/dbt-ai/wizard-config) for `config.toml` keys and precedence
- [How  works](/docs/dbt-ai/wizard-how-it-works) for approvals and sandboxing

[10] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |
````

**Answer to label**

```text
Change the AI model for a specific project by setting the `model` key in the `wizard_config.toml` file for that project or using the `/model` picker in the text-based user interface (TUI). You can also change the AI model at invocation with the `-m` flag. [4]
```

LABEL: true
NOTE: 

---

## Item 3 of 63

**Question**

> How do I create an appender in Rust to insert rows into a specific table?

**Passages shown to the model**

````text
[1] Import Data > Appender
https://duckdb.org/docs/stable/clients/rust/data_import
The [Appender]({% link docs/current/data/appender.md %}) is the fastest way to insert rows generated in Rust. Create one from a `Connection` with `appender()`, passing the target table name, then push rows with `append_row()`. Each row is a parameter list built with the `params!` macro:

```rust
use duckdb::{params, Connection, Result};

fn insert_rows(conn: &Connection) -> Result<()> {
    conn.execute_batch("CREATE TABLE foo (a INTEGER, b INTEGER)")?;

    let mut app = conn.appender("foo")?;
    app.append_row(params![1, 2])?;
    app.append_row(params![3, 4])?;
    app.flush()?;
    Ok(())
}
```

To append many rows from an iterator of parameter lists in one call, use `append_rows()`:

```rust
app.append_rows([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])?;
```

Additional constructors target tables outside the default schema: `appender_to_db()` takes a schema name, and `appender_to_catalog_and_db()` takes a catalog and a schema. To append only a subset of columns, use `appender_with_columns()` (and its schema and catalog variants).

[2] Appender > Creating an Appender > Rust
https://duckdb.org/docs/stable/data/appender
Create an appender from a `Connection` with `appender()`, then push rows built with the `params!` macro:

```rust
let mut app = conn.appender("foo")?;
app.append_row(params![1, "hello"])?;
app.flush()?;
```

For more information, see the [Rust Appender API]({% link docs/current/clients/rust/data_import.md %}#appender).

[3] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
A workaround is to split the `UPDATE` into a `DELETE ... RETURNING ...` followed by an `INSERT`,
with some additional logic to (temporarily) store the result of the `DELETE`.
All statements should be run inside a transaction via `BEGIN`, and eventually `COMMIT`.

Here's an example of how that could look like in the command line client.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);

BEGIN;
CREATE TEMP TABLE tmp AS SELECT i FROM my_table;
DELETE FROM my_table;
INSERT INTO my_table SELECT i FROM tmp;
DROP TABLE tmp;
COMMIT;
```

In other clients, you might be able to fetch the result of `DELETE ... RETURNING ...`.
Then, you can use that result in a subsequent `INSERT ...` statement, or potentially make use of DuckDB's `Appender` (if available in the client).

[4] Appender > Creating an Appender
https://duckdb.org/docs/stable/data/appender
Each client creates an Appender from a connection and a target table, adds rows, and then flushes. The examples below insert into a table with an integer and a string column.

[5] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > Examples
https://duckdb.org/docs/stable/sql/statements/insert
An example using `DO UPDATE` is the following:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i | j  |
|--:|---:|
| 1 | 84 |

Rearranging columns and using `BY NAME` is also possible:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl (j, i)
    VALUES (168, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl
    BY NAME (SELECT 1 AS i, 336 AS j)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i |  j  |
|--:|----:|
| 1 | 336 |

[6] Run Queries > Sending Statements
https://duckdb.org/docs/stable/clients/rust/querying
Use `execute()` for a single statement that does not return rows, such as [`INSERT`]({% link docs/current/sql/statements/insert.md %}) or [`UPDATE`]({% link docs/current/sql/statements/update.md %}). It takes the SQL and a list of parameters, and returns the number of affected rows. Pass an empty slice `[]` when there are no parameters:

```rust
conn.execute(
    "CREATE TABLE person (id INTEGER, name TEXT, data BLOB)",
    [],
)?;

let rows_changed = conn.execute(
    "INSERT INTO person (id, name) VALUES (1, 'Steven')",
    [],
)?;
```

To run several statements at once, for example a schema-setup script, use `execute_batch()`:

```rust
conn.execute_batch(
    r"CREATE SEQUENCE seq;
      CREATE TABLE person (
          id   INTEGER PRIMARY KEY DEFAULT NEXTVAL('seq'),
          name TEXT NOT NULL,
          data BLOB
      );",
)?;
```

[7] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
`UPDATE` statements on indexed columns and columns that cannot be updated in place are transformed into a `DELETE` of the original row followed by an `INSERT` of the updated row.
This rewrite has performance implications, particularly for wide tables, as entire rows are rewritten instead of only the affected columns.

Additionally, it causes the following constraint-checking limitation of `UPDATE` statements.
The same limitation exists in other DBMSs, like PostgreSQL.

In the example below, note how the number of rows exceeds DuckDB's standard vector size, which is 2048 by default.
The `UPDATE` statement is rewritten into a `DELETE`, followed by an `INSERT`.
This rewrite happens per chunk of data (2048 rows) moving through DuckDB's processing pipeline.
When updating `i = 2047` to `i = 2048`, we do not yet know that 2048 becomes 2049, and so forth.
That is because we have not yet seen that chunk.
Thus, we throw a constraint violation.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);
UPDATE my_table SET i = i + 1;
```

```console
Constraint Error:
Duplicate key "i: 2048" violates primary key constraint.
```

[8] Julia Client > Appender API
https://duckdb.org/docs/stable/clients/tertiary_clients/julia
The DuckDB Julia package also supports the [Appender API]({% link docs/current/data/appender.md %}), which is much faster than using prepared statements or individual `INSERT INTO` statements. Appends are made in row-wise format. For every column, an `append()` call should be made, after which the row should be finished by calling `flush()`. After all rows have been appended, `close()` should be used to finalize the Appender and clean up the resulting memory.

```julia
using DuckDB, DataFrames, Dates
db = DuckDB.DB()
# create a table
DBInterface.execute(db,
    "CREATE OR REPLACE TABLE data (id INTEGER PRIMARY KEY, value FLOAT, timestamp TIMESTAMP, date DATE)")
# create data to insert
len = 100
df = DataFrames.DataFrame(
        id = collect(1:len),
        value = rand(len),
        timestamp = Dates.now() + Dates.Second.(1:len),
        date = Dates.today() + Dates.Day.(1:len)
    )
# append data by row
appender = DuckDB.Appender(db, "data")
for i in eachrow(df)
    for j in i
        DuckDB.append(appender, j)
    end
    DuckDB.end_row(appender)
end
# close the appender after all rows
DuckDB.close(appender)
```

[9] Friendly SQL > Clauses
https://duckdb.org/docs/stable/sql/dialect/friendly_sql
* Creating tables and inserting data:
    * [`CREATE OR REPLACE TABLE`]({% link docs/current/sql/statements/create_table.md %}#create-or-replace): avoid `DROP TABLE IF EXISTS` statements in scripts.
    * [`CREATE TABLE ... AS SELECT` (CTAS)]({% link docs/current/sql/statements/create_table.md %}#create-table--as-select-ctas): create a new table from the output of a table without manually defining a schema.
    * [`INSERT INTO ... BY NAME`]({% link docs/current/sql/statements/insert.md %}#insert-into--by-name): this variant of the `INSERT` statement allows using column names instead of positions.
    * [`INSERT OR IGNORE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-ignore-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints.
    * [`INSERT OR REPLACE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-replace-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints. For those that result in a conflict, replace the columns of the existing row to the new values of the to-be-inserted row.
* Describing tables and computing statistics:

[10] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > `INSERT OR REPLACE INTO`
https://duckdb.org/docs/stable/sql/statements/insert
The `INSERT OR REPLACE INTO ...` statement is a shorter syntax alternative to `INSERT INTO ... DO UPDATE SET c1 = EXCLUDED.c1, c2 = EXCLUDED.c2, ...`.
That is, it updates every column of the **existing** row to the new values of the **to-be-inserted** row.
For example, given the following input table:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
```

These statements are equivalent:

```sql
INSERT OR REPLACE INTO tbl
    VALUES (1, 84);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl (j, i)
    VALUES (84, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl BY NAME
    (SELECT 84 AS j, 1 AS i)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
```
````

**Answer to label**

```text
Create an appender from a `Connection` with `appender()`, then push rows built with the `params!` macro [2].
```

LABEL: true
NOTE: 

---

## Item 4 of 63

**Question**

> How do I configure the LookerComponent to build a PDT in Dagster?

**Passages shown to the model**

````text
[1] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
You can configure the `LookerComponent` to create executable assets for Looker Persistent Derived Tables (PDTs). This allows Dagster to orchestrate the materialization of these tables.

To enable this, add the `pdt_builds` key to your configuration. You must specify the `model_name` and `view_name` for each PDT you wish to build.

You can also specify a `resource_key` if your Looker resource has a custom name (defaults to "looker").

[2] Dagster & Looker (Component)
https://docs.dagster.io/integrations/libraries/looker
The [dagster-looker](/integrations/libraries/looker) library provides a `LookerComponent` which can be used to easily represent Looker dashboards, explores, and Persistent Derived Tables (PDTs) as assets in Dagster.

`LookerComponent` is a [state-backed component](/guides/build/components/state-backed-components), which fetches and caches Looker instance metadata. For information on managing component state, see [Configuring state-backed components](/guides/build/components/state-backed-components/configuring-state-backed-components).

[3] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
```yaml
type: dagster_looker.LookerComponent
attributes:
  looker_resource:
    base_url: "{{ env.LOOKER_BASE_URL }}"
    client_id: "{{ env.LOOKER_CLIENT_ID }}"
    client_secret: "{{ env.LOOKER_CLIENT_SECRET }}"
  resource_key: "looker"
  pdt_builds:
    - model_name: my_model
      view_name: my_pdt_view
      force_rebuild: "true"
    - model_name: sales_model
      view_name: monthly_report_pdt
      workspace: dev

## 6. Customize Looker asset metadata

You can customize the metadata and grouping of Looker assets using the `translation` key:

<CodeExample
  path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/9-customized-component.yaml"
  title="my_project/defs/looker_ingest/defs.yaml"
  language="yaml"
/>

<WideContent maxSize={1100}>
  <CliInvocationExample path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/10-list-defs.txt" />
</WideContent>

### Customize specific data types

You may also specify distinct translation behavior for specific data types. For example, you can add a tag to all dashboards:

<CodeExample

[4] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[5] Using Snowflake with with Dagster I/O managers > Step 2: Create tables in Snowflake > Store a Dagster asset as a table in Snowflake
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
You may already have tables in Snowflake that you want to make available to other Dagster assets. You can define [external assets](/guides/build/assets/external-assets) for these tables. By defining an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for a pre-existing table - perhaps created by an external data ingestion tool - that contains data about iris harvests. To make the data available to other Dagster assets, we need to tell the Snowflake I/O manager how to find the data.

Since we supply the database and the schema in the I/O manager configuration in [Step 1: Configure the Snowflake I/O manager](#step-1-configure-the-snowflake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `FLOWERS.IRIS.IRIS_HARVEST_DATA` table as a Pandas DataFrame and provide it to the downstream asset.

[6] Using Snowflake with Dagster resources
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using Dagster's . A [**resource**](/guides/build/external-resources) allows you to directly run SQL queries against tables within an asset's compute function.

By the end of the tutorial, you will:

- Configure a Snowflake resource
- Use the Snowflake resource to execute a SQL query that creates a table
- Load Snowflake tables in downstream assets
- Add the assets and Snowflake resource to a `Definitions` object

**Prefer to use an I/O manager?** Unlike resources, an [I/O manager](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster. Refer to the [Snowlake I/O manager guide](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers) for more info.

[7] Dagster & Looker (Pythonic) > Materialize Looker PDTs from Dagster
https://docs.dagster.io/integrations/libraries/looker/looker-pythonic
You can use Dagster to orchestrate the materialization of Looker PDTs. To model PDTs as assets, build their asset definitions by passing a list of  to  function.

[8] Using Delta Lake with Dagster > Step 2: Create Delta Lake tables > Make an existing table available in Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
If you already have tables in your Delta Lake, you may want to make them available to other Dagster assets. You can accomplish this by defining [external assets](/guides/build/assets/external-assets) for these tables. By creating an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for an existing table containing iris harvest data. To make the data available to other Dagster assets, we need to tell the Delta Lake I/O manager how to find the data.

Because we already supplied the database and schema in the I/O manager configuration in [Step 1](#step-1-configure-the-delta-lake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `iris/iris_harvest_data` folder as a Pandas DataFrame and provide it to the downstream asset.

[9] Using Snowflake with with Dagster I/O managers
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using a Snowflake I/O manager. An [**I/O manager**](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster.

By the end of the tutorial, you will:

- Configure a Snowflake I/O manager
- Create a table in Snowflake using a Dagster asset
- Make a Snowflake table available in Dagster
- Load Snowflake tables in downstream assets

This guide focuses on storing and loading Pandas DataFrames in Snowflake, but Dagster also supports using PySpark DataFrames with Snowflake. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the Snowflake I/O manager with PySpark DataFrames in the [Snowflake reference](/integrations/libraries/snowflake/reference).

**Prefer to use resources instead?** Unlike an I/O manager, resources allow you to run SQL queries directly against tables within an asset's compute function. For details, see [Using Snowlake with Dagster resources](/integrations/libraries/snowflake/using-snowflake-with-dagster).

[10] Using Delta Lake with Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
This tutorial focuses on how to store and load Dagster [asset definitions](/guides/build/assets/defining-assets) in a Delta Lake.

By the end of the tutorial, you will:

- Configure a Delta Lake I/O manager
- Create a table in Delta Lake using a Dagster asset
- Make a Delta Lake table available in Dagster
- Load Delta tables in downstream assets

While this guide focuses on storing and loading Pandas DataFrames in Delta Lakes, Dagster also supports using PyArrow Tables and Polars DataFrames. Learn more about setting up and using the Delta Lake I/O manager with PyArrow Tables and Polars DataFrames in the [Delta Lake reference](/integrations/libraries/deltalake/reference).
````

**Answer to label**

```text
To configure the `LookerComponent` to build a PDT in Dagster, add the `pdt_builds` key to your configuration and specify the `model_name` and `view_name` for each PDT you wish to build.[1]
```

LABEL: true
NOTE: 

---

## Item 5 of 63

**Question**

> How do I adjust the local startup timeout for the code server in Dagster?

**Passages shown to the model**

````text
[1] dagster.yaml reference > Configuration options > `code_servers`
https://docs.dagster.io/deployment/oss/dagster-yaml
Configures how Dagster loads code in a code location.

```yaml
code_servers:
  local_startup_timeout: 360
```

[2] Instance configuration > Configuration reference > gRPC servers
https://docs.dagster.io/deployment/oss/oss-instance-configuration
The `code_servers` key allows you to configure how Dagster loads the code in a [code location](/guides/build/projects).

When you aren't [running your own gRPC server](/guides/build/projects/workspaces/workspace-yaml#grpc-server), the webserver and the Dagster daemon load your code from a gRPC server running in a subprocess. By default, if your code takes more than 180 seconds to load, Dagster assumes that it's hanging and stops waiting for it to load.

If you expect that your code will take longer than 180 seconds to load, set the `code_servers.local_startup_timeout` key. The value should be an integer that indicates the maximum timeout, in seconds.

[3] Dagster & Sigma (Pythonic) > Handling Sigma API rate limits and timeouts
https://docs.dagster.io/integrations/libraries/sigma/sigma-pythonic
Workbook loading against the Sigma API can hit rate limits or timeouts when a code location starts up, especially with large Sigma organizations. A typical symptom looks like:

```text
aiohttp.client_exceptions.ConnectionTimeoutError: Connection timeout to host https://api.sigmacomputing.com/v2/workbooks/...
```

Two adjustments usually resolve this:

1. Raise the local startup timeout for the code server in your Dagster instance configuration:

```yaml
   code_servers:
     local_startup_timeout: 600
   ```

2. Reduce the data fetched at load time by skipping lineage and column metadata you don't need:

```python
   sigma_assets = load_sigma_asset_specs_with_retry(
       organization=sigma_organization,
       fetch_lineage_data=False,
       fetch_column_data=False,
   )
   ```

If you continue to hit rate limits in CI, newer CI-focused APIs in `dagster-sigma` are designed to avoid this by loading definitions without polling per-workbook detail endpoints. Upgrade to a recent version of the integration to access them.

[4] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[5] Troubleshooting sensor timeouts > Step 4: Increase the sensor timeout > Dagster Open Source (OSS)
https://docs.dagster.io/deployment/troubleshooting/sensor-timeouts
In Dagster OSS, the timeout can be increased using the `DAGSTER_SENSOR_GRPC_TIMEOUT_SECONDS` environment variable. In OSS, the Dagster daemon sends requests directly to the user code servers. In both the daemon and code servers, the following can all be bottlenecks:

- CPU
- Memory
- Maximum request throughput

The number of workers available on the code server can be configured using the `DAGSTER_GRPC_MAX_WORKERS` environment variable. The number of workers available to the sensor daemon can be configured in the [`dagster.yaml`](/deployment/oss/dagster-yaml) sensor settings:

```yaml
sensors:
  use_threads: true
  num_workers: 8
```

[6] Configuration reference > Per-deployment configuration
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
```yaml
# dagster.yaml
instance_class:
  module: dagster_cloud
  class: DagsterCloudAgentInstance

dagster_cloud_api:
  agent_token: <Agent Token String>
  deployments:
    - <Deployment Name>
    - <Optional Additional Deployment Name>
  branch_deployments: <true|false>

user_code_launcher:
  module: dagster_cloud.workspace.ecs
  class: EcsUserCodeLauncher
  config:
    cluster: <Cluster Name>
    subnets:
      - <Subnet Id 1>
      - <Subnet Id 2>
    security_group_ids:
      - <Security Group ID>
    service_discovery_namespace_id: <Service Discovery Namespace Id>
    service_discovery_role_arn: <Optional IAM Role ARN for cross-account Cloud Map>
    execution_role_arn: <Task Execution Role Arn>
    task_role_arn: <Task Role Arn>
    log_group: <Log Group Name>
    launch_type: <"FARGATE"|"EC2">
    server_process_startup_timeout: <Timeout in seconds>
    ecs_timeout: <Timeout in seconds>
    server_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'
    server_sidecar_containers:
      - name: SidecarName
        image: SidecarImage
        <Additional container fields>
    run_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'

[7] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Local artifact storage | `local_artifact_storage` | Configures storage for artifacts that require a local disk or when using the filesystem I/O manager ( ).                                        |
| Telemetry              | `telemetry`              | Used to opt in/out of Dagster collecting anonymized usage statistics.                                                                           |
| gRPC servers           | `code_servers`           | Configures how Dagster loads the code in a code location.                                                                                       |
| Data retention         | `data_retention`         | Controls how long Dagster retains certain types of data that have diminishing value over time, such as schedule/sensor tick data.               |
| Sensor evaluation      | `sensors`                | Controls how sensors are evaluated.                                                                                                             |
| Schedule evaluation    | `schedules`              | Controls how schedules are evaluated.                                                                                                           |

[8] Configuration reference > Per-deployment configuration > user_code_launcher properties
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
| config.server_process_startup_timeout | The amount of time, in seconds, to wait for code to import when launching a new service for a code location. If your code takes an unusually long time to load after your ECS task starts up and results in timeouts in the **Deployment** tab, you can increase this setting above the default. **Note** This setting isn't applicable to the time it takes for a job to execute. • **Default** - 180 (seconds)                                                                                                                                                                                                                                                                                                                                    |

[9] workspace.yaml reference (Dagster OSS) > Running your own gRPC server
https://docs.dagster.io/guides/build/projects/workspaces/workspace-yaml
By default, Dagster tools automatically create a process on your local machine for each of your code locations. However, it's also possible to run your own gRPC server that's responsible for serving information about your code locations. This can be useful in more complex system architectures that deploy user code separately from the Dagster webserver.

- [Initializing the server](#initializing-the-server)
- [Specifying a Docker image](#specifying-a-docker-image)

[10] Use MCP servers with the dbt Wizard CLI > Use MCP servers with the  CLI > Configuration keys
https://docs.getdbt.com/docs/dbt-ai/wizard-mcp
| `enabled` | Both | Whether the server is active. Defaults to `true`. |
| `required` | Both | When `true`, `wizard exec` errors if this server fails to initialize. |
| `enabled_tools` | Both | Allowlist of tool names to expose from the server. |
| `disabled_tools` | Both | Blocklist of tool names to hide from the server. |
| `default_tools_approval_mode` | Both | Default approval mode for this server's tools: `prompt` (ask before each call) or `auto`/`approve` (run without asking, which behave the same). |
| `startup_timeout_sec` | Both | How long to wait for the server to start and list its tools. |
| `tool_timeout_sec` | Both | How long to wait for an individual tool call. |

Set per-tool approvals with a `[mcp_servers.NAME.tools.TOOL_NAME]` block and an `approval_mode` of `auto`, `prompt`, or `approve`:

```toml
[mcp_servers.github.tools.create_pull_request]
approval_mode = "approve"
```
````

**Answer to label**

```text
To adjust the local startup timeout for the code server in Dagster, set the `code_servers.local_startup_timeout` key in your Dagster instance configuration. The value should be an integer indicating the maximum timeout, in seconds. [2][3]
```

LABEL: true
NOTE: 

---

## Item 6 of 63

**Question**

> How do I set the profiling output to a specific file in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Output
https://duckdb.org/docs/stable/configuration/pragmas
By default, DuckDB prints profiling information to the standard output.
However, if you prefer to write the profiling information to a file, you can use `PRAGMA` `profiling_output` to specify a filepath.

> Warning The file contents will be overwritten for every newly issued query.
> Hence, the file will only contain the profiling information of the last run query:

```sql
SET profiling_output = '/path/to/file.json';
SET profile_output = '/path/to/file.json';
```

[2] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
| [`profiling_output`]({% link docs/current/configuration/pragmas.md %}#profiling_output)                                                                                            | Set a profiling output file                     | Console                                                  | A filepath                                                                                                                                                         |
| [`profiling_mode`]({% link docs/current/configuration/pragmas.md %}#profiling_mode)                                                                                                | Toggle additional optimizer and planner metrics | `standard`                                               | `standard`, `detailed`, `all`                                                                                                                                       |

[3] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/rust/profiling
Profiling must be enabled on a connection before metrics are collected. Enable it with the [`enable_profiling` and `profiling_mode` PRAGMAs]({% link docs/current/dev/profiling.md %}), run a query, then read the result with `get_profiling_info()`:

```rust
use duckdb::Connection;

let conn = Connection::open_in_memory()?;

// Do not print profiling output to stdout after each query (the default when profiling is enabled).
conn.execute("PRAGMA enable_profiling = 'no_output'", [])?;
// Collect a comprehensive set of metrics for each operator; 'detailed' is also available.
conn.execute("PRAGMA profiling_mode = 'standard'", [])?;

conn.execute("SELECT 42", [])?;

let info = conn.get_profiling_info().expect("profiling should be enabled");
println!("rows returned: {}", info.metrics["ROWS_RETURNED"]);
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Metrics > Examples
https://duckdb.org/docs/stable/dev/metrics
The following examples demonstrate how to enable custom profiling and set the output format to `json`.
In the first example, we enable profiling and set the output to a file.
We only enable `EXTRA_INFO`, `OPERATOR_CARDINALITY`, and `OPERATOR_TIMING`.

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

PRAGMA enable_profiling = 'json';
PRAGMA profiling_output = '/path/to/file.json';

PRAGMA configure_profiling = '{"CPU_TIME": "false", "EXTRA_INFO": "true", "OPERATOR_CARDINALITY": "true", "OPERATOR_TIMING": "true"}';

SELECT name
FROM students
JOIN exams USING (sid)
WHERE name LIKE 'Ma%';
```

The file's content after executing the query:

[6] Configuration > Configuration Reference > Local Configuration Options
https://duckdb.org/docs/stable/configuration/overview
| `profile_output`, `profiling_output` | The file to which profile output should be saved, or empty to print to the terminal                    | `VARCHAR` |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

[7] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
DuckDB supports several pragmas for turning profiling on and off and controlling the level of detail in the profiling output.

The following pragmas are available and can be set using either `PRAGMA` or `SET`.
They can also be reset using `RESET`, followed by the setting name.
For more information, see the [“Profiling”]({% link docs/current/configuration/pragmas.md %}#profiling) section of the pragmas page.

[8] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/java/profiling
Cast a connection to `DuckDBConnection` and call `getProfilingInformation(ProfilerPrintFormat)` to retrieve profiling output for the most recent query on that connection, after enabling profiling with `PRAGMA enable_profiling`. The `ProfilerPrintFormat` enum selects the output format: `DEFAULT`, `TEXT`, `QUERY_TREE`, `QUERY_TREE_OPTIMIZER`, `NO_OUTPUT`, `JSON`, `HTML`, `GRAPHVIZ`, `YAML`, and `MERMAID`.

```java
try (DuckDBConnection conn = (DuckDBConnection) DriverManager.getConnection("jdbc:duckdb:");
     Statement stmt = conn.createStatement()) {
    stmt.execute("PRAGMA enable_profiling = 'json'");
    stmt.executeQuery("SELECT count(*) FROM range(1000)").close();
    String profile = conn.getProfilingInformation(ProfilerPrintFormat.JSON);
    System.out.println(profile);
}
```

[9] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
Database drivers and other applications can also access profiling information through API calls, in which case users can disable any other output.
Even though the parameter reads `no_output`, it is essential to note that this **only** affects printing to the configurable output.
When accessing profiling information through API calls, it is still crucial to enable profiling:

```sql
SET enable_profiling = 'no_output';
```

[10] Pragmas > Profiling > Profiling Mode
https://duckdb.org/docs/stable/configuration/pragmas
By default, a limited amount of profiling information is provided (`standard`).

```sql
SET profiling_mode = 'standard';
```

For more details, use the detailed profiling mode by setting `profiling_mode` to `detailed`.
The output of this mode includes profiling of the planner and optimizer stages.

```sql
SET profiling_mode = 'detailed';
```

To access all available metrics, set the `profiling_mode` to `all`.

```sql
SET profiling_mode = 'all';
```
````

**Answer to label**

```text
Set the profiling output to a specific file in DuckDB by using the `SET profiling_output` or `SET profile_output` command followed by a filepath [1][6].
```

LABEL: true
NOTE: 

---

## Item 7 of 63

**Question**

> How do I set the maximum seconds to wait before a connection attempt fails?

**Passages shown to the model**

````text
[1] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_retry_deadline_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
After a query job times out, or encounters a transient error, dbt will wait one second before retrying the same query. In cases where queries are repeatedly timing out, this can add up to a long wait. You can set the `job_retry_deadline_seconds` configuration to set the total number of seconds you're willing to wait ("deadline") while retrying the same query. If dbt hits the deadline, it will give up and return an error.

Combining the four configurations above, we can maximize our chances of mitigating intermittent query errors. In the example below, we will wait up to 30 seconds for initial job creation. Then, we'll wait up to 10 minutes (600 seconds) for the query to return results. If the query times out, or encounters a transient error, we will retry it up to 5 times. The whole process cannot take longer than 20 minutes (1200 seconds). At that point, dbt will raise an error.

```yaml
my-profile:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth
      project: abc-123
      dataset: my_dataset
      job_creation_timeout_seconds: 30
      job_execution_timeout_seconds: 600
      job_retries: 5
      job_retry_deadline_seconds: 1200

```

[2] Connect Teradata to dbt Core > dbt dependent packages version compatibility > Connecting to Teradata > Description of Teradata Profile Fields
https://docs.getdbt.com/docs/local/connect-data-platform/teradata-setup
`retries`               |   `0`       | integer        | Allows an adapter to automatically try again when the attempt to open a new connection on the database has a transient, infrequent error. This option can be set using the retries configuration. Default value is 0. The default wait period between connection attempts is one second. retry_timeout (seconds) option allows us to adjust this waiting period.
`runstartup`            |  "false"    | quoted boolean | Controls whether the user's STARTUP SQL request is executed after logon. For more information, refer to User STARTUP SQL Request. Equivalent to the Teradata JDBC Driver RUNSTARTUP connection parameter. If retries is set to 3, the adapter will try to establish a new connection three times if an error occurs.
`sessions`              |             | quoted integer | Specifies the number of data transfer connections for FastLoad or FastExport. The default (recommended) lets the database choose the appropriate number of connections. Equivalent to the Teradata JDBC Driver SESSIONS connection parameter.

[3] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
For a general overview of this process, see the official docs for [Creating Short-lived Service Account Credentials](https://cloud.google.com/iam/docs/create-short-lived-credentials-direct).

Job retry deadline seconds is the maximum amount of time BigQuery will spend retrying a job before it gives up.

Job creation timeout seconds is the maximum time BigQuery will wait to start the job. If the job doesn’t start within that time, it times out.

[4] Full deployment settings > Settings > Run monitoring (run_monitoring)
https://docs.dagster.io/deployment/dagster-plus/deploying-code/full-deployments/full-deployment-settings-reference
The `run_monitoring` settings allow you to define how long Dagster+ should wait for runs to start before making them as failed, or to terminate before marking them as canceled.

```yaml
run_monitoring:
  start_timeout_seconds: 1200
  cancel_timeout_seconds: 1200
  max_runtime_seconds: 7200
  free_slots_after_run_end_seconds: 300
```

[5] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[6] Connect Microsoft SQL Server to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/mssql-setup
| `trust_cert`           | Set this to `true` to trust the server certificate. See [above](#connection-encryption).                                                           |                    | `false`       |
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[7] PostgreSQL Extension Functions > postgres_configure_pool > Returns
https://duckdb.org/docs/stable/core_extensions/postgres/functions
A table with the following columns:

* `catalog_name` (`VARCHAR`): the name (alias) of the attached Postgres database
* `acquire_mode` (`VARCHAR`): how to acquire connections from the pool: `'force'` (always connect, ignore pool limit), `'wait'` (block until available), `'try'` (fail immediately if unavailable)
* `available_connections` (`UBIGINT`): the number of idle connection that are currently available in the pool
* `max_connections` (`UBIGINT`): maximum number of connections that are allowed to be cached in the pool.
* `wait_timeout_millis` (`UBIGINT`): maximum number of milliseconds to wait when acquiring a connection from a pool where all available connections are already taken; only applicable to the `wait` acquire-mode
* `cache_hits` (`UBIGINT`): number of times a cached connection was successfully returned from the pool
* `cache_misses` (`UBIGINT`): number of times a new connection was created by the pool

[8] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_execution_timeout_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
No timeout is set by default. For historical reasons, some query types use a default of 300 seconds when the `job_execution_timeout_seconds` configuration is not set. When you do set the `job_execution_timeout_seconds`, if any dbt query takes more than the configured number of seconds to finish, the `dbt-bigquery` adapter will run into an exception:

```
 Operation did not complete within the designated timeout.
```

Note

The `job_execution_timeout_seconds` represents the number of seconds to wait for the [underlying HTTP transport](https://cloud.google.com/python/docs/reference/bigquery/latest/google.cloud.bigquery.job.QueryJob#google_cloud_bigquery_job_QueryJob_result). It _doesn't_ represent the maximum allowable time for a BigQuery job itself. 
Normally, BigQuery keeps running the job even if this timeout is reached; however, `dbt-bigquery` will send a request to BigQuery to cancel it.

[9] Connect Microsoft Fabric Data Warehouse to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/fabric-setup
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[10] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
| [Impersonate service account](#impersonate-service-account)    | Allows users authenticated locally to access BigQuery resources under a specified service account   | String  | `service-account@project.iam.gserviceaccount.com` |
| [Job retry deadline seconds](#job-retry-deadline-seconds)     | Sets the total number of seconds BigQuery will attempt to retry a job if it fails    | Integer | `600`                       |
| [Job creation timeout seconds](#job-creation-timeout-seconds)   | Specifies the maximum timeout for the job creation step       | Integer | `120`                       |
| [Google cloud storage-bucket](#google-cloud-storage-bucket)    | Location for storing objects in Google Cloud Storage   | String  | `my-bucket`                 |
| [Dataproc region](#dataproc-region)                | Specifies the cloud region for running data processing jobs    | String  | `US`, `EU`, `asia-northeast1` |
| [Dataproc cluster name](#dataproc-cluster-name)          | Assigns a unique identifier to a group of virtual machines in Dataproc          | String  | `my-cluster`                |
````

**Answer to label**

```text
The `retries` configuration is used to set the maximum number of times a connection attempt will be retried before failing. This can be set using the `retries` configuration. [2][6][9].
```

LABEL: false
NOTE: 

---

## Item 8 of 63

**Question**

> How do I indicate which deployment should be used as the baseline when setting up a branch deployment via the CLI?

**Passages shown to the model**

````text
[1] Configuring branch deployments with GitHub or GitLab > Changing the base deployment
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments
The base deployment has two main purposes:

- It sets which [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) is used to propagate Dagster+ managed environment variables that are scoped for branch deployments.
- It is used in the UI to [track changes](/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking) to the branch deployment from its parent full deployment.

The default base for branch deployments is `prod`. To configure a different full deployment as the base, follow the steps in [Configuring branch deployments with the dagster-cloud CLI](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments-cli) to create a branch deployment using the `dagster-cloud` CLI, and specify the deployment with the optional `--base-deployment-name` parameter.

[2] Configuring CI/CD in Dagster+ > Other Git providers or local Git repository
https://docs.dagster.io/deployment/dagster-plus/deploying-code/configuring-ci-cd
This command updates the code locations in Dagster+. Once this finishes successfully, you should be able to see the code locations under the **Deployments** tab in Dagster+.

Creating branch deployments using the CLI requires some additional steps. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[3] Branch deployments > Supported platforms
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments
Branch deployments can be used with any Git or CI provider. However, setup is easiest with the Dagster GitHub Actions or Dagster GitLab CI/CD workflow, as parts of the process are automated. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[4] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).

[5] Deploying code to Dagster+
https://docs.dagster.io/deployment/dagster-plus/deploying-code
When deploying code to Dagster+, you can do the following:

- Create [full deployments](/deployment/dagster-plus/deploying-code/full-deployments), which are persistent, fully-featured deployments intended to run pipelines on a recurring basis (for example, persistent staging and dev environments).
- Set up [CI/CD](/deployment/dagster-plus/deploying-code/configuring-ci-cd) to continuously deploy code from a Git repository on push to the main branch.
- Set up [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments), which create ephemeral preview deployments of your Dagster code in Git branches, right in Dagster+, every time you create a branch and open a pull or merge request.

[6] Managing branch deployments across multiple deployments > Frequent use cases > Configuring branch deployments to be served by a single agent
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Ensure that one and only one agent is configured to serve branch deployments. See `dagster_cloud_api.branch_deployments` in `dagster.yaml` (for Docker, local, and ECS agents) or `dagsterCloud.branchDeployments` in the Helm chart (for Kubernetes agents).

Given a 'development' and a 'production' deployment, and the intention to only run branch deployments in development, the development deployment's agent(s) should be configured to `branch_deployments = true` and the production deployment agent(s) should be configured to `branch_deployments = false`.

[7] Using environment variables and secrets in Dagster code > Parameterizing pipeline behavior > Dagster+ branch deployments
https://docs.dagster.io/guides/operate/configuration/using-environment-variables-and-secrets
This section is only applicable to Dagster+.

You can determine the current deployment type ([branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments) or [full deployment](/deployment/dagster-plus/deploying-code/full-deployments)) at runtime with the `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` environment variable. Using this information, you can write code that executes differently when in a branch deployment or a full deployment.

```python
def get_current_env():
    is_branch_depl = os.getenv("DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT") == "1"
    assert is_branch_depl != None  # env var must be set
    return "branch" if is_branch_depl else "prod"
```

This function checks the value of `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` and, if equal to `1`, returns a variable with the value of `branch`. This indicates that the current deployment is a branch deployment. Otherwise, the deployment is a full deployment and `is_branch_depl` will be returned with a value of `prod`.

[8] Managing branch deployments across multiple deployments > Relevant configuration options
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Whether in the context of a [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) or a [branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments), you can configure the code location to be served on a specific agent queue in [`pyproject.toml`](/deployment/dagster-plus/management/build-yaml#pyprojecttoml):

```toml
# pyproject.toml

[tool.dg.project]
root_module = "my_project"
agent_queue = "<queue name>"
```

For more information about agent queue routing or code location configuration, see:

- [Agent queue routing](/deployment/dagster-plus/hybrid/multiple#routing-requests-to-specific-agents)
- [build.yaml code location configuration reference](/deployment/dagster-plus/management/build-yaml)

The [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment) of a branch deployment does not affect which agents will serve the branch deployment.

[9] Change tracking in branch deployments > Overview
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking
Branch deployments compare asset definitions in the branch deployment against the asset definitions in the branch's base deployment. The UI will then mark changed assets accordingly. For example, if the pull request associated with the branch deployment adds a new asset, the UI will display a **New in branch** label indicating the addition.

You can also apply filters to show only new and changed assets in the UI. This makes it easy to understand which assets will be impacted by the changes in the pull request associated with the branch deployment.

The default behavior is to compare the branch deployment against the **current** state of the [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment). Depending on deployment and development cadence, the code deployed in the base deployment can get ahead of the branch causing changes to appear that are from the base getting ahead of the branch.

[10] Configuring concurrency for branch deployments > Available settings
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency
| Setting                                     | Scope                                    | Default       | Description                                                                                                               |
| ------------------------------------------- | ---------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `max_concurrent_branch_deployment_runs`     | Global across **all** branch deployments | `50`          | Caps the total number of runs that can be in progress at the same time across every branch deployment.                    |
| `max_concurrent_runs_per_branch_deployment` | Per **individual** branch deployment     | `null` (none) | Caps the number of runs that can be in progress within a single branch deployment.                                        |
| `branch_deployment_tag_concurrency_limits`  | Global across **all** branch deployments | `[]`          | Caps the number of runs with particular run tags that can be in progress at the same time across every branch deployment. |
````

**Answer to label**

```text
To configure a different full deployment as the base, follow the steps in [Configuring branch deployments with the dagster-cloud CLI](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments-cli) to create a branch deployment using the `dagster-cloud` CLI, and specify the deployment with the optional `--base-deployment-name` parameter.[1]
```

LABEL: true
NOTE: 

---

## Item 9 of 63

**Question**

> How do I create an appender in Rust to insert rows into a specific table?

**Passages shown to the model**

````text
[1] Import Data > Appender
https://duckdb.org/docs/stable/clients/rust/data_import
The [Appender]({% link docs/current/data/appender.md %}) is the fastest way to insert rows generated in Rust. Create one from a `Connection` with `appender()`, passing the target table name, then push rows with `append_row()`. Each row is a parameter list built with the `params!` macro:

```rust
use duckdb::{params, Connection, Result};

fn insert_rows(conn: &Connection) -> Result<()> {
    conn.execute_batch("CREATE TABLE foo (a INTEGER, b INTEGER)")?;

    let mut app = conn.appender("foo")?;
    app.append_row(params![1, 2])?;
    app.append_row(params![3, 4])?;
    app.flush()?;
    Ok(())
}
```

To append many rows from an iterator of parameter lists in one call, use `append_rows()`:

```rust
app.append_rows([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])?;
```

Additional constructors target tables outside the default schema: `appender_to_db()` takes a schema name, and `appender_to_catalog_and_db()` takes a catalog and a schema. To append only a subset of columns, use `appender_with_columns()` (and its schema and catalog variants).

[2] Appender > Creating an Appender > Rust
https://duckdb.org/docs/stable/data/appender
Create an appender from a `Connection` with `appender()`, then push rows built with the `params!` macro:

```rust
let mut app = conn.appender("foo")?;
app.append_row(params![1, "hello"])?;
app.flush()?;
```

For more information, see the [Rust Appender API]({% link docs/current/clients/rust/data_import.md %}#appender).

[3] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
A workaround is to split the `UPDATE` into a `DELETE ... RETURNING ...` followed by an `INSERT`,
with some additional logic to (temporarily) store the result of the `DELETE`.
All statements should be run inside a transaction via `BEGIN`, and eventually `COMMIT`.

Here's an example of how that could look like in the command line client.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);

BEGIN;
CREATE TEMP TABLE tmp AS SELECT i FROM my_table;
DELETE FROM my_table;
INSERT INTO my_table SELECT i FROM tmp;
DROP TABLE tmp;
COMMIT;
```

In other clients, you might be able to fetch the result of `DELETE ... RETURNING ...`.
Then, you can use that result in a subsequent `INSERT ...` statement, or potentially make use of DuckDB's `Appender` (if available in the client).

[4] Appender > Creating an Appender
https://duckdb.org/docs/stable/data/appender
Each client creates an Appender from a connection and a target table, adds rows, and then flushes. The examples below insert into a table with an integer and a string column.

[5] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > Examples
https://duckdb.org/docs/stable/sql/statements/insert
An example using `DO UPDATE` is the following:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i | j  |
|--:|---:|
| 1 | 84 |

Rearranging columns and using `BY NAME` is also possible:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl (j, i)
    VALUES (168, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl
    BY NAME (SELECT 1 AS i, 336 AS j)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i |  j  |
|--:|----:|
| 1 | 336 |

[6] Run Queries > Sending Statements
https://duckdb.org/docs/stable/clients/rust/querying
Use `execute()` for a single statement that does not return rows, such as [`INSERT`]({% link docs/current/sql/statements/insert.md %}) or [`UPDATE`]({% link docs/current/sql/statements/update.md %}). It takes the SQL and a list of parameters, and returns the number of affected rows. Pass an empty slice `[]` when there are no parameters:

```rust
conn.execute(
    "CREATE TABLE person (id INTEGER, name TEXT, data BLOB)",
    [],
)?;

let rows_changed = conn.execute(
    "INSERT INTO person (id, name) VALUES (1, 'Steven')",
    [],
)?;
```

To run several statements at once, for example a schema-setup script, use `execute_batch()`:

```rust
conn.execute_batch(
    r"CREATE SEQUENCE seq;
      CREATE TABLE person (
          id   INTEGER PRIMARY KEY DEFAULT NEXTVAL('seq'),
          name TEXT NOT NULL,
          data BLOB
      );",
)?;
```

[7] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
`UPDATE` statements on indexed columns and columns that cannot be updated in place are transformed into a `DELETE` of the original row followed by an `INSERT` of the updated row.
This rewrite has performance implications, particularly for wide tables, as entire rows are rewritten instead of only the affected columns.

Additionally, it causes the following constraint-checking limitation of `UPDATE` statements.
The same limitation exists in other DBMSs, like PostgreSQL.

In the example below, note how the number of rows exceeds DuckDB's standard vector size, which is 2048 by default.
The `UPDATE` statement is rewritten into a `DELETE`, followed by an `INSERT`.
This rewrite happens per chunk of data (2048 rows) moving through DuckDB's processing pipeline.
When updating `i = 2047` to `i = 2048`, we do not yet know that 2048 becomes 2049, and so forth.
That is because we have not yet seen that chunk.
Thus, we throw a constraint violation.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);
UPDATE my_table SET i = i + 1;
```

```console
Constraint Error:
Duplicate key "i: 2048" violates primary key constraint.
```

[8] Julia Client > Appender API
https://duckdb.org/docs/stable/clients/tertiary_clients/julia
The DuckDB Julia package also supports the [Appender API]({% link docs/current/data/appender.md %}), which is much faster than using prepared statements or individual `INSERT INTO` statements. Appends are made in row-wise format. For every column, an `append()` call should be made, after which the row should be finished by calling `flush()`. After all rows have been appended, `close()` should be used to finalize the Appender and clean up the resulting memory.

```julia
using DuckDB, DataFrames, Dates
db = DuckDB.DB()
# create a table
DBInterface.execute(db,
    "CREATE OR REPLACE TABLE data (id INTEGER PRIMARY KEY, value FLOAT, timestamp TIMESTAMP, date DATE)")
# create data to insert
len = 100
df = DataFrames.DataFrame(
        id = collect(1:len),
        value = rand(len),
        timestamp = Dates.now() + Dates.Second.(1:len),
        date = Dates.today() + Dates.Day.(1:len)
    )
# append data by row
appender = DuckDB.Appender(db, "data")
for i in eachrow(df)
    for j in i
        DuckDB.append(appender, j)
    end
    DuckDB.end_row(appender)
end
# close the appender after all rows
DuckDB.close(appender)
```

[9] Friendly SQL > Clauses
https://duckdb.org/docs/stable/sql/dialect/friendly_sql
* Creating tables and inserting data:
    * [`CREATE OR REPLACE TABLE`]({% link docs/current/sql/statements/create_table.md %}#create-or-replace): avoid `DROP TABLE IF EXISTS` statements in scripts.
    * [`CREATE TABLE ... AS SELECT` (CTAS)]({% link docs/current/sql/statements/create_table.md %}#create-table--as-select-ctas): create a new table from the output of a table without manually defining a schema.
    * [`INSERT INTO ... BY NAME`]({% link docs/current/sql/statements/insert.md %}#insert-into--by-name): this variant of the `INSERT` statement allows using column names instead of positions.
    * [`INSERT OR IGNORE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-ignore-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints.
    * [`INSERT OR REPLACE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-replace-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints. For those that result in a conflict, replace the columns of the existing row to the new values of the to-be-inserted row.
* Describing tables and computing statistics:

[10] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > `INSERT OR REPLACE INTO`
https://duckdb.org/docs/stable/sql/statements/insert
The `INSERT OR REPLACE INTO ...` statement is a shorter syntax alternative to `INSERT INTO ... DO UPDATE SET c1 = EXCLUDED.c1, c2 = EXCLUDED.c2, ...`.
That is, it updates every column of the **existing** row to the new values of the **to-be-inserted** row.
For example, given the following input table:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
```

These statements are equivalent:

```sql
INSERT OR REPLACE INTO tbl
    VALUES (1, 84);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl (j, i)
    VALUES (84, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl BY NAME
    (SELECT 84 AS j, 1 AS i)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
```
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: false
NOTE: 

---

## Item 10 of 63

**Question**

> How do I configure dbt-oracle to handle long-running Python jobs?

**Passages shown to the model**

````text
[1] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Python model configurations
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
| Configuration | Datatype | Examples                                                                                      |
|--|--------|-----------------------------------------------------------------------------------------------|
| Materialization | String | `dbt.config(materialized="incremental")` or `dbt.config(materialized="table")`                |
| Service | String | `dbt.config(service="HIGH")` or `dbt.config(service="MEDIUM")` or `dbt.config(service="LOW")` |
| Async Mode | Boolean    | `dbt.config(async_flag=True)`  
| Timeout in seconds only to be used with **_async_** mode (`min: 1800` and `max: 43200`) | Integer    | `dbt.config(timeout=1800)`  |
| Conda environment | String | `dbt.config(conda_env_name="dbt_py_env")` |

In async mode, dbt-oracle will schedule a Python job, poll the job's status, and wait for it to complete.
Without async mode, dbt-oracle will immediately invoke the Python job in a blocking manner.

Note
Use `dbt.config(async_flag=True)` for long-running Python jobs.

[2] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Use Custom Conda environment
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
1. As ADMIN user, create a conda environment using [OML4PY Conda Notebook](https://docs.oracle.com/en/database/oracle/machine-learning/oml4py/1/mlpug/administrative-task-create-and-conda-environments.html):

```bash
conda create -n dbt_py_env -c conda-forge --override-channels --strict-channel-priority python=3.12.1 nltk gensim
```

2. Save this environment using the following command from the OML4PY Conda Notebook:

```bash
conda upload --overwrite dbt_py_env -t application OML4PY
```

3. Use the environment in dbt Python models:

```python
# Import custom packages from Conda environments
import nltk
import gensim

def model(dbt, session):
    dbt.config(materialized="table")
    dbt.config(conda_env_name="dbt_py_env")  # Refer the conda environment
    dbt.config(async_flag=True) # Use async mode for long running Python jobs
    dbt.config(timeout=900)
    # oml.core.DataFrame referencing a dbt-sql model
    promotion_cost = dbt.ref("direct_sales_channel_promo_cost")
    return promotion_cost
```

[3] Connect Oracle to dbt Core > Configure the Python driver mode
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
[python-oracledb](https://oracle.github.io/python-oracledb/) makes it optional to install the Oracle Client libraries.
This driver supports 2 modes

1. **Thin mode (preferred)**: Python process directly connects to the Oracle database. This mode does not need the Oracle Client libraries
2. **Thick mode**: Python process links with the Oracle Client libraries. Some advanced Oracle database functionalities (for example: Advanced Queuing, LDAP connections, Scrollable cursors) are currently available via Oracle Client libraries

You can configure the driver mode using the environment variable `ORA_PYTHON_DRIVER_TYPE`. Use the **thin** mode as it vastly simplifies installation.

| Driver Mode            | Oracle Client libraries required? | Configuration |
|------------------------|-----------------------------------| ------------- |
| Thin                   | No                                | `ORA_PYTHON_DRIVER_TYPE=thin`|
| Thick                  | Yes                               | `ORA_PYTHON_DRIVER_TYPE=thick` |

The default value of `ORA_PYTHON_DRIVER_TYPE` is `thin`

```bash
  export ORA_PYTHON_DRIVER_TYPE=thin # default
  ```

[4] dbt support > dbt Enterprise accounts
https://docs.getdbt.com/docs/dbt-support
Types of questions you should ask your Account team:
- How should we think about setting up our dbt projects, environments, and jobs based on our company structure and needs?
- I want to expand my account! How do I add more people and train them?
- Here is our data road map for the next year - can we talk through how dbt fits into it and what features we may not be utilizing that can help us achieve our goals?
- It is time for our contract renewal, what options do I have?

[5] Connect Oracle to dbt Core > Configure wallet for Oracle Autonomous Database (ADB-S) in Cloud
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
dbt can connect to Oracle Autonomous Database (ADB-S) in Oracle Cloud using either TLS (Transport Layer Security) or mutual TLS (mTLS). TLS and mTLS provide enhanced security for authentication and encryption.
A database username and password is still required for dbt connections which can be configured as explained in the next section [Connecting to Oracle Database](#connecting-to-oracle-database).

With TLS, dbt can connect to Oracle ADB without using a wallet. Both Thin and Thick modes of the python-oracledb driver support TLS.

In Thick mode, dbt can connect through TLS only when using Oracle Client library versions 19.14 (or later) or 21.5 (or later).

Refer to Oracle documentation to [connect to an ADB instance using TLS authentication](https://docs.oracle.com/en/cloud/paas/autonomous-database/adbsa/connecting-nodejs-tls.html#GUID-B3809B88-D2FB-4E08-8F9B-65A550F93A07) and the blog post [Easy wallet-less connections to Oracle Autonomous Databases in Python](https://blogs.oracle.com/opal/post/easy-way-to-connect-python-applications-to-oracle-autonomous-databases) to enable TLS for your Oracle ADB instance.

[6] Lambda run launcher
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
In this example, we'll explore how to run Dagster jobs on [AWS Lambda functions](https://aws.amazon.com/pm/lambda/) instead of spinning up new ECS tasks or containers. This approach is useful for lightweight, configuration-driven jobs that benefit from Lambda's instant startup time.

| Factor           | Lambda                            | ECS/Kubernetes                   |
| ---------------- | --------------------------------- | -------------------------------- |
| **Startup time** | Sub-second                        | 30-60 seconds                    |
| **Max runtime**  | 15 minutes                        | Unlimited                        |
| **Dependencies** | Pre-packaged in Lambda            | Full Python environment          |
| **Concurrency**  | Thousands of parallel invocations | Limited by cluster capacity      |
| **Best for**     | API calls, webhooks, quick tasks  | Heavy compute, long-running jobs |

[7] Lambda run launcher > Solution 2: Multi-agent architecture > ECS agent jobs
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
ECS (or Kubernetes) is better suited for jobs that need:

- **Python dependencies**: pandas, scikit-learn, pytorch, spark
- **Long runtimes**: Jobs exceeding Lambda's 15-minute limit
- **Large memory**: Processing datasets larger than Lambda's 10GB limit
- **Custom environments**: Specific Python versions or system packages

These jobs trade slower startup time for full Python environment flexibility.

[8] Quickstart for dbt and Snowflake > Introduction > Related content
https://docs.getdbt.com/guides/snowflake-qs
- Learn more with [dbt Learn courses](https://learn.getdbt.com)
- [How we configure Snowflake](https://blog.getdbt.com/how-we-configure-snowflake/)
- [CI jobs](/docs/deploy/continuous-integration)
- [Deploy jobs](/docs/deploy/deploy-jobs)
- [Job notifications](/docs/deploy/job-notifications)
- [Source freshness](/docs/deploy/source-freshness)

[9] dbt support > dbt platform support > Support plans and resources
https://docs.getdbt.com/docs/dbt-support
Types of dbt cloud-based platform related questions our Support team can assist you with, regardless of your  plan:
How do I...
    - set up a  project?
    - set up a private package in dbt?
    - configure custom branches on git repos?
    - link dbt to a new GitHub account?
Help! I can't...
    - log in.
    - access logs.
    - update user groups.
I need help understanding...
    - why this run failed.
    - why I am getting this error message in ?
    - why my CI jobs are not kicking off as expected.

<!--
- **Enterprise plans** 
  - Have [priority access](#severity-level-for-enterprise-support)
  - Options for custom support coverage hours
  - Receive implementation assistance
  - Dedicated account management
  - Security review by dbt Labs depending on price point
- **Developer and Starter plans**
  - 24x5 support
  - No service level agreement included. If you are interested in adding one, [contact Sales](https://www.getdbt.com/pricing/) to ask about our Enterprise plan.
-->

[10] Customizing CI/CD with custom pipelines > Run a dbt job on merge > 4. Update your project to include the new API call
https://docs.getdbt.com/guides/custom-cicd-pipelines
```yaml
name: Run dbt Job

trigger: [ main ] # runs on pushes to main

variables:
  DBT_URL:                 https://cloud.getdbt.com # no trailing backslash, adjust this accordingly for single-tenant deployments
  DBT_JOB_CAUSE:           'Azure Pipeline CI Job' # provide a descriptive job cause here for easier debugging down the road
  DBT_ACCOUNT_ID:          00000 # enter your account id
  DBT_PROJECT_ID:          00000 # enter your project id
  DBT_PR_JOB_ID:           00000 # enter your job id

steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '3.7'
    displayName: 'Use Python 3.7'

  - script: |
      python -m pip install requests
    displayName: 'Install python dependencies'

  - script: |
      python -u ./python/run_and_monitor_dbt_job.py
    displayName: 'Run dbt job '
    env:
      DBT_API_KEY: $(DBT_API_KEY) # Set these values as secrets in the Azure pipelines Web UI
```
````

**Answer to label**

```text
Use `dbt.config(async_flag=True)` for long-running Python jobs.[2]
```

LABEL: true
NOTE: 

---

## Item 11 of 63

**Question**

> How do I set the profiling output to a specific file in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Output
https://duckdb.org/docs/stable/configuration/pragmas
By default, DuckDB prints profiling information to the standard output.
However, if you prefer to write the profiling information to a file, you can use `PRAGMA` `profiling_output` to specify a filepath.

> Warning The file contents will be overwritten for every newly issued query.
> Hence, the file will only contain the profiling information of the last run query:

```sql
SET profiling_output = '/path/to/file.json';
SET profile_output = '/path/to/file.json';
```

[2] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
| [`profiling_output`]({% link docs/current/configuration/pragmas.md %}#profiling_output)                                                                                            | Set a profiling output file                     | Console                                                  | A filepath                                                                                                                                                         |
| [`profiling_mode`]({% link docs/current/configuration/pragmas.md %}#profiling_mode)                                                                                                | Toggle additional optimizer and planner metrics | `standard`                                               | `standard`, `detailed`, `all`                                                                                                                                       |

[3] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/rust/profiling
Profiling must be enabled on a connection before metrics are collected. Enable it with the [`enable_profiling` and `profiling_mode` PRAGMAs]({% link docs/current/dev/profiling.md %}), run a query, then read the result with `get_profiling_info()`:

```rust
use duckdb::Connection;

let conn = Connection::open_in_memory()?;

// Do not print profiling output to stdout after each query (the default when profiling is enabled).
conn.execute("PRAGMA enable_profiling = 'no_output'", [])?;
// Collect a comprehensive set of metrics for each operator; 'detailed' is also available.
conn.execute("PRAGMA profiling_mode = 'standard'", [])?;

conn.execute("SELECT 42", [])?;

let info = conn.get_profiling_info().expect("profiling should be enabled");
println!("rows returned: {}", info.metrics["ROWS_RETURNED"]);
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Metrics > Examples
https://duckdb.org/docs/stable/dev/metrics
The following examples demonstrate how to enable custom profiling and set the output format to `json`.
In the first example, we enable profiling and set the output to a file.
We only enable `EXTRA_INFO`, `OPERATOR_CARDINALITY`, and `OPERATOR_TIMING`.

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

PRAGMA enable_profiling = 'json';
PRAGMA profiling_output = '/path/to/file.json';

PRAGMA configure_profiling = '{"CPU_TIME": "false", "EXTRA_INFO": "true", "OPERATOR_CARDINALITY": "true", "OPERATOR_TIMING": "true"}';

SELECT name
FROM students
JOIN exams USING (sid)
WHERE name LIKE 'Ma%';
```

The file's content after executing the query:

[6] Configuration > Configuration Reference > Local Configuration Options
https://duckdb.org/docs/stable/configuration/overview
| `profile_output`, `profiling_output` | The file to which profile output should be saved, or empty to print to the terminal                    | `VARCHAR` |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

[7] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
DuckDB supports several pragmas for turning profiling on and off and controlling the level of detail in the profiling output.

The following pragmas are available and can be set using either `PRAGMA` or `SET`.
They can also be reset using `RESET`, followed by the setting name.
For more information, see the [“Profiling”]({% link docs/current/configuration/pragmas.md %}#profiling) section of the pragmas page.

[8] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/java/profiling
Cast a connection to `DuckDBConnection` and call `getProfilingInformation(ProfilerPrintFormat)` to retrieve profiling output for the most recent query on that connection, after enabling profiling with `PRAGMA enable_profiling`. The `ProfilerPrintFormat` enum selects the output format: `DEFAULT`, `TEXT`, `QUERY_TREE`, `QUERY_TREE_OPTIMIZER`, `NO_OUTPUT`, `JSON`, `HTML`, `GRAPHVIZ`, `YAML`, and `MERMAID`.

```java
try (DuckDBConnection conn = (DuckDBConnection) DriverManager.getConnection("jdbc:duckdb:");
     Statement stmt = conn.createStatement()) {
    stmt.execute("PRAGMA enable_profiling = 'json'");
    stmt.executeQuery("SELECT count(*) FROM range(1000)").close();
    String profile = conn.getProfilingInformation(ProfilerPrintFormat.JSON);
    System.out.println(profile);
}
```

[9] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
Database drivers and other applications can also access profiling information through API calls, in which case users can disable any other output.
Even though the parameter reads `no_output`, it is essential to note that this **only** affects printing to the configurable output.
When accessing profiling information through API calls, it is still crucial to enable profiling:

```sql
SET enable_profiling = 'no_output';
```

[10] Pragmas > Profiling > Profiling Mode
https://duckdb.org/docs/stable/configuration/pragmas
By default, a limited amount of profiling information is provided (`standard`).

```sql
SET profiling_mode = 'standard';
```

For more details, use the detailed profiling mode by setting `profiling_mode` to `detailed`.
The output of this mode includes profiling of the planner and optimizer stages.

```sql
SET profiling_mode = 'detailed';
```

To access all available metrics, set the `profiling_mode` to `all`.

```sql
SET profiling_mode = 'all';
```
````

**Answer to label**

```text
To set the profiling output to a specific file in DuckDB, you can use the `PRAGMA profiling_output` command. For example: `SET profiling_output = '/path/to/file.json';` [1][2].
```

LABEL: true
NOTE: 

---

## Item 12 of 63

**Question**

> How do I configure dbt-oracle to handle long-running Python jobs?

**Passages shown to the model**

````text
[1] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Python model configurations
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
| Configuration | Datatype | Examples                                                                                      |
|--|--------|-----------------------------------------------------------------------------------------------|
| Materialization | String | `dbt.config(materialized="incremental")` or `dbt.config(materialized="table")`                |
| Service | String | `dbt.config(service="HIGH")` or `dbt.config(service="MEDIUM")` or `dbt.config(service="LOW")` |
| Async Mode | Boolean    | `dbt.config(async_flag=True)`  
| Timeout in seconds only to be used with **_async_** mode (`min: 1800` and `max: 43200`) | Integer    | `dbt.config(timeout=1800)`  |
| Conda environment | String | `dbt.config(conda_env_name="dbt_py_env")` |

In async mode, dbt-oracle will schedule a Python job, poll the job's status, and wait for it to complete.
Without async mode, dbt-oracle will immediately invoke the Python job in a blocking manner.

Note
Use `dbt.config(async_flag=True)` for long-running Python jobs.

[2] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Use Custom Conda environment
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
1. As ADMIN user, create a conda environment using [OML4PY Conda Notebook](https://docs.oracle.com/en/database/oracle/machine-learning/oml4py/1/mlpug/administrative-task-create-and-conda-environments.html):

```bash
conda create -n dbt_py_env -c conda-forge --override-channels --strict-channel-priority python=3.12.1 nltk gensim
```

2. Save this environment using the following command from the OML4PY Conda Notebook:

```bash
conda upload --overwrite dbt_py_env -t application OML4PY
```

3. Use the environment in dbt Python models:

```python
# Import custom packages from Conda environments
import nltk
import gensim

def model(dbt, session):
    dbt.config(materialized="table")
    dbt.config(conda_env_name="dbt_py_env")  # Refer the conda environment
    dbt.config(async_flag=True) # Use async mode for long running Python jobs
    dbt.config(timeout=900)
    # oml.core.DataFrame referencing a dbt-sql model
    promotion_cost = dbt.ref("direct_sales_channel_promo_cost")
    return promotion_cost
```

[3] Connect Oracle to dbt Core > Configure the Python driver mode
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
[python-oracledb](https://oracle.github.io/python-oracledb/) makes it optional to install the Oracle Client libraries.
This driver supports 2 modes

1. **Thin mode (preferred)**: Python process directly connects to the Oracle database. This mode does not need the Oracle Client libraries
2. **Thick mode**: Python process links with the Oracle Client libraries. Some advanced Oracle database functionalities (for example: Advanced Queuing, LDAP connections, Scrollable cursors) are currently available via Oracle Client libraries

You can configure the driver mode using the environment variable `ORA_PYTHON_DRIVER_TYPE`. Use the **thin** mode as it vastly simplifies installation.

| Driver Mode            | Oracle Client libraries required? | Configuration |
|------------------------|-----------------------------------| ------------- |
| Thin                   | No                                | `ORA_PYTHON_DRIVER_TYPE=thin`|
| Thick                  | Yes                               | `ORA_PYTHON_DRIVER_TYPE=thick` |

The default value of `ORA_PYTHON_DRIVER_TYPE` is `thin`

```bash
  export ORA_PYTHON_DRIVER_TYPE=thin # default
  ```

[4] dbt support > dbt Enterprise accounts
https://docs.getdbt.com/docs/dbt-support
Types of questions you should ask your Account team:
- How should we think about setting up our dbt projects, environments, and jobs based on our company structure and needs?
- I want to expand my account! How do I add more people and train them?
- Here is our data road map for the next year - can we talk through how dbt fits into it and what features we may not be utilizing that can help us achieve our goals?
- It is time for our contract renewal, what options do I have?

[5] Connect Oracle to dbt Core > Configure wallet for Oracle Autonomous Database (ADB-S) in Cloud
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
dbt can connect to Oracle Autonomous Database (ADB-S) in Oracle Cloud using either TLS (Transport Layer Security) or mutual TLS (mTLS). TLS and mTLS provide enhanced security for authentication and encryption.
A database username and password is still required for dbt connections which can be configured as explained in the next section [Connecting to Oracle Database](#connecting-to-oracle-database).

With TLS, dbt can connect to Oracle ADB without using a wallet. Both Thin and Thick modes of the python-oracledb driver support TLS.

In Thick mode, dbt can connect through TLS only when using Oracle Client library versions 19.14 (or later) or 21.5 (or later).

Refer to Oracle documentation to [connect to an ADB instance using TLS authentication](https://docs.oracle.com/en/cloud/paas/autonomous-database/adbsa/connecting-nodejs-tls.html#GUID-B3809B88-D2FB-4E08-8F9B-65A550F93A07) and the blog post [Easy wallet-less connections to Oracle Autonomous Databases in Python](https://blogs.oracle.com/opal/post/easy-way-to-connect-python-applications-to-oracle-autonomous-databases) to enable TLS for your Oracle ADB instance.

[6] Lambda run launcher
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
In this example, we'll explore how to run Dagster jobs on [AWS Lambda functions](https://aws.amazon.com/pm/lambda/) instead of spinning up new ECS tasks or containers. This approach is useful for lightweight, configuration-driven jobs that benefit from Lambda's instant startup time.

| Factor           | Lambda                            | ECS/Kubernetes                   |
| ---------------- | --------------------------------- | -------------------------------- |
| **Startup time** | Sub-second                        | 30-60 seconds                    |
| **Max runtime**  | 15 minutes                        | Unlimited                        |
| **Dependencies** | Pre-packaged in Lambda            | Full Python environment          |
| **Concurrency**  | Thousands of parallel invocations | Limited by cluster capacity      |
| **Best for**     | API calls, webhooks, quick tasks  | Heavy compute, long-running jobs |

[7] Lambda run launcher > Solution 2: Multi-agent architecture > ECS agent jobs
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
ECS (or Kubernetes) is better suited for jobs that need:

- **Python dependencies**: pandas, scikit-learn, pytorch, spark
- **Long runtimes**: Jobs exceeding Lambda's 15-minute limit
- **Large memory**: Processing datasets larger than Lambda's 10GB limit
- **Custom environments**: Specific Python versions or system packages

These jobs trade slower startup time for full Python environment flexibility.

[8] Quickstart for dbt and Snowflake > Introduction > Related content
https://docs.getdbt.com/guides/snowflake-qs
- Learn more with [dbt Learn courses](https://learn.getdbt.com)
- [How we configure Snowflake](https://blog.getdbt.com/how-we-configure-snowflake/)
- [CI jobs](/docs/deploy/continuous-integration)
- [Deploy jobs](/docs/deploy/deploy-jobs)
- [Job notifications](/docs/deploy/job-notifications)
- [Source freshness](/docs/deploy/source-freshness)

[9] dbt support > dbt platform support > Support plans and resources
https://docs.getdbt.com/docs/dbt-support
Types of dbt cloud-based platform related questions our Support team can assist you with, regardless of your  plan:
How do I...
    - set up a  project?
    - set up a private package in dbt?
    - configure custom branches on git repos?
    - link dbt to a new GitHub account?
Help! I can't...
    - log in.
    - access logs.
    - update user groups.
I need help understanding...
    - why this run failed.
    - why I am getting this error message in ?
    - why my CI jobs are not kicking off as expected.

<!--
- **Enterprise plans** 
  - Have [priority access](#severity-level-for-enterprise-support)
  - Options for custom support coverage hours
  - Receive implementation assistance
  - Dedicated account management
  - Security review by dbt Labs depending on price point
- **Developer and Starter plans**
  - 24x5 support
  - No service level agreement included. If you are interested in adding one, [contact Sales](https://www.getdbt.com/pricing/) to ask about our Enterprise plan.
-->

[10] Customizing CI/CD with custom pipelines > Run a dbt job on merge > 4. Update your project to include the new API call
https://docs.getdbt.com/guides/custom-cicd-pipelines
```yaml
name: Run dbt Job

trigger: [ main ] # runs on pushes to main

variables:
  DBT_URL:                 https://cloud.getdbt.com # no trailing backslash, adjust this accordingly for single-tenant deployments
  DBT_JOB_CAUSE:           'Azure Pipeline CI Job' # provide a descriptive job cause here for easier debugging down the road
  DBT_ACCOUNT_ID:          00000 # enter your account id
  DBT_PROJECT_ID:          00000 # enter your project id
  DBT_PR_JOB_ID:           00000 # enter your job id

steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '3.7'
    displayName: 'Use Python 3.7'

  - script: |
      python -m pip install requests
    displayName: 'Install python dependencies'

  - script: |
      python -u ./python/run_and_monitor_dbt_job.py
    displayName: 'Run dbt job '
    env:
      DBT_API_KEY: $(DBT_API_KEY) # Set these values as secrets in the Azure pipelines Web UI
```
````

**Answer to label**

```text
To handle long-running Python jobs with dbt-oracle, you should use async mode and configure the timeout. Set `dbt.config(async_flag=True)` and `dbt.config(timeout=900)`. [2]
```

LABEL: false
NOTE: 

---

## Item 13 of 63

**Question**

> How do I adjust the local startup timeout for the code server in Dagster?

**Passages shown to the model**

````text
[1] dagster.yaml reference > Configuration options > `code_servers`
https://docs.dagster.io/deployment/oss/dagster-yaml
Configures how Dagster loads code in a code location.

```yaml
code_servers:
  local_startup_timeout: 360
```

[2] Instance configuration > Configuration reference > gRPC servers
https://docs.dagster.io/deployment/oss/oss-instance-configuration
The `code_servers` key allows you to configure how Dagster loads the code in a [code location](/guides/build/projects).

When you aren't [running your own gRPC server](/guides/build/projects/workspaces/workspace-yaml#grpc-server), the webserver and the Dagster daemon load your code from a gRPC server running in a subprocess. By default, if your code takes more than 180 seconds to load, Dagster assumes that it's hanging and stops waiting for it to load.

If you expect that your code will take longer than 180 seconds to load, set the `code_servers.local_startup_timeout` key. The value should be an integer that indicates the maximum timeout, in seconds.

[3] Dagster & Sigma (Pythonic) > Handling Sigma API rate limits and timeouts
https://docs.dagster.io/integrations/libraries/sigma/sigma-pythonic
Workbook loading against the Sigma API can hit rate limits or timeouts when a code location starts up, especially with large Sigma organizations. A typical symptom looks like:

```text
aiohttp.client_exceptions.ConnectionTimeoutError: Connection timeout to host https://api.sigmacomputing.com/v2/workbooks/...
```

Two adjustments usually resolve this:

1. Raise the local startup timeout for the code server in your Dagster instance configuration:

```yaml
   code_servers:
     local_startup_timeout: 600
   ```

2. Reduce the data fetched at load time by skipping lineage and column metadata you don't need:

```python
   sigma_assets = load_sigma_asset_specs_with_retry(
       organization=sigma_organization,
       fetch_lineage_data=False,
       fetch_column_data=False,
   )
   ```

If you continue to hit rate limits in CI, newer CI-focused APIs in `dagster-sigma` are designed to avoid this by loading definitions without polling per-workbook detail endpoints. Upgrade to a recent version of the integration to access them.

[4] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[5] Troubleshooting sensor timeouts > Step 4: Increase the sensor timeout > Dagster Open Source (OSS)
https://docs.dagster.io/deployment/troubleshooting/sensor-timeouts
In Dagster OSS, the timeout can be increased using the `DAGSTER_SENSOR_GRPC_TIMEOUT_SECONDS` environment variable. In OSS, the Dagster daemon sends requests directly to the user code servers. In both the daemon and code servers, the following can all be bottlenecks:

- CPU
- Memory
- Maximum request throughput

The number of workers available on the code server can be configured using the `DAGSTER_GRPC_MAX_WORKERS` environment variable. The number of workers available to the sensor daemon can be configured in the [`dagster.yaml`](/deployment/oss/dagster-yaml) sensor settings:

```yaml
sensors:
  use_threads: true
  num_workers: 8
```

[6] Configuration reference > Per-deployment configuration
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
```yaml
# dagster.yaml
instance_class:
  module: dagster_cloud
  class: DagsterCloudAgentInstance

dagster_cloud_api:
  agent_token: <Agent Token String>
  deployments:
    - <Deployment Name>
    - <Optional Additional Deployment Name>
  branch_deployments: <true|false>

user_code_launcher:
  module: dagster_cloud.workspace.ecs
  class: EcsUserCodeLauncher
  config:
    cluster: <Cluster Name>
    subnets:
      - <Subnet Id 1>
      - <Subnet Id 2>
    security_group_ids:
      - <Security Group ID>
    service_discovery_namespace_id: <Service Discovery Namespace Id>
    service_discovery_role_arn: <Optional IAM Role ARN for cross-account Cloud Map>
    execution_role_arn: <Task Execution Role Arn>
    task_role_arn: <Task Role Arn>
    log_group: <Log Group Name>
    launch_type: <"FARGATE"|"EC2">
    server_process_startup_timeout: <Timeout in seconds>
    ecs_timeout: <Timeout in seconds>
    server_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'
    server_sidecar_containers:
      - name: SidecarName
        image: SidecarImage
        <Additional container fields>
    run_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'

[7] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Local artifact storage | `local_artifact_storage` | Configures storage for artifacts that require a local disk or when using the filesystem I/O manager ( ).                                        |
| Telemetry              | `telemetry`              | Used to opt in/out of Dagster collecting anonymized usage statistics.                                                                           |
| gRPC servers           | `code_servers`           | Configures how Dagster loads the code in a code location.                                                                                       |
| Data retention         | `data_retention`         | Controls how long Dagster retains certain types of data that have diminishing value over time, such as schedule/sensor tick data.               |
| Sensor evaluation      | `sensors`                | Controls how sensors are evaluated.                                                                                                             |
| Schedule evaluation    | `schedules`              | Controls how schedules are evaluated.                                                                                                           |

[8] Configuration reference > Per-deployment configuration > user_code_launcher properties
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
| config.server_process_startup_timeout | The amount of time, in seconds, to wait for code to import when launching a new service for a code location. If your code takes an unusually long time to load after your ECS task starts up and results in timeouts in the **Deployment** tab, you can increase this setting above the default. **Note** This setting isn't applicable to the time it takes for a job to execute. • **Default** - 180 (seconds)                                                                                                                                                                                                                                                                                                                                    |

[9] workspace.yaml reference (Dagster OSS) > Running your own gRPC server
https://docs.dagster.io/guides/build/projects/workspaces/workspace-yaml
By default, Dagster tools automatically create a process on your local machine for each of your code locations. However, it's also possible to run your own gRPC server that's responsible for serving information about your code locations. This can be useful in more complex system architectures that deploy user code separately from the Dagster webserver.

- [Initializing the server](#initializing-the-server)
- [Specifying a Docker image](#specifying-a-docker-image)

[10] Use MCP servers with the dbt Wizard CLI > Use MCP servers with the  CLI > Configuration keys
https://docs.getdbt.com/docs/dbt-ai/wizard-mcp
| `enabled` | Both | Whether the server is active. Defaults to `true`. |
| `required` | Both | When `true`, `wizard exec` errors if this server fails to initialize. |
| `enabled_tools` | Both | Allowlist of tool names to expose from the server. |
| `disabled_tools` | Both | Blocklist of tool names to hide from the server. |
| `default_tools_approval_mode` | Both | Default approval mode for this server's tools: `prompt` (ask before each call) or `auto`/`approve` (run without asking, which behave the same). |
| `startup_timeout_sec` | Both | How long to wait for the server to start and list its tools. |
| `tool_timeout_sec` | Both | How long to wait for an individual tool call. |

Set per-tool approvals with a `[mcp_servers.NAME.tools.TOOL_NAME]` block and an `approval_mode` of `auto`, `prompt`, or `approve`:

```toml
[mcp_servers.github.tools.create_pull_request]
approval_mode = "approve"
```
````

**Answer to label**

```text
Set the `code_servers.local_startup_timeout` key in the `dagster.yaml` file to adjust the local startup timeout for the code server in Dagster.[2]
```

LABEL: true
NOTE: 

---

## Item 14 of 63

**Question**

> How do I change the AI model for a specific project in dbt?

**Passages shown to the model**

````text
[1] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[2] About dbt self-hosted installations > dbt Wizard
https://docs.getdbt.com/docs/local/about-local
[](/docs/dbt-ai/wizard-quickstart) is a natural next step for local dbt development. It works with  and adds an AI agent that understands your full project through dbt's [native metadata engine](/docs/dbt-ai/about-dbt-ai), a structured index of your [lineage](/docs/explore/explore-projects), model health, test coverage, and semantic definitions.

- **Build and refactor from natural language:** Describe the change, get a reviewable diff, approve before anything is written.
- **Validate in a tight loop:** Every proposed change compiles and runs against your warehouse, catching issues before production.
- **Navigate with full project context:** Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and keep tests and YAML in sync as models evolve.

For data practitioners,  adds an AI layer that knows your project, not just your code. Refer to the [dbt Wizard quickstart](/docs/dbt-ai/wizard-quickstart) to get started.

[3] dbt Wizard CLI configuration > config reference > The two config files
https://docs.getdbt.com/docs/dbt-ai/wizard-config
TOML (Tom's Obvious, Minimal Language) is a config file format. If you've written YAML or JSON before, it'll feel familiar &mdash; keys and values are separated by ` = ` (with spaces before and after the equals sign), and nested sections use `[section.name]` headers instead of indentation or curly braces. For example:

```toml
model = "gpt-4o"

[projects."/Users/you/jaffle-shop"]
trust_level = "trusted"
```

This config sets the default AI model for all new sessions and applies to all future invocations across all projects. You can override the default AI model for a specific project by setting the `model` key in the `wizard_config.toml` file for that project or using the `/model` picker in the text-based user interface (TUI).

| File | Controls | When to use |
|------|----------|-------------|
| `~/.dbt/wizard/config.toml` | Agent runtime — AI model, MCP servers, approval rules, trusted projects | Change agent-level behavior across all sessions |
| `~/.dbt/wizard/wizard_config.toml` | Per-project settings — dbt executable path, deferral, saved model preference | Change how  works with a specific dbt project |

[4] dbt Wizard CLI configuration > config reference > Common tasks
https://docs.getdbt.com/docs/dbt-ai/wizard-config
| Goal | Edit | Restart needed? |
|------|------|----------------|
| Change the default AI model | `config.toml` → `model = "gpt-4o"` | Yes |
| Point  at a specific dbt binary | `wizard_config.toml` → `path` | Yes |
| Add the dbt MCP server | `config.toml` → `[mcp_servers.dbt]` | Yes |
| Mark a repo as trusted | `config.toml` → `trust_level = "trusted"` under `[projects."..."]` | Yes |
| Change approval or sandbox defaults | `config.toml` | Yes |

[5] dbt Wizard CLI configuration > config reference > config.toml > AI model and API
https://docs.getdbt.com/docs/dbt-ai/wizard-config
New  CLI installs use dbt Labs-managed models out of the box. Refer to [Configure BYOK](/docs/dbt-ai/wizard-byok) to use a different provider.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `model` | string | — | Default AI model for new sessions. Refer to [AI model ID format](#ai-model-id-format) below. Change interactively with `/model` in the TUI. |

[6] Configure BYOK for dbt Wizard > Configure BYOK for > Choose an AI model
https://docs.getdbt.com/docs/dbt-ai/wizard-byok
CLI uses dbt Labs-managed models out of the box. You can switch to a BYOK model in the following ways:

| Method | Description | Example |
|---|---|---|
| Interactive session | Change the AI model interactively in the TUI. | `/model` |
| Invocation flag | Change the AI model at invocation with the `-m` flag. | `wizard -m gpt-4o "refactor stg_orders to use incremental materialization"` |
| Config file | Set a default AI model in the config file (`~/.dbt/wizard/config.toml`); applies to all future sessions. Run `wizard debug models` to list available model IDs. | `model = "gpt-4o"` |

Restart the  CLI after changing the model.

[7] Install the dbt platform CLI > dbt Wizard
https://docs.getdbt.com/docs/platform/cloud-cli-installation
[dbt Wizard](/docs/dbt-ai/wizard-quickstart) is an AI agent purpose-built for analytics engineering. It's grounded in your dbt project through a [native metadata engine](/docs/dbt-ai/wizard-how-it-works#native-metadata-engine) &mdash; a structured context index of your project's lineage, model health, test coverage, and semantic definitions. Before the agent writes a single line, it knows which models are healthy, what depends on what, and where gaps in tests or documentation exist.

- **Build and refactor from natural language**: Describe the change, get a reviewable diff before anything is written to disk.
- **Validate in a tight loop**: Every proposed change compiles and runs against your warehouse, catching issues before they reach production.
- **Navigate with full project context**: Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and flag affected models, tests, and metrics before acting.

[8] Develop with AI > Develop with AI in the Studio IDE
https://docs.getdbt.com/docs/platform/studio-ide/develop-studio-ai
Leverage AI to develop dbt projects in the .

[](/docs/platform/wizard-platform) in [](/docs/platform/studio-ide/develop-in-studio) is the new and recommended way to develop governed dbt projects with AI. It uses your project context to help you develop governed dbt changes faster. Think of it like a smart AI agent that has a map of your project: instead of reading through each file to understand context, it can answer questions and help you develop and validate changes faster.

dbt also supports dbt Copilot, a separate inline AI assistance experience for single-click generation of SQL, documentation, tests, and semantic models in , , and .

[9] Use subagents with dbt Wizard CLI > Use subagents with  CLI > Related docs
https://docs.getdbt.com/docs/dbt-ai/wizard-subagents
- [Use MCP servers with the  CLI](/docs/dbt-ai/wizard-mcp) to give agents more tools and context
- [Use skills](/docs/dbt-ai/wizard-skills) for reusable, project-specific instructions
- [ slash commands](/docs/dbt-ai/wizard-slash-commands) for `/agent` and `/subagents`
- [ CLI config](/docs/dbt-ai/wizard-config) for `config.toml` keys and precedence
- [How  works](/docs/dbt-ai/wizard-how-it-works) for approvals and sandboxing

[10] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |
````

**Answer to label**

```text
To change the AI model for a specific project in dbt, you can set the `model` key in the `wizard_config.toml` file for that project or use the `/model` picker in the text-based user interface (TUI) [3][6].
```

LABEL: true
NOTE: 

---

## Item 15 of 63

**Question**

> How can I print the physical query plan without running the query in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
The format of `enable_profiling` can be specified as `query_tree`, `json`, `query_tree_optimizer`, or `no_output`.
Each format prints its output to the configured output, except `no_output`.

The default format is `query_tree`.
It prints the physical query plan and the metrics of each operator in the tree.

```sql
SET enable_profiling = 'query_tree';
```

Alternatively, `json` returns the physical query plan as JSON:

```sql
SET enable_profiling = 'json';
```

> Tip To visualize query plans, consider using the [DuckDB execution plan visualizer](https://db.cs.uni-tuebingen.de/explain/) developed by the [Database Systems Research Group at the University of Tübingen](https://github.com/DBatUTuebingen).

To return the physical query plan, including optimizer and planner metrics:

```sql
SET enable_profiling = 'query_tree_optimizer';
```

[2] Tuning Workloads > Profiling
https://duckdb.org/docs/stable/guides/performance/how_to_tune_workloads
If your queries are not performing as well as expected, it’s worth studying their query plans:

- Use [`EXPLAIN`]({% link docs/current/guides/meta/explain.md %}) to print the physical query plan without running the query.
- Use [`EXPLAIN ANALYZE`]({% link docs/current/guides/meta/explain_analyze.md %}) to run and profile the query. This will show the CPU time that each step in the query takes. Note that due to multi-threading, adding up the individual times will be larger than the total query processing time.

Query plans can point to the root of performance issues. A few general directions:

- Avoid nested loop joins in favor of hash joins.
- A scan that does not include a filter pushdown for a filter condition that is later applied performs unnecessary IO. Try rewriting the query to apply a pushdown.
- Bad join orders where the cardinality of an operator explodes to billions of tuples should be avoided at all costs.

[3] EXPLAIN: Inspect Query Plans
https://duckdb.org/docs/stable/guides/meta/explain
```sql
EXPLAIN SELECT * FROM tbl;
```

The `EXPLAIN` statement displays the physical plan, i.e., the query plan that will get executed,
and is enabled by prepending the query with `EXPLAIN`.
The physical plan is a tree of operators that are executed in a specific order to produce the result of the query.
To generate an efficient physical plan, the query optimizer transforms the existing physical plan into a better physical plan.

To demonstrate, see the below example:

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

EXPLAIN
    SELECT name
    FROM students
    JOIN exams USING (sid)
    WHERE name LIKE 'Ma%';
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Pragmas > EXPLAIN Output
https://duckdb.org/docs/stable/configuration/pragmas
The output of [`EXPLAIN`]({% link docs/current/sql/statements/profiling.md %}) can be configured to show only the physical plan.

The default configuration of `EXPLAIN`:

```sql
SET explain_output = 'physical_only';
```

To only show the optimized query plan:

```sql
SET explain_output = 'optimized_only';
```

To show all query plans:

```sql
SET explain_output = 'all';
```

[6] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent generating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[7] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_CREATE_PLAN`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent creating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[8] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_COLUMN_BINDING`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent binding the columns in the logical plan to physical columns |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[9] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_RESOLVE_TYPES`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent resolving the types in the logical plan to physical types |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[10] PHP Client > Quick Start
https://duckdb.org/docs/stable/clients/tertiary_clients/php
```php
DuckDB::sql("SELECT 'quack' as my_column")->print();    
```

```text
-------------------
| my_column       |
-------------------
| quack           |
-------------------
```

The function we used here, `DuckDB::sql()`, performs the query in a new
in-memory database which is destroyed after retrieving the result.

This is not the most common use case, let's see how to get a persistent connection.
````

**Answer to label**

```text
This will display the physical plan, which is a tree of operators that are executed in a specific order to produce the result of the query.
```

LABEL: true
NOTE: 

---

## Item 16 of 63

**Question**

> How can I store an image in DuckDB?

**Passages shown to the model**

````text
[1] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[2] dagster-duckdb integration reference > DuckDB I/O manager > Using the DuckDB I/O manager with other I/O managers
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may have assets that you don't want to store in DuckDB. You can provide an I/O manager to each asset using the `io_manager_key` parameter in the  decorator:

In this example:

- The `iris_dataset` asset uses the I/O manager bound to the key `warehouse_io_manager` and `iris_plots` uses the I/O manager bound to the key `blob_io_manager`
- In the  object, we supply the I/O managers for those keys
- When the assets are materialized, the `iris_dataset` will be stored in DuckDB, and `iris_plots` will be saved in Amazon S3

[3] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager > Step 2: Create tables in DuckDB \{#option-2-step-2} > Store a Dagster asset as a table in DuckDB
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
To store data in DuckDB using the DuckDB I/O manager, you can simply return a Pandas DataFrame from your asset. Dagster will handle storing and loading your assets in DuckDB.

In this example, you're defining an asset that fetches the Iris dataset as a Pandas DataFrame, renames the columns, then returns the DataFrame. The type signature of the function tells the I/O manager what data type it is working with, so it is important to include the return type `pd.DataFrame`.

When Dagster materializes the `iris_dataset` asset using the configuration from [Step 1: Configure the DuckDB I/O manager](#step-1-configure-the-duckdb-io-manager), the DuckDB I/O manager will create the table `IRIS.IRIS_DATASET` if it does not exist and replace the contents of the table with the value returned from the `iris_dataset` asset.

**Make an existing table available in Dagster**

[4] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
You may want to use an I/O manager to handle storing DataFrames as tables in DuckDB and loading DuckDB tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in DuckDB, but Dagster also supports using PySpark and Polars DataFrames with DuckDB. The concepts from this guide apply to working with PySpark and Polars DataFrames, and you can learn more about setting up and using the DuckDB I/O manager with PySpark and Polars DataFrames in the [reference guide](/integrations/libraries/motherduck/reference).

[5] I/O managers > Using I/O managers in assets \{#io-in-assets}
https://docs.dagster.io/guides/build/io-managers
Consider the following example, which contains assets that construct a DuckDB connection object, read data from an upstream table, apply some in-memory transform, and write the result to a new table in DuckDB:

Using an I/O manager would remove the code that reads and writes data from the assets themselves, instead delegating it to the I/O manager. The assets would be left only with the code that applies transformations or retrieves the initial CSV file.

To load upstream assets using an I/O manager, specify the asset as an input parameter to the asset function. In this example, the `DuckDBPandasIOManager` I/O manager will read the DuckDB table with the same name as the upstream asset (`raw_sales_data`) and pass the data to `clean_sales_data` as a Pandas DataFrame.

To store data using an I/O manager, return the data in the asset function. The returned data must be a valid type. This example uses Pandas DataFrames, which the `DuckDBPandasIOManager` will write to a DuckDB table with the same name as the asset.

Refer to the individual I/O manager documentation for details on valid types and how they store data.

[6] dagster-duckdb integration reference > DuckDB I/O manager > Storing partitioned assets
https://docs.dagster.io/integrations/libraries/motherduck/reference
The DuckDB I/O manager supports storing and loading partitioned data. To correctly store and load data from the DuckDB table, the DuckDB I/O manager needs to know which column contains the data defining the partition bounds. The DuckDB I/O manager uses this information to construct the correct queries to select or replace the data.

In the following sections, we describe how the I/O manager constructs these queries for different types of partitions.

To store static partitioned assets in DuckDB, specify `partition_expr` metadata on the asset to tell the DuckDB I/O manager which column contains the partition data:

Dagster uses the `partition_expr` metadata to craft the `SELECT` statement when loading the partition in the downstream asset. When loading a static partition (or multiple static partitions), the following statement is used:

```sql
SELECT *
 WHERE [partition_expr] in ([selected partitions])
```

When the `partition_expr` value is injected into this statement, the resulting SQL query must follow DuckDB's SQL syntax. Refer to the [DuckDB documentation](https://duckdb.org/docs/sql/query_syntax/select) for more information.

[7] Copying an In-Memory Database to a File
https://duckdb.org/docs/stable/guides/snippets/copy_in-memory_database_to_file
Imagine the following situation – you started DuckDB in in-memory mode but would like to persist the state of your database to disk.
To achieve this, **attach to a new disk-based database** and use the [`COPY FROM DATABASE ... TO` command]({% link docs/current/sql/statements/copy.md %}#copy-from-database--to):

```sql
ATTACH 'my_database.db';
COPY FROM DATABASE memory TO my_database;
DETACH my_database;
```

> Ensure that the disk-based database file does not exist before attaching to it.

[8] Using Google BigQuery with Dagster > Option 2: Using the BigQuery I/O manager
https://docs.dagster.io/integrations/libraries/gcp/bigquery/using-bigquery-with-dagster
While using an I/O manager is not required, you may want to use an I/O manager to handle storing DataFrames as tables in BigQuery and loading BigQuery tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in BigQuery, but Dagster also supports using PySpark DataFrames with BigQuery. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the BigQuery I/O manager with PySpark DataFrames in the [reference guide](/integrations/libraries/gcp/bigquery/reference).

[9] Connect > Persistence > In-Memory Database
https://duckdb.org/docs/stable/connect/overview
DuckDB can operate in in-memory mode. In most clients, this can be activated by passing the special value `:memory:` as the database file or omitting the database file argument. In in-memory mode, no data is persisted to disk, therefore, all data is lost when the process finishes.

[10] Unconnected inputs in op jobs > Working with input managers > Providing an input manager for unconnected inputs
https://docs.dagster.io/guides/build/jobs/unconnected-inputs
When you have an op at the beginning of a job that operates on data from an external source, you might wish to separate that I/O from your op's business logic, in the same way you would with an I/O manager if the op were loading from an upstream output.

Use the following tabs to learn about how to achieve this in Dagster.

In this example, we wrote a function to load the input and decorated it with :

In this example, we defined a class that implements the  interface:

To use `Table1InputManager` to store outputs or override the `load_input` method of an I/O manager used elsewhere in the job, another option is to implement an instance of :

In any of the examples in Option 1 or Option 2, setting the `input_manager_key` on an `In` controls how that input is loaded.
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: true
NOTE: 

---

## Item 17 of 63

**Question**

> How can I print the physical query plan without running the query in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
The format of `enable_profiling` can be specified as `query_tree`, `json`, `query_tree_optimizer`, or `no_output`.
Each format prints its output to the configured output, except `no_output`.

The default format is `query_tree`.
It prints the physical query plan and the metrics of each operator in the tree.

```sql
SET enable_profiling = 'query_tree';
```

Alternatively, `json` returns the physical query plan as JSON:

```sql
SET enable_profiling = 'json';
```

> Tip To visualize query plans, consider using the [DuckDB execution plan visualizer](https://db.cs.uni-tuebingen.de/explain/) developed by the [Database Systems Research Group at the University of Tübingen](https://github.com/DBatUTuebingen).

To return the physical query plan, including optimizer and planner metrics:

```sql
SET enable_profiling = 'query_tree_optimizer';
```

[2] Tuning Workloads > Profiling
https://duckdb.org/docs/stable/guides/performance/how_to_tune_workloads
If your queries are not performing as well as expected, it’s worth studying their query plans:

- Use [`EXPLAIN`]({% link docs/current/guides/meta/explain.md %}) to print the physical query plan without running the query.
- Use [`EXPLAIN ANALYZE`]({% link docs/current/guides/meta/explain_analyze.md %}) to run and profile the query. This will show the CPU time that each step in the query takes. Note that due to multi-threading, adding up the individual times will be larger than the total query processing time.

Query plans can point to the root of performance issues. A few general directions:

- Avoid nested loop joins in favor of hash joins.
- A scan that does not include a filter pushdown for a filter condition that is later applied performs unnecessary IO. Try rewriting the query to apply a pushdown.
- Bad join orders where the cardinality of an operator explodes to billions of tuples should be avoided at all costs.

[3] EXPLAIN: Inspect Query Plans
https://duckdb.org/docs/stable/guides/meta/explain
```sql
EXPLAIN SELECT * FROM tbl;
```

The `EXPLAIN` statement displays the physical plan, i.e., the query plan that will get executed,
and is enabled by prepending the query with `EXPLAIN`.
The physical plan is a tree of operators that are executed in a specific order to produce the result of the query.
To generate an efficient physical plan, the query optimizer transforms the existing physical plan into a better physical plan.

To demonstrate, see the below example:

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

EXPLAIN
    SELECT name
    FROM students
    JOIN exams USING (sid)
    WHERE name LIKE 'Ma%';
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Pragmas > EXPLAIN Output
https://duckdb.org/docs/stable/configuration/pragmas
The output of [`EXPLAIN`]({% link docs/current/sql/statements/profiling.md %}) can be configured to show only the physical plan.

The default configuration of `EXPLAIN`:

```sql
SET explain_output = 'physical_only';
```

To only show the optimized query plan:

```sql
SET explain_output = 'optimized_only';
```

To show all query plans:

```sql
SET explain_output = 'all';
```

[6] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent generating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[7] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_CREATE_PLAN`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent creating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[8] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_COLUMN_BINDING`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent binding the columns in the logical plan to physical columns |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[9] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_RESOLVE_TYPES`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent resolving the types in the logical plan to physical types |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[10] PHP Client > Quick Start
https://duckdb.org/docs/stable/clients/tertiary_clients/php
```php
DuckDB::sql("SELECT 'quack' as my_column")->print();    
```

```text
-------------------
| my_column       |
-------------------
| quack           |
-------------------
```

The function we used here, `DuckDB::sql()`, performs the query in a new
in-memory database which is destroyed after retrieving the result.

This is not the most common use case, let's see how to get a persistent connection.
````

**Answer to label**

```text
To print the physical query plan without running the query in DuckDB, you can use the `EXPLAIN` statement. This statement displays the physical plan, i.e., the query plan that will get executed, and is enabled by prepending the query with `EXPLAIN`. For example, `EXPLAIN SELECT * FROM tbl;` will show the physical plan for the query `SELECT * FROM tbl;` [3].
```

LABEL: true
NOTE: 

---

## Item 18 of 63

**Question**

> How do I adjust the local startup timeout for the code server in Dagster?

**Passages shown to the model**

````text
[1] dagster.yaml reference > Configuration options > `code_servers`
https://docs.dagster.io/deployment/oss/dagster-yaml
Configures how Dagster loads code in a code location.

```yaml
code_servers:
  local_startup_timeout: 360
```

[2] Instance configuration > Configuration reference > gRPC servers
https://docs.dagster.io/deployment/oss/oss-instance-configuration
The `code_servers` key allows you to configure how Dagster loads the code in a [code location](/guides/build/projects).

When you aren't [running your own gRPC server](/guides/build/projects/workspaces/workspace-yaml#grpc-server), the webserver and the Dagster daemon load your code from a gRPC server running in a subprocess. By default, if your code takes more than 180 seconds to load, Dagster assumes that it's hanging and stops waiting for it to load.

If you expect that your code will take longer than 180 seconds to load, set the `code_servers.local_startup_timeout` key. The value should be an integer that indicates the maximum timeout, in seconds.

[3] Dagster & Sigma (Pythonic) > Handling Sigma API rate limits and timeouts
https://docs.dagster.io/integrations/libraries/sigma/sigma-pythonic
Workbook loading against the Sigma API can hit rate limits or timeouts when a code location starts up, especially with large Sigma organizations. A typical symptom looks like:

```text
aiohttp.client_exceptions.ConnectionTimeoutError: Connection timeout to host https://api.sigmacomputing.com/v2/workbooks/...
```

Two adjustments usually resolve this:

1. Raise the local startup timeout for the code server in your Dagster instance configuration:

```yaml
   code_servers:
     local_startup_timeout: 600
   ```

2. Reduce the data fetched at load time by skipping lineage and column metadata you don't need:

```python
   sigma_assets = load_sigma_asset_specs_with_retry(
       organization=sigma_organization,
       fetch_lineage_data=False,
       fetch_column_data=False,
   )
   ```

If you continue to hit rate limits in CI, newer CI-focused APIs in `dagster-sigma` are designed to avoid this by loading definitions without polling per-workbook detail endpoints. Upgrade to a recent version of the integration to access them.

[4] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[5] Troubleshooting sensor timeouts > Step 4: Increase the sensor timeout > Dagster Open Source (OSS)
https://docs.dagster.io/deployment/troubleshooting/sensor-timeouts
In Dagster OSS, the timeout can be increased using the `DAGSTER_SENSOR_GRPC_TIMEOUT_SECONDS` environment variable. In OSS, the Dagster daemon sends requests directly to the user code servers. In both the daemon and code servers, the following can all be bottlenecks:

- CPU
- Memory
- Maximum request throughput

The number of workers available on the code server can be configured using the `DAGSTER_GRPC_MAX_WORKERS` environment variable. The number of workers available to the sensor daemon can be configured in the [`dagster.yaml`](/deployment/oss/dagster-yaml) sensor settings:

```yaml
sensors:
  use_threads: true
  num_workers: 8
```

[6] Configuration reference > Per-deployment configuration
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
```yaml
# dagster.yaml
instance_class:
  module: dagster_cloud
  class: DagsterCloudAgentInstance

dagster_cloud_api:
  agent_token: <Agent Token String>
  deployments:
    - <Deployment Name>
    - <Optional Additional Deployment Name>
  branch_deployments: <true|false>

user_code_launcher:
  module: dagster_cloud.workspace.ecs
  class: EcsUserCodeLauncher
  config:
    cluster: <Cluster Name>
    subnets:
      - <Subnet Id 1>
      - <Subnet Id 2>
    security_group_ids:
      - <Security Group ID>
    service_discovery_namespace_id: <Service Discovery Namespace Id>
    service_discovery_role_arn: <Optional IAM Role ARN for cross-account Cloud Map>
    execution_role_arn: <Task Execution Role Arn>
    task_role_arn: <Task Role Arn>
    log_group: <Log Group Name>
    launch_type: <"FARGATE"|"EC2">
    server_process_startup_timeout: <Timeout in seconds>
    ecs_timeout: <Timeout in seconds>
    server_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'
    server_sidecar_containers:
      - name: SidecarName
        image: SidecarImage
        <Additional container fields>
    run_resources:
      cpu: '<CPU value>'
      memory: '<Memory value>'

[7] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Local artifact storage | `local_artifact_storage` | Configures storage for artifacts that require a local disk or when using the filesystem I/O manager ( ).                                        |
| Telemetry              | `telemetry`              | Used to opt in/out of Dagster collecting anonymized usage statistics.                                                                           |
| gRPC servers           | `code_servers`           | Configures how Dagster loads the code in a code location.                                                                                       |
| Data retention         | `data_retention`         | Controls how long Dagster retains certain types of data that have diminishing value over time, such as schedule/sensor tick data.               |
| Sensor evaluation      | `sensors`                | Controls how sensors are evaluated.                                                                                                             |
| Schedule evaluation    | `schedules`              | Controls how schedules are evaluated.                                                                                                           |

[8] Configuration reference > Per-deployment configuration > user_code_launcher properties
https://docs.dagster.io/deployment/dagster-plus/hybrid/amazon-ecs/configuration-reference
| config.server_process_startup_timeout | The amount of time, in seconds, to wait for code to import when launching a new service for a code location. If your code takes an unusually long time to load after your ECS task starts up and results in timeouts in the **Deployment** tab, you can increase this setting above the default. **Note** This setting isn't applicable to the time it takes for a job to execute. • **Default** - 180 (seconds)                                                                                                                                                                                                                                                                                                                                    |

[9] workspace.yaml reference (Dagster OSS) > Running your own gRPC server
https://docs.dagster.io/guides/build/projects/workspaces/workspace-yaml
By default, Dagster tools automatically create a process on your local machine for each of your code locations. However, it's also possible to run your own gRPC server that's responsible for serving information about your code locations. This can be useful in more complex system architectures that deploy user code separately from the Dagster webserver.

- [Initializing the server](#initializing-the-server)
- [Specifying a Docker image](#specifying-a-docker-image)

[10] Use MCP servers with the dbt Wizard CLI > Use MCP servers with the  CLI > Configuration keys
https://docs.getdbt.com/docs/dbt-ai/wizard-mcp
| `enabled` | Both | Whether the server is active. Defaults to `true`. |
| `required` | Both | When `true`, `wizard exec` errors if this server fails to initialize. |
| `enabled_tools` | Both | Allowlist of tool names to expose from the server. |
| `disabled_tools` | Both | Blocklist of tool names to hide from the server. |
| `default_tools_approval_mode` | Both | Default approval mode for this server's tools: `prompt` (ask before each call) or `auto`/`approve` (run without asking, which behave the same). |
| `startup_timeout_sec` | Both | How long to wait for the server to start and list its tools. |
| `tool_timeout_sec` | Both | How long to wait for an individual tool call. |

Set per-tool approvals with a `[mcp_servers.NAME.tools.TOOL_NAME]` block and an `approval_mode` of `auto`, `prompt`, or `approve`:

```toml
[mcp_servers.github.tools.create_pull_request]
approval_mode = "approve"
```
````

**Answer to label**

```text
The local startup timeout for the code server in Dagster can be adjusted by setting the `code_servers.local_startup_timeout` key in the instance configuration. The value should be an integer that indicates the maximum timeout, in seconds. [2][3]
```

LABEL: true
NOTE: 

---

## Item 19 of 63

**Question**

> How do I include a single quote in a string literal in duckdb?

**Passages shown to the model**

````text
[1] Literal Types > String Literals > Escape String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
To escape a single quote (apostrophe) character in a string literal, use `''`. For example, `SELECT '''' AS s` returns `'`.

To enable some common escape sequences, such as `\n` for the newline character, prefix a string literal with `e` (or `E`).

```sql
SELECT e'Hello\nworld' AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

The following backslash escape sequences are supported:

| Escape sequence | Name | ASCII code |
|:--|:--|--:|
| `\b` | backspace | 8 |
| `\f` | form feed | 12 |
| `\n` | newline | 10 |
| `\r` | carriage return |  13 |
| `\t` | tab | 9 |

[2] About cross-database macros > Cross-database macros > SQL expressions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
A SQL expression may take forms like the following:
- function
- column name
- date literal
- string literal
- &lt;other data type&gt; literal (number, etc)
- `NULL`

Example:
Suppose there is an `orders` table with a column named `order_date`. The following shows 3 different types of expressions:

```sql
select
    date_trunc(month, order_date) as expression_function,
    order_date as expression_column_name,
    '2016-03-09' as expression_date_literal,
    'Pennsylvania' as expression_string_literal,
    3 as expression_number_literal,
    NULL as expression_null,
from orders
```

Note that the string literal example includes single quotes. (Note: the string literal character may vary per database. For this example, we suppose a single quote.) To refer to a SQL string literal in Jinja, surrounding double quotes are required.

So within Jinja, the string values would be:
- `"date_trunc(month, order_date)"`
- `"order_date"`
- `"'2016-03-09'"`
- `"'Pennsylvania'"`
- `"NULL"`

[3] About cross-database macros > Cross-database macros > String literal functions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
### escape_single_quotes
__Args__:

* `value`: Jinja string literal value

This macro adds escape characters for any single quotes within the provided string literal. Note: if given a column, it will only operate on the column _name_, not the values within the column.

To escape quotes for column values, consider a macro like [replace](#replace) or a regular expression replace.

**Usage**:

```sql
{{ dbt.escape_single_quotes("they're") }}
{{ dbt.escape_single_quotes("ain't ain't a word") }}
```

**Sample Output (PostgreSQL)**:

```sql
they''re
ain''t ain''t a word
```

### string_literal
__Args__:

* `value`: Jinja string value

This macro converts a Jinja string into a SQL string literal.

To cast column values to a string, consider a macro like [safe_cast](#safe_cast) or an ordinary cast.

**Usage**:

```sql
select {{ dbt.string_literal("Pennsylvania") }}
```

**Sample Output (PostgreSQL)**:

```sql
select 'Pennsylvania'
```

[4] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Auto-materialize       | `auto_materialize`       | Controls how assets are auto-materialized.                                                                                                      |
| Backfills              | `backfills`              | Controls how backfills are processed.                                                                                                           |

Environment variables in YAML configuration are supported by using an `env:` key instead of a literal string value. Sample configurations in this reference include examples using environment variables.

[5] Execution Format > Vector Format > Constant Vectors
https://duckdb.org/docs/stable/internals/vector
Constant vectors are physically stored as a single constant value.

Constant vectors are useful when data elements are repeated – for example, when representing the result of a constant expression in a function call, the constant vector allows us to only store the value once.

```sql
SELECT lst || 'duckdb'
FROM range(1000) tbl(lst);
```

Since `duckdb` is a string literal, the value of the literal is the same for every row. In a flat vector, we would have to duplicate the literal 'duckdb' once for every row. The constant vector allows us to only store the literal once.

Constant vectors are also emitted by the storage when decompressing from constant compression.

[6] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
DuckDB supports dollar-quoted string literals, which are surrounded by double-dollar symbols (`$$`):

```sql
SELECT $$Hello
world$$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

```sql
SELECT $$The price is $9.95$$ AS msg;
```

|        msg         |
|--------------------|
| The price is $9.95 |

Even more, you can insert alphanumeric tags in the double-dollar symbols to allow for the use of regular double-dollar symbols *within* the string literal:

```sql
SELECT $tag$ this string can contain newlines,
'single quotes',
"double quotes",
and $$dollar quotes$$ $tag$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

[7] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
```text
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                              msg                                               │
│                                            varchar                                             │
├────────────────────────────────────────────────────────────────────────────────────────────────┤
│  this string can contain newlines,\n'single quotes',\n"double quotes",\nand $$dollar quotes$$  │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

[Implicit concatenation](#implicit-string-literal-concatenation) only works for single-quoted string literals, not with dollar-quoted ones.

[8] Expression API > Constant Expression
https://duckdb.org/docs/stable/clients/python/expression
This expression contains a single value.

```python
import duckdb
import pandas as pd

df = pd.DataFrame({
    'a': [1, 2, 3, 4],
    'b': [True, None, False, True],
    'c': [42, 21, 13, 14]
})

const = duckdb.ConstantExpression('hello')
duckdb.df(df).select(const).show()
```

```text
┌─────────┐
│ 'hello' │
│ varchar │
├─────────┤
│ hello   │
│ hello   │
│ hello   │
│ hello   │
└─────────┘
```

[9] About cross-database macros > Cross-database macros > All functions (alphabetical)
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
[**String functions**](#string-functions)
- [concat](#concat)
- [hash](#hash)
- [length](#length)
- [position](#position)
- [replace](#replace)
- [right](#right)
- [split_part](#split_part)

[**String literal functions**](#string-literal-functions)
- [escape_single_quotes](#escape_single_quotes)
- [string_literal](#string_literal)

[**Aggregate and window functions**](#aggregate-and-window-functions)
- [any_value](#any_value)
- [bool_or](#bool_or)
- [listagg](#listagg)

[**Cast functions**](#cast-functions)
- [cast](#cast)
- [cast_bool_to_text](#cast_bool_to_text)
- [safe_cast](#safe_cast)

[**Comparison functions**](#comparison-functions)
- [equals](#equals)

[**Date and time functions**](#date-and-time-functions)
- [date](#date)
- [dateadd](#dateadd)
- [datediff](#datediff)
- [date_trunc](#date_trunc)
- [last_day](#last_day)

[10] Literal Types > String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
String literals are delimited using single quotes (`'`, apostrophe) and result in `STRING_LITERAL` values.
Note that double quotes (`"`) cannot be used as string delimiter character: instead, double quotes are used to delimit [quoted identifiers]({% link docs/current/sql/dialect/keywords_and_identifiers.md %}#identifiers).
````

**Answer to label**

```text
To enable some common escape sequences, such as 
 for the newline character, prefix a string literal with e (or E) [1].
```

LABEL: true
NOTE: 

---

## Item 20 of 63

**Question**

> How do I get the numeric value of an enum value in DuckDB?

**Passages shown to the model**

```text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[2] Values > API Reference Overview > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[3] Enum Functions
https://duckdb.org/docs/stable/sql/functions/enum
| Name | Description |
|:--|:-------|
| [`enum_code(enum_value)`](#enum_codeenum_value) | Returns the (0-based) numeric value backing the given enum value. |
| [`enum_first(enum)`](#enum_firstenum) | Returns the first value of the input enum type. |
| [`enum_last(enum)`](#enum_lastenum) | Returns the last value of the input enum type. |
| [`enum_range(enum)`](#enum_rangeenum) | Returns all values of the input enum type as an array. |
| [`enum_range_boundary(enum, enum)`](#enum_range_boundaryenum-enum) | Returns the range between the two given enum values as an array. |

[4] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/api
* `value`: A duckdb_value containing an enum

[5] Values > API Reference Overview > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/value
* `value`: A duckdb_value containing an enum

[6] Enum Functions > `enum_code(enum_value)`
https://duckdb.org/docs/stable/sql/functions/enum
| **Description** | Returns the (0-based) numeric value backing the given enum value. |
| **Example** | `enum_code('happy'::mood)` |
| **Result** | `2` |

[7] Complete API > API Reference Overview > Expression Interface > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[8] Values > API Reference Overview > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[9] Complete API > API Reference Overview > Value Interface
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);

[10] Values > API Reference Overview
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);
```

**Answer to label**

```text
To get the numeric value of an enum value in DuckDB, you can use the `duckdb_get_enum_value` function, which returns the (0-based) numeric value backing the given enum value [3][6].
```

LABEL: true
NOTE: 

---

## Item 21 of 63

**Question**

> How can I compute the hash of a query in a test file?

**Passages shown to the model**

````text
[1] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Besides direct result verification, the sqllogic test suite also has the option of using MD5 hashes for value comparisons. A test using hashes for result verification looks like this:

```sql
query I
SELECT g, string_agg(x,',') FROM strings GROUP BY g
----
200 values hashing to b8126ea73f21372cdb3f2dc483106a12
```

This approach is useful for reducing the size of tests when results have many output rows. However, it should be used sparingly, as hash values make the tests more difficult to debug if they do break.

After it is ensured that the system outputs the correct result, hashes of the queries in a test file can be computed by adding `mode output_hash` to the test file. For example:

```sql
mode output_hash

query II
SELECT 42, 84 UNION ALL SELECT 10, 20;
----
42	84
10	20
```

The expected output hashes for every query in the test file will then be printed to the terminal, as follows:

[2] sqllogictest Introduction
https://duckdb.org/docs/stable/dev/sqllogictest/intro
For testing plain SQL, we use an extended version of the SQL logic test suite, adopted from [SQLite](https://www.sqlite.org/sqllogictest/doc/trunk/about.wiki). Every test is a single self-contained file located in the `test/sql` directory.
To run tests located outside of the default `test` directory, specify `--test-dir ` and make sure provided test file paths are relative to that root directory.

The test describes a series of SQL statements, together with either the expected result, a `statement ok` indicator, or a `statement error` indicator. An example of a test file is shown below:

```sql
# name: test/sql/projection/test_simple_projection.test
# group [projection]

# enable query verification
statement ok
PRAGMA enable_verification

# create table
statement ok
CREATE TABLE a (i INTEGER, j INTEGER);

# insertion: 1 affected row
statement ok
INSERT INTO a VALUES (42, 84);

query II
SELECT * FROM a;
----
42	84
```

[3] Python API > Connection Options > Persistent Storage
https://duckdb.org/docs/stable/clients/python/overview
The `duckdb.connect(dbname)` creates a connection to a **persistent** database.
Any data written to that connection will be persisted, and can be reloaded by reconnecting to the same file, both from Python and from other DuckDB clients.

```python
import duckdb

# create a connection to a file called 'file.db'
con = duckdb.connect("file.db")
# create a table and load data into it
con.sql("CREATE TABLE test (i INTEGER)")
con.sql("INSERT INTO test VALUES (42)")
# query the table
con.table("test").show()
# explicitly close the connection
con.close()
# Note: connections also closed implicitly when they go out of scope
```

You can also use a context manager to ensure that the connection is closed:

```python
import duckdb

with duckdb.connect("file.db") as con:
    con.sql("CREATE TABLE test (i INTEGER)")
    con.sql("INSERT INTO test VALUES (42)")
    con.table("test").show()
    # the context manager closes the connection automatically
```

[4] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
```text
================================================================================
SQL Query
SELECT 42, 84 UNION ALL SELECT 10, 20;
================================================================================
4 values hashing to 498c69da8f30c24da3bd5b322a2fd455
================================================================================
```

In a similar manner, `mode output_result` can be used to force the program to print the result to the terminal for every query run in the test file.

[5] Test object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-test
When querying for a `test`, the following fields are available:

[6] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |

[7] Blob Functions > `md5(blob)`
https://duckdb.org/docs/stable/sql/functions/blob
| **Description** | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| **Example** | `md5('\xAA\xBB'::BLOB)` |
| **Result** | `58cea1f6b2b06520613e09af90dc1c47` |

[8] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-environment-applied-tests
When querying for `tests`, you can use the following fields:

[9] Blob Functions
https://duckdb.org/docs/stable/sql/functions/blob
| [`md5(blob)`](#md5blob) | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| [`md5_number(blob)`](#md5_numberblob) | Returns the MD5 hash of the `blob` as a `HUGEINT`. |
| [`octet_length(blob)`](#octet_lengthblob) | Number of bytes in `blob`. |
| [`read_blob(source)`](#read_blobsource) | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `BLOB`. See the [`read_blob` guide]({% link docs/current/guides/file_formats/read_file.md %}#read_blob) for more details. |
| [`repeat(blob, count)`](#repeatblob-count) | Repeats the `blob` `count` number of times. |
| [`sha1(blob)`](#sha1blob) | Returns a `VARCHAR` with the SHA-1 hash of the `blob`. |
| [`sha256(blob)`](#sha256blob) | Returns a `VARCHAR` with the SHA-256 hash of the `blob`. |
| [`to_base64(blob)`](#to_base64blob) | Converts a `blob` to a base64 encoded string. |
| [`to_hex(blob)`](#hexblob) | Alias for `hex`. |
| [`unbin(value)`](#unbinvalue) | Converts a `value` from binary representation to a blob. |
| [`unhex(value)`](#unhexvalue) | Converts a `value` from hexadecimal representation to a blob. |

<!-- markdownlint-enable MD056 -->

[10] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-tests
When querying for `tests`, the following fields are available:
````

**Answer to label**

```text
To compute the hash of a query in a test file, you can use the `md5` function, as demonstrated in [7] Blob Functions > `md5(blob)` [7].
```

LABEL: false
NOTE: 

---

## Item 22 of 63

**Question**

> How do I configure a job to start only after another job has finished?

**Passages shown to the model**

````text
[1] Deploy jobs > Create and schedule jobs {#create-and-schedule-jobs} > Scheduled jobs and `state:modified`
https://docs.getdbt.com/docs/deploy/deploy-jobs
### Trigger on job completion  
To _chain_ deploy jobs together:
1. In the **Triggers** section, enable the **Run when another job finishes** option.
2. Select the project that has the deploy job you want to run after completion.
3. Specify the upstream (parent) job that, when completed, will trigger your job.
   - You can also use the [Create Job API](/dbt-cloud/api-v2#/operations/Create%20Job) to do this.
4. In the **Completes on** option, select the job run status(es) that will [enqueue](/docs/deploy/job-scheduler#scheduler-queue) the deploy job.

5. You can set up a configuration where an upstream job triggers multiple downstream (child) jobs and jobs in other projects. You must have proper [permissions](/docs/platform/manage-access/enterprise-permissions#project-role-permissions) to the project and job to configure the trigger.

If another job triggers your job to run, you can find a link to the upstream job in the [run details section](/docs/deploy/run-visibility#job-run-details).

[2] Productionize your dbt Databricks project > Create and schedule a production job
https://docs.getdbt.com/guides/productionize-your-dbt-databricks-project
- If you want your  job scheduled by another orchestrator, like Databricks Workflows, see the [Advanced Considerations](#advanced-considerations) section below.

This is just one example of an all-or-nothing command list designed to minimize wasted computing. The [job command list](/docs/deploy/job-commands) and [selectors](/reference/node-selection/syntax) provide a lot of flexibility on how your DAG will execute. You may want to design yours to continue running certain models if others fail. You may want to set up multiple jobs to refresh models at different frequencies. See our [Job Creation Best Practices discourse](https://discourse.getdbt.com/t/job-creation-best-practices-in-dbt-cloud-feat-my-moms-lasagna/2980) for more job design suggestions.

After your job is set up and runs successfully, configure your **[project artifacts](/docs/deploy/artifacts)** to make this job inform your production docs site and data sources dashboard that can be reached from the UI.

This will be our main production job to refresh data that will be used by end users. Another job everyone should include in their dbt project is a continuous integration job.

[3] Airflow and dbt > Introduction
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
Many organizations already use [Airflow](https://airflow.apache.org/) to orchestrate their data workflows.  works great with Airflow, letting you execute your dbt code in  while keeping orchestration duties with Airflow. This ensures your project's metadata (important for tools like ) is available and up-to-date, while still enabling you to use Airflow for general tasks such as:

- Scheduling other processes outside of dbt runs
- Ensuring that a [dbt job](/docs/deploy/job-scheduler) kicks off before or after another process outside of 
- Triggering a dbt job only after another has completed

In this guide, you'll learn how to:

1. Create a working local Airflow environment
2. Invoke a  job with Airflow
3. Reuse tested and trusted Airflow code for your specific use cases

You’ll also gain a better understanding of how this will:

- Reduce the cognitive load when building and maintaining pipelines
- Avoid dependency hell (think: `pip install` conflicts)
- Define clearer handoff of workflows between data engineers and analytics engineers

[4] Continuous deployment in dbt > Trigger jobs with automation or APIs
https://docs.getdbt.com/docs/deploy/continuous-deployment
[Merge jobs](/docs/deploy/merge-jobs) and [deploy jobs](/docs/deploy/deploy-jobs) start from your [ provider](/docs/platform/git/configure-git) or from other triggers you configure inside . Merge jobs that react to merges use the webhook flow summarized in [How merge jobs work](#how-merge-jobs-work) below and detailed under [Set up job trigger on Git merge](/docs/deploy/merge-jobs#set-up-merge-jobs).

To start the same merge or deployment job from your own tooling, use the [Administrative API](/docs/dbt-apis/admin-api) and [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run). Configure and validate the job in  first, note the account and job identifiers from the deployment URL or job settings, authenticate with [service tokens](/docs/dbt-apis/service-tokens) or [personal access tokens](/docs/dbt-apis/user-tokens), assemble the HTTPS request headers and JSON body from [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run), then monitor the resulting run alongside any webhook-triggered executions in job history.

[5] About state-aware orchestration > About state-aware orchestration > Optimizing builds with state-aware orchestration > Handling concurrent jobs
https://docs.getdbt.com/docs/deploy/state-aware-about
- If both jobs reach the same model at exactly the same time, one job waits until the other finishes. This is to prevent collisions in the data warehouse when two jobs try to build the same model at the same time.
- After the first job finishes building the model, the second job still checks whether a rebuild is needed. If there are new data or code changes to incorporate, the second job builds the model again. If there are no changes and building the model would produce the same result, the second job reuses the model.

To prevent a job from being built too frequently even when the code or data state has changed, you can reduce build frequency by using the `build_after` config. For information on how to use `build_after`, refer to [Model freshness](/reference/resource-configs/freshness) and [Advanced configurations](/docs/deploy/state-aware-setup#advanced-configurations).

[6] Connect Decodable to dbt Core > Supported features
https://docs.getdbt.com/docs/local/connect-data-platform/decodable-setup
| Seeds | Yes | Running the `dbt seed` command performs the following steps for each specified seed:     Create a REST connection and an associated stream with the same name as the seed.   Activate the connection.   Send the data stored in the seed’s `.csv` file to the connection as events.  Deactivate the connection.   After the `dbt seed` command has finished running, you can access the seed's data on the newly created stream.  |
| Tests | Yes | The `dbt test` command behaves differently depending on the `materialize_tests` option set for the specified target.   If `materialize_tests = false`, then tests are only run after the preview job has completed and returned results. How long a preview job takes as well as what records are returned are defined by the `timeout` and `preview_start` configurations respectively.   If `materialize_tests = true`, then dbt persists the specified tests as pipeline/stream pairs in Decodable. Use this configuration to allow for continuous testing of your models. You can run a preview on the created stream with the Decodable CLI or web interface to monitor the results.  |

[7] Continuous integration jobs in dbt > Troubleshooting
https://docs.getdbt.com/docs/deploy/ci-jobs
This usually means the comparison manifest does not line up with your branch’s commits. Another job overwrote `manifest.json` with different settings, Production (or another deferred environment) advanced after someone else merged while your pull request stayed open, or the manifest is stale right after a merge. Built-in deferral targets an environment, not a hand-picked job ID.

To resolve this, merge or rebase the latest base branch into your pull request so your branch includes recent merges. To refresh the comparison manifest without waiting on a long deploy, use a [merge job](/docs/deploy/merge-jobs) in the same environment your CI job defers to. For example, one that runs `dbt parse --no-partial-parse` (or [`dbt compile`](/reference/commands/compile)) immediately after merges.

won't trigger a CI job run if the latest commit in a pull or merge request has already triggered a run for that job. However, some providers (like GitHub) will enforce the result of the existing run on multiple pull/merge requests.

Scenarios where  does not trigger a CI job with Azure DevOps:

[8] Job scheduler > Deactivation of jobs
https://docs.getdbt.com/docs/deploy/job-scheduler
To reduce unnecessary resource consumption and reduce contention for run slots in your account,  will deactivate a [deploy job](/docs/deploy/deploy-jobs) or a [CI job](/docs/deploy/ci-jobs) if it reaches 100 consecutive failing runs. A banner containing this message is displayed when a job is deactivated: "Job has been deactivated due to repeated run failures. To reactivate, verify the job is configured properly and run manually or reenable any trigger". When this happens, scheduled and triggered-to-run jobs will no longer be enqueued.

Jobs can also be deactivated when a  account is inactive. Account owners receive a warning after 90 days without account activity. If there is no activity for another 7 days,  deactivates jobs in the account. A banner containing this message is displayed when a job is deactivated because the account is inactive: "Job has been deactivated because the account is inactive. To reactivate, either log out and log back in to dbt, then wait up to 30 minutes for the system to reactivate the job, or manually edit and save the job."

[9] Setting up state-aware orchestration > Setting up state-aware orchestration > Example
https://docs.getdbt.com/docs/deploy/state-aware-setup
Let's use an example to illustrate how to customize our project so a model and its parent model are rebuilt only if they haven't been refreshed in the past 4 hours &mdash; even if a job runs more frequently than that.

A Jaffle shop has recently expanded globally and wanted to make savings. To reduce spend, they found out about 's state-aware orchestration and want to rebuild models only when needed. Maggie &mdash; the analytics engineer &mdash; wants to configure her dbt `jaffle_shop` project to only rebuild certain models if they haven't been refreshed in the last 4 hours, even if a job runs more often than that.

To do this, she uses the model `freshness` config. This config helps state-aware orchestration decide _when_ a model should be rebuilt.

Note that for every `freshness` config, you're required to set values for both `count` and `period`. This applies to all `freshness` types: `freshness.warn_after`, `freshness.error_after`, and `freshness.build_after`.

Refer to the following examples for using the `freshness` config in the model file, in the project YAML file, and in the config block of the `model.sql` file:

[10] Airflow and dbt > Create a dbt job
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
[Create a job in your  account](/docs/deploy/deploy-jobs#create-and-schedule-jobs), paying special attention to the information in the bullets below.

- Configure the job with the full commands that you want to include when this job kicks off. This sample code has Airflow triggering the  job and all of its commands, instead of explicitly identifying individual models to run from inside of Airflow.
- Ensure that the schedule is turned **off** since we’ll be using Airflow to kick things off.
- Once you hit `save` on the job, make sure you copy the URL and save it for referencing later. The url will look similar to this:

```html
https://YOUR_ACCESS_URL/#/accounts/{account_id}/projects/{project_id}/jobs/{job_id}/
```
````

**Answer to label**

```text
In the Triggers section, enable the Run when another job finishes option. Select the project that has the deploy job you want to run after completion. Specify the upstream (parent) job that, when completed, will trigger your job. You can also use the Create Job API to do this. [1]
```

LABEL: true
NOTE: 

---

## Item 23 of 63

**Question**

> How do I indicate which deployment should be used as the baseline when setting up a branch deployment via the CLI?

**Passages shown to the model**

````text
[1] Configuring branch deployments with GitHub or GitLab > Changing the base deployment
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments
The base deployment has two main purposes:

- It sets which [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) is used to propagate Dagster+ managed environment variables that are scoped for branch deployments.
- It is used in the UI to [track changes](/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking) to the branch deployment from its parent full deployment.

The default base for branch deployments is `prod`. To configure a different full deployment as the base, follow the steps in [Configuring branch deployments with the dagster-cloud CLI](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments-cli) to create a branch deployment using the `dagster-cloud` CLI, and specify the deployment with the optional `--base-deployment-name` parameter.

[2] Configuring CI/CD in Dagster+ > Other Git providers or local Git repository
https://docs.dagster.io/deployment/dagster-plus/deploying-code/configuring-ci-cd
This command updates the code locations in Dagster+. Once this finishes successfully, you should be able to see the code locations under the **Deployments** tab in Dagster+.

Creating branch deployments using the CLI requires some additional steps. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[3] Branch deployments > Supported platforms
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments
Branch deployments can be used with any Git or CI provider. However, setup is easiest with the Dagster GitHub Actions or Dagster GitLab CI/CD workflow, as parts of the process are automated. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[4] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).

[5] Deploying code to Dagster+
https://docs.dagster.io/deployment/dagster-plus/deploying-code
When deploying code to Dagster+, you can do the following:

- Create [full deployments](/deployment/dagster-plus/deploying-code/full-deployments), which are persistent, fully-featured deployments intended to run pipelines on a recurring basis (for example, persistent staging and dev environments).
- Set up [CI/CD](/deployment/dagster-plus/deploying-code/configuring-ci-cd) to continuously deploy code from a Git repository on push to the main branch.
- Set up [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments), which create ephemeral preview deployments of your Dagster code in Git branches, right in Dagster+, every time you create a branch and open a pull or merge request.

[6] Managing branch deployments across multiple deployments > Frequent use cases > Configuring branch deployments to be served by a single agent
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Ensure that one and only one agent is configured to serve branch deployments. See `dagster_cloud_api.branch_deployments` in `dagster.yaml` (for Docker, local, and ECS agents) or `dagsterCloud.branchDeployments` in the Helm chart (for Kubernetes agents).

Given a 'development' and a 'production' deployment, and the intention to only run branch deployments in development, the development deployment's agent(s) should be configured to `branch_deployments = true` and the production deployment agent(s) should be configured to `branch_deployments = false`.

[7] Using environment variables and secrets in Dagster code > Parameterizing pipeline behavior > Dagster+ branch deployments
https://docs.dagster.io/guides/operate/configuration/using-environment-variables-and-secrets
This section is only applicable to Dagster+.

You can determine the current deployment type ([branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments) or [full deployment](/deployment/dagster-plus/deploying-code/full-deployments)) at runtime with the `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` environment variable. Using this information, you can write code that executes differently when in a branch deployment or a full deployment.

```python
def get_current_env():
    is_branch_depl = os.getenv("DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT") == "1"
    assert is_branch_depl != None  # env var must be set
    return "branch" if is_branch_depl else "prod"
```

This function checks the value of `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` and, if equal to `1`, returns a variable with the value of `branch`. This indicates that the current deployment is a branch deployment. Otherwise, the deployment is a full deployment and `is_branch_depl` will be returned with a value of `prod`.

[8] Managing branch deployments across multiple deployments > Relevant configuration options
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Whether in the context of a [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) or a [branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments), you can configure the code location to be served on a specific agent queue in [`pyproject.toml`](/deployment/dagster-plus/management/build-yaml#pyprojecttoml):

```toml
# pyproject.toml

[tool.dg.project]
root_module = "my_project"
agent_queue = "<queue name>"
```

For more information about agent queue routing or code location configuration, see:

- [Agent queue routing](/deployment/dagster-plus/hybrid/multiple#routing-requests-to-specific-agents)
- [build.yaml code location configuration reference](/deployment/dagster-plus/management/build-yaml)

The [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment) of a branch deployment does not affect which agents will serve the branch deployment.

[9] Change tracking in branch deployments > Overview
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking
Branch deployments compare asset definitions in the branch deployment against the asset definitions in the branch's base deployment. The UI will then mark changed assets accordingly. For example, if the pull request associated with the branch deployment adds a new asset, the UI will display a **New in branch** label indicating the addition.

You can also apply filters to show only new and changed assets in the UI. This makes it easy to understand which assets will be impacted by the changes in the pull request associated with the branch deployment.

The default behavior is to compare the branch deployment against the **current** state of the [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment). Depending on deployment and development cadence, the code deployed in the base deployment can get ahead of the branch causing changes to appear that are from the base getting ahead of the branch.

[10] Configuring concurrency for branch deployments > Available settings
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency
| Setting                                     | Scope                                    | Default       | Description                                                                                                               |
| ------------------------------------------- | ---------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `max_concurrent_branch_deployment_runs`     | Global across **all** branch deployments | `50`          | Caps the total number of runs that can be in progress at the same time across every branch deployment.                    |
| `max_concurrent_runs_per_branch_deployment` | Per **individual** branch deployment     | `null` (none) | Caps the number of runs that can be in progress within a single branch deployment.                                        |
| `branch_deployment_tag_concurrency_limits`  | Global across **all** branch deployments | `[]`          | Caps the number of runs with particular run tags that can be in progress at the same time across every branch deployment. |
````

**Answer to label**

```text
To indicate which deployment should be used as the baseline when setting up a branch deployment via the CLI, you can use the `--base-deployment-name` parameter. This parameter allows you to specify the name of the full deployment that you want to use as the base for the branch deployment. By default, the base deployment is set to `prod`. For more detailed instructions, refer to the documentation on [Configuring branch deployments with the dagster-cloud CLI](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments-cli).
```

LABEL: true
NOTE: 

---

## Item 24 of 63

**Question**

> How can I compute the hash of a query in a test file?

**Passages shown to the model**

````text
[1] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Besides direct result verification, the sqllogic test suite also has the option of using MD5 hashes for value comparisons. A test using hashes for result verification looks like this:

```sql
query I
SELECT g, string_agg(x,',') FROM strings GROUP BY g
----
200 values hashing to b8126ea73f21372cdb3f2dc483106a12
```

This approach is useful for reducing the size of tests when results have many output rows. However, it should be used sparingly, as hash values make the tests more difficult to debug if they do break.

After it is ensured that the system outputs the correct result, hashes of the queries in a test file can be computed by adding `mode output_hash` to the test file. For example:

```sql
mode output_hash

query II
SELECT 42, 84 UNION ALL SELECT 10, 20;
----
42	84
10	20
```

The expected output hashes for every query in the test file will then be printed to the terminal, as follows:

[2] sqllogictest Introduction
https://duckdb.org/docs/stable/dev/sqllogictest/intro
For testing plain SQL, we use an extended version of the SQL logic test suite, adopted from [SQLite](https://www.sqlite.org/sqllogictest/doc/trunk/about.wiki). Every test is a single self-contained file located in the `test/sql` directory.
To run tests located outside of the default `test` directory, specify `--test-dir ` and make sure provided test file paths are relative to that root directory.

The test describes a series of SQL statements, together with either the expected result, a `statement ok` indicator, or a `statement error` indicator. An example of a test file is shown below:

```sql
# name: test/sql/projection/test_simple_projection.test
# group [projection]

# enable query verification
statement ok
PRAGMA enable_verification

# create table
statement ok
CREATE TABLE a (i INTEGER, j INTEGER);

# insertion: 1 affected row
statement ok
INSERT INTO a VALUES (42, 84);

query II
SELECT * FROM a;
----
42	84
```

[3] Python API > Connection Options > Persistent Storage
https://duckdb.org/docs/stable/clients/python/overview
The `duckdb.connect(dbname)` creates a connection to a **persistent** database.
Any data written to that connection will be persisted, and can be reloaded by reconnecting to the same file, both from Python and from other DuckDB clients.

```python
import duckdb

# create a connection to a file called 'file.db'
con = duckdb.connect("file.db")
# create a table and load data into it
con.sql("CREATE TABLE test (i INTEGER)")
con.sql("INSERT INTO test VALUES (42)")
# query the table
con.table("test").show()
# explicitly close the connection
con.close()
# Note: connections also closed implicitly when they go out of scope
```

You can also use a context manager to ensure that the connection is closed:

```python
import duckdb

with duckdb.connect("file.db") as con:
    con.sql("CREATE TABLE test (i INTEGER)")
    con.sql("INSERT INTO test VALUES (42)")
    con.table("test").show()
    # the context manager closes the connection automatically
```

[4] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
```text
================================================================================
SQL Query
SELECT 42, 84 UNION ALL SELECT 10, 20;
================================================================================
4 values hashing to 498c69da8f30c24da3bd5b322a2fd455
================================================================================
```

In a similar manner, `mode output_result` can be used to force the program to print the result to the terminal for every query run in the test file.

[5] Test object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-test
When querying for a `test`, the following fields are available:

[6] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |

[7] Blob Functions > `md5(blob)`
https://duckdb.org/docs/stable/sql/functions/blob
| **Description** | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| **Example** | `md5('\xAA\xBB'::BLOB)` |
| **Result** | `58cea1f6b2b06520613e09af90dc1c47` |

[8] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-environment-applied-tests
When querying for `tests`, you can use the following fields:

[9] Blob Functions
https://duckdb.org/docs/stable/sql/functions/blob
| [`md5(blob)`](#md5blob) | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| [`md5_number(blob)`](#md5_numberblob) | Returns the MD5 hash of the `blob` as a `HUGEINT`. |
| [`octet_length(blob)`](#octet_lengthblob) | Number of bytes in `blob`. |
| [`read_blob(source)`](#read_blobsource) | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `BLOB`. See the [`read_blob` guide]({% link docs/current/guides/file_formats/read_file.md %}#read_blob) for more details. |
| [`repeat(blob, count)`](#repeatblob-count) | Repeats the `blob` `count` number of times. |
| [`sha1(blob)`](#sha1blob) | Returns a `VARCHAR` with the SHA-1 hash of the `blob`. |
| [`sha256(blob)`](#sha256blob) | Returns a `VARCHAR` with the SHA-256 hash of the `blob`. |
| [`to_base64(blob)`](#to_base64blob) | Converts a `blob` to a base64 encoded string. |
| [`to_hex(blob)`](#hexblob) | Alias for `hex`. |
| [`unbin(value)`](#unbinvalue) | Converts a `value` from binary representation to a blob. |
| [`unhex(value)`](#unhexvalue) | Converts a `value` from hexadecimal representation to a blob. |

<!-- markdownlint-enable MD056 -->

[10] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-tests
When querying for `tests`, the following fields are available:
````

**Answer to label**

```text
To compute the hash of a query in a test file, add `mode output_hash` to the test file. This will print the expected output hashes for every query in the test file to the terminal.
```

LABEL: true
NOTE: 

---

## Item 25 of 63

**Question**

> How do I read a CSV file with shift_jis encoding in DuckDB?

**Passages shown to the model**

````text
[1] Encodings Extension > Usage
https://duckdb.org/docs/stable/core_extensions/encodings
Refer to the `encoding` while reading from files.

To read a `.csv` file with `shift_jis` encoding:

```sql
FROM read_csv('my_shift_jis.csv', encoding = 'shift_jis');
```

To read a `.csv` file with `windows-1251-2000` encoding:

```sql
FROM read_csv('my_windows_1251_2000.csv', encoding = 'windows-1251-2000');
```

To read a `.csv` file with `windows-1252-2000` encoding:

```sql
FROM read_csv('my_windows_1252_2000.csv', encoding = 'windows-1252-2000');
```

To read a `.csv` file with `EUC_CN` encoding:

```sql
FROM read_csv('my_euc_cn.csv', encoding = 'EUC_CN');
```

[2] CSV Import > Parameters
https://duckdb.org/docs/stable/data/csv/overview
| `escape` | String used to escape the `quote` character within quoted values. | `VARCHAR` | `"` |
| `encoding` | Encoding used by the CSV file. Options are `utf-8`, `utf-16`, `latin-1`. Not available in the `COPY` statement (which always uses `utf-8`). | `VARCHAR` | `utf-8` |
| `filename` | Add path of the containing file to each row, as a string column named `filename`. Relative or absolute paths are returned depending on the path or glob pattern provided to `read_csv`, not just filenames. Since DuckDB v1.3.0, the `filename` column is added automatically as a virtual column and this option is only kept for compatibility reasons. | `BOOL` | `false` |
| `files_to_sniff` | Number of files used by the [CSV sniffer]({% link docs/current/data/csv/auto_detection.md %}) to detect the schema when reading multiple files. Set to `-1` to sniff all files. | `BIGINT` | `10` |
| `force_not_null` | Do not match values in the specified columns against the `NULL` string. In the default case where the `NULL` string is empty, this means that empty values are read as zero-length strings instead of `NULL`s. | `VARCHAR[]` | `[]` |

[3] Data Ingestion > CSV Files
https://duckdb.org/docs/stable/clients/python/data_ingestion
CSV files can be read using the `read_csv` function, called either from within Python or directly from within SQL. By default, the `read_csv` function attempts to auto-detect the CSV settings by sampling from the provided file.

Read from a file using fully auto-detected settings:

```python
duckdb.read_csv("example.csv")
```

Read multiple CSV files from a folder:

```python
duckdb.read_csv("folder/*.csv")
```

Specify options on how the CSV is formatted internally:

```python
duckdb.read_csv("example.csv", header = False, sep = ",")
```

Override types of the first two columns:

```python
duckdb.read_csv("example.csv", dtype = ["int", "varchar"])
```

Directly read a CSV file from within SQL:

```python
duckdb.sql("SELECT * FROM 'example.csv'")
```

Call `read_csv` from within SQL:

```python
duckdb.sql("SELECT * FROM read_csv('example.csv')")
```

See the [CSV Import]({% link docs/current/data/csv/overview.md %}) page for more information.

[4] Securing DuckDB > Settings to Limit DuckDB's Capabilities > Restricting File Access
https://duckdb.org/docs/stable/operations_manual/securing_duckdb/overview
DuckDB can list directories and read arbitrary files via its CSV parser’s [`read_csv` function]({% link docs/current/data/csv/overview.md %}) or read text via the [`read_text` function]({% link docs/current/sql/functions/text.md %}#read_textsource).
This makes it possible to read from the local file system, for example:

```sql
SELECT *
FROM read_csv('/etc/passwd', sep = ':');
```

[5] Relational API > Relation Creation > `read_csv` > Example
https://duckdb.org/docs/stable/clients/python/relational_api
```python
import csv
import duckdb

duckdb_conn = duckdb.connect()

with open('code_example.csv', 'w', newline='') as csvfile:
    fieldnames = ['id', 'text']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow({'id': '1', 'text': 'a'})

rel = duckdb_conn.read_csv("code_example.csv")

rel.show()
```

[6] Reading Faulty CSV Files > Structural Errors
https://duckdb.org/docs/stable/data/csv/reading_faulty_csv_files
* `INVALID ENCODING`: DuckDB supports UTF-8 strings, UTF-16 and Latin-1 encodings. Lines containing other characters will produce an error. For example, the line `pedro\xff\xff, 01-01-1992` would be problematic.

[7] Relational API > Relation Creation > `read_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
read_csv(self: _duckdb.DuckDBPyConnection, path_or_buffer: object, **kwargs) -> _duckdb.DuckDBPyRelation
```

[8] Core Extensions > List of Core Extensions
https://duckdb.org/docs/stable/core_extensions/overview
| [encodings]({% link docs/current/core_extensions/encodings.md %})         | Read CSVs in 1000+ encodings                    | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [excel]({% link docs/current/core_extensions/excel.md %})                 | Excel (`.xlsx`) read/write                      | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [fts]({% link docs/current/core_extensions/full_text_search.md %})        | Full-text search                                | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [httpfs]({% link docs/current/core_extensions/httpfs/overview.md %})      | HTTP(S) and S3 - file read/write operations     | DuckDB&nbsp;team | {% include tooltip.html label="Primary" id="support_tier_primary_extension" %}     | http, https, s3         |

[9] Python API > Data Input
https://duckdb.org/docs/stable/clients/python/overview
DuckDB can ingest data from a wide variety of formats – both on-disk and in-memory. See the [data ingestion page]({% link docs/current/clients/python/data_ingestion.md %}) for more information.

```python
import duckdb

duckdb.read_csv("example.csv")                # read a CSV file into a Relation
duckdb.read_parquet("example.parquet")        # read a Parquet file into a Relation
duckdb.read_json("example.json")              # read a JSON file into a Relation

duckdb.sql("SELECT * FROM 'example.csv'")     # directly query a CSV file
duckdb.sql("SELECT * FROM 'example.parquet'") # directly query a Parquet file
duckdb.sql("SELECT * FROM 'example.json'")    # directly query a JSON file
```

[10] CSV Import > CSV Loading
https://duckdb.org/docs/stable/data/csv/overview
CSV loading, i.e., importing CSV files to the database, is a very common, and yet surprisingly tricky, task. While CSVs seem simple on the surface, there are a lot of inconsistencies found within CSV files that can make loading them a challenge. CSV files come in many different varieties, are often corrupt, and do not have a schema. The CSV reader needs to cope with all of these different situations.

The DuckDB CSV reader can automatically infer which configuration flags to use by analyzing the CSV file using the [CSV sniffer]({% post_url 2023-10-27-csv-sniffer %}). This will work correctly in most situations, and should be the first option attempted. In rare situations where the CSV reader cannot figure out the correct configuration it is possible to manually configure the CSV reader to correctly parse the CSV file. See the [auto detection page]({% link docs/current/data/csv/auto_detection.md %}) for more information.
````

**Answer to label**

```text
To read a `.csv` file with `shift_jis` encoding: 
FROM read_csv('my_shift_jis.csv', encoding = 'shift_jis'); [1]
```

LABEL: true
NOTE: 

---

## Item 26 of 63

**Question**

> How can I print the physical query plan without running the query in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
The format of `enable_profiling` can be specified as `query_tree`, `json`, `query_tree_optimizer`, or `no_output`.
Each format prints its output to the configured output, except `no_output`.

The default format is `query_tree`.
It prints the physical query plan and the metrics of each operator in the tree.

```sql
SET enable_profiling = 'query_tree';
```

Alternatively, `json` returns the physical query plan as JSON:

```sql
SET enable_profiling = 'json';
```

> Tip To visualize query plans, consider using the [DuckDB execution plan visualizer](https://db.cs.uni-tuebingen.de/explain/) developed by the [Database Systems Research Group at the University of Tübingen](https://github.com/DBatUTuebingen).

To return the physical query plan, including optimizer and planner metrics:

```sql
SET enable_profiling = 'query_tree_optimizer';
```

[2] Tuning Workloads > Profiling
https://duckdb.org/docs/stable/guides/performance/how_to_tune_workloads
If your queries are not performing as well as expected, it’s worth studying their query plans:

- Use [`EXPLAIN`]({% link docs/current/guides/meta/explain.md %}) to print the physical query plan without running the query.
- Use [`EXPLAIN ANALYZE`]({% link docs/current/guides/meta/explain_analyze.md %}) to run and profile the query. This will show the CPU time that each step in the query takes. Note that due to multi-threading, adding up the individual times will be larger than the total query processing time.

Query plans can point to the root of performance issues. A few general directions:

- Avoid nested loop joins in favor of hash joins.
- A scan that does not include a filter pushdown for a filter condition that is later applied performs unnecessary IO. Try rewriting the query to apply a pushdown.
- Bad join orders where the cardinality of an operator explodes to billions of tuples should be avoided at all costs.

[3] EXPLAIN: Inspect Query Plans
https://duckdb.org/docs/stable/guides/meta/explain
```sql
EXPLAIN SELECT * FROM tbl;
```

The `EXPLAIN` statement displays the physical plan, i.e., the query plan that will get executed,
and is enabled by prepending the query with `EXPLAIN`.
The physical plan is a tree of operators that are executed in a specific order to produce the result of the query.
To generate an efficient physical plan, the query optimizer transforms the existing physical plan into a better physical plan.

To demonstrate, see the below example:

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

EXPLAIN
    SELECT name
    FROM students
    JOIN exams USING (sid)
    WHERE name LIKE 'Ma%';
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Pragmas > EXPLAIN Output
https://duckdb.org/docs/stable/configuration/pragmas
The output of [`EXPLAIN`]({% link docs/current/sql/statements/profiling.md %}) can be configured to show only the physical plan.

The default configuration of `EXPLAIN`:

```sql
SET explain_output = 'physical_only';
```

To only show the optimized query plan:

```sql
SET explain_output = 'optimized_only';
```

To show all query plans:

```sql
SET explain_output = 'all';
```

[6] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent generating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[7] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_CREATE_PLAN`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent creating the physical plan |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[8] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_COLUMN_BINDING`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent binding the columns in the logical plan to physical columns |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[9] Metrics > Metric Groups > Phase_timing Metrics > `PHYSICAL_PLANNER_RESOLVE_TYPES`
https://duckdb.org/docs/stable/dev/metrics
| **Description** | The time spent resolving the types in the logical plan to physical types |
| **Type** | double |
| **Unit** | milliseconds |
| **Query Node** | ✅ |

[10] PHP Client > Quick Start
https://duckdb.org/docs/stable/clients/tertiary_clients/php
```php
DuckDB::sql("SELECT 'quack' as my_column")->print();    
```

```text
-------------------
| my_column       |
-------------------
| quack           |
-------------------
```

The function we used here, `DuckDB::sql()`, performs the query in a new
in-memory database which is destroyed after retrieving the result.

This is not the most common use case, let's see how to get a persistent connection.
````

**Answer to label**

```text
Use the EXPLAIN statement to print the physical plan without running the query. For example, `EXPLAIN SELECT * FROM tbl;` will display the physical plan.
```

LABEL: true
NOTE: 

---

## Item 27 of 63

**Question**

> How do I indicate which deployment should be used as the baseline when setting up a branch deployment via the CLI?

**Passages shown to the model**

````text
[1] Configuring branch deployments with GitHub or GitLab > Changing the base deployment
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments
The base deployment has two main purposes:

- It sets which [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) is used to propagate Dagster+ managed environment variables that are scoped for branch deployments.
- It is used in the UI to [track changes](/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking) to the branch deployment from its parent full deployment.

The default base for branch deployments is `prod`. To configure a different full deployment as the base, follow the steps in [Configuring branch deployments with the dagster-cloud CLI](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments-cli) to create a branch deployment using the `dagster-cloud` CLI, and specify the deployment with the optional `--base-deployment-name` parameter.

[2] Configuring CI/CD in Dagster+ > Other Git providers or local Git repository
https://docs.dagster.io/deployment/dagster-plus/deploying-code/configuring-ci-cd
This command updates the code locations in Dagster+. Once this finishes successfully, you should be able to see the code locations under the **Deployments** tab in Dagster+.

Creating branch deployments using the CLI requires some additional steps. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[3] Branch deployments > Supported platforms
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments
Branch deployments can be used with any Git or CI provider. However, setup is easiest with the Dagster GitHub Actions or Dagster GitLab CI/CD workflow, as parts of the process are automated. For more information, see [Setting up branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments).

[4] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).

[5] Deploying code to Dagster+
https://docs.dagster.io/deployment/dagster-plus/deploying-code
When deploying code to Dagster+, you can do the following:

- Create [full deployments](/deployment/dagster-plus/deploying-code/full-deployments), which are persistent, fully-featured deployments intended to run pipelines on a recurring basis (for example, persistent staging and dev environments).
- Set up [CI/CD](/deployment/dagster-plus/deploying-code/configuring-ci-cd) to continuously deploy code from a Git repository on push to the main branch.
- Set up [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments), which create ephemeral preview deployments of your Dagster code in Git branches, right in Dagster+, every time you create a branch and open a pull or merge request.

[6] Managing branch deployments across multiple deployments > Frequent use cases > Configuring branch deployments to be served by a single agent
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Ensure that one and only one agent is configured to serve branch deployments. See `dagster_cloud_api.branch_deployments` in `dagster.yaml` (for Docker, local, and ECS agents) or `dagsterCloud.branchDeployments` in the Helm chart (for Kubernetes agents).

Given a 'development' and a 'production' deployment, and the intention to only run branch deployments in development, the development deployment's agent(s) should be configured to `branch_deployments = true` and the production deployment agent(s) should be configured to `branch_deployments = false`.

[7] Using environment variables and secrets in Dagster code > Parameterizing pipeline behavior > Dagster+ branch deployments
https://docs.dagster.io/guides/operate/configuration/using-environment-variables-and-secrets
This section is only applicable to Dagster+.

You can determine the current deployment type ([branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments) or [full deployment](/deployment/dagster-plus/deploying-code/full-deployments)) at runtime with the `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` environment variable. Using this information, you can write code that executes differently when in a branch deployment or a full deployment.

```python
def get_current_env():
    is_branch_depl = os.getenv("DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT") == "1"
    assert is_branch_depl != None  # env var must be set
    return "branch" if is_branch_depl else "prod"
```

This function checks the value of `DAGSTER_CLOUD_IS_BRANCH_DEPLOYMENT` and, if equal to `1`, returns a variable with the value of `branch`. This indicates that the current deployment is a branch deployment. Otherwise, the deployment is a full deployment and `is_branch_depl` will be returned with a value of `prod`.

[8] Managing branch deployments across multiple deployments > Relevant configuration options
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/multiple-deployments
Whether in the context of a [full deployment](/deployment/dagster-plus/deploying-code/full-deployments) or a [branch deployment](/deployment/dagster-plus/deploying-code/branch-deployments), you can configure the code location to be served on a specific agent queue in [`pyproject.toml`](/deployment/dagster-plus/management/build-yaml#pyprojecttoml):

```toml
# pyproject.toml

[tool.dg.project]
root_module = "my_project"
agent_queue = "<queue name>"
```

For more information about agent queue routing or code location configuration, see:

- [Agent queue routing](/deployment/dagster-plus/hybrid/multiple#routing-requests-to-specific-agents)
- [build.yaml code location configuration reference](/deployment/dagster-plus/management/build-yaml)

The [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment) of a branch deployment does not affect which agents will serve the branch deployment.

[9] Change tracking in branch deployments > Overview
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/change-tracking
Branch deployments compare asset definitions in the branch deployment against the asset definitions in the branch's base deployment. The UI will then mark changed assets accordingly. For example, if the pull request associated with the branch deployment adds a new asset, the UI will display a **New in branch** label indicating the addition.

You can also apply filters to show only new and changed assets in the UI. This makes it easy to understand which assets will be impacted by the changes in the pull request associated with the branch deployment.

The default behavior is to compare the branch deployment against the **current** state of the [base deployment](/deployment/dagster-plus/deploying-code/branch-deployments/configuring-branch-deployments#changing-the-base-deployment). Depending on deployment and development cadence, the code deployed in the base deployment can get ahead of the branch causing changes to appear that are from the base getting ahead of the branch.

[10] Configuring concurrency for branch deployments > Available settings
https://docs.dagster.io/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency
| Setting                                     | Scope                                    | Default       | Description                                                                                                               |
| ------------------------------------------- | ---------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `max_concurrent_branch_deployment_runs`     | Global across **all** branch deployments | `50`          | Caps the total number of runs that can be in progress at the same time across every branch deployment.                    |
| `max_concurrent_runs_per_branch_deployment` | Per **individual** branch deployment     | `null` (none) | Caps the number of runs that can be in progress within a single branch deployment.                                        |
| `branch_deployment_tag_concurrency_limits`  | Global across **all** branch deployments | `[]`          | Caps the number of runs with particular run tags that can be in progress at the same time across every branch deployment. |
````

**Answer to label**

```text
To configure a different full deployment as the base, follow the steps in Configuring branch deployments with the dagster-cloud CLI to create a branch deployment using the dagster-cloud CLI, and specify the deployment with the optional --base-deployment-name parameter [1].
```

LABEL: true
NOTE: 

---

## Item 28 of 63

**Question**

> How do I change the AI model for a specific project in dbt?

**Passages shown to the model**

````text
[1] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[2] About dbt self-hosted installations > dbt Wizard
https://docs.getdbt.com/docs/local/about-local
[](/docs/dbt-ai/wizard-quickstart) is a natural next step for local dbt development. It works with  and adds an AI agent that understands your full project through dbt's [native metadata engine](/docs/dbt-ai/about-dbt-ai), a structured index of your [lineage](/docs/explore/explore-projects), model health, test coverage, and semantic definitions.

- **Build and refactor from natural language:** Describe the change, get a reviewable diff, approve before anything is written.
- **Validate in a tight loop:** Every proposed change compiles and runs against your warehouse, catching issues before production.
- **Navigate with full project context:** Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and keep tests and YAML in sync as models evolve.

For data practitioners,  adds an AI layer that knows your project, not just your code. Refer to the [dbt Wizard quickstart](/docs/dbt-ai/wizard-quickstart) to get started.

[3] dbt Wizard CLI configuration > config reference > The two config files
https://docs.getdbt.com/docs/dbt-ai/wizard-config
TOML (Tom's Obvious, Minimal Language) is a config file format. If you've written YAML or JSON before, it'll feel familiar &mdash; keys and values are separated by ` = ` (with spaces before and after the equals sign), and nested sections use `[section.name]` headers instead of indentation or curly braces. For example:

```toml
model = "gpt-4o"

[projects."/Users/you/jaffle-shop"]
trust_level = "trusted"
```

This config sets the default AI model for all new sessions and applies to all future invocations across all projects. You can override the default AI model for a specific project by setting the `model` key in the `wizard_config.toml` file for that project or using the `/model` picker in the text-based user interface (TUI).

| File | Controls | When to use |
|------|----------|-------------|
| `~/.dbt/wizard/config.toml` | Agent runtime — AI model, MCP servers, approval rules, trusted projects | Change agent-level behavior across all sessions |
| `~/.dbt/wizard/wizard_config.toml` | Per-project settings — dbt executable path, deferral, saved model preference | Change how  works with a specific dbt project |

[4] dbt Wizard CLI configuration > config reference > Common tasks
https://docs.getdbt.com/docs/dbt-ai/wizard-config
| Goal | Edit | Restart needed? |
|------|------|----------------|
| Change the default AI model | `config.toml` → `model = "gpt-4o"` | Yes |
| Point  at a specific dbt binary | `wizard_config.toml` → `path` | Yes |
| Add the dbt MCP server | `config.toml` → `[mcp_servers.dbt]` | Yes |
| Mark a repo as trusted | `config.toml` → `trust_level = "trusted"` under `[projects."..."]` | Yes |
| Change approval or sandbox defaults | `config.toml` | Yes |

[5] dbt Wizard CLI configuration > config reference > config.toml > AI model and API
https://docs.getdbt.com/docs/dbt-ai/wizard-config
New  CLI installs use dbt Labs-managed models out of the box. Refer to [Configure BYOK](/docs/dbt-ai/wizard-byok) to use a different provider.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `model` | string | — | Default AI model for new sessions. Refer to [AI model ID format](#ai-model-id-format) below. Change interactively with `/model` in the TUI. |

[6] Configure BYOK for dbt Wizard > Configure BYOK for > Choose an AI model
https://docs.getdbt.com/docs/dbt-ai/wizard-byok
CLI uses dbt Labs-managed models out of the box. You can switch to a BYOK model in the following ways:

| Method | Description | Example |
|---|---|---|
| Interactive session | Change the AI model interactively in the TUI. | `/model` |
| Invocation flag | Change the AI model at invocation with the `-m` flag. | `wizard -m gpt-4o "refactor stg_orders to use incremental materialization"` |
| Config file | Set a default AI model in the config file (`~/.dbt/wizard/config.toml`); applies to all future sessions. Run `wizard debug models` to list available model IDs. | `model = "gpt-4o"` |

Restart the  CLI after changing the model.

[7] Install the dbt platform CLI > dbt Wizard
https://docs.getdbt.com/docs/platform/cloud-cli-installation
[dbt Wizard](/docs/dbt-ai/wizard-quickstart) is an AI agent purpose-built for analytics engineering. It's grounded in your dbt project through a [native metadata engine](/docs/dbt-ai/wizard-how-it-works#native-metadata-engine) &mdash; a structured context index of your project's lineage, model health, test coverage, and semantic definitions. Before the agent writes a single line, it knows which models are healthy, what depends on what, and where gaps in tests or documentation exist.

- **Build and refactor from natural language**: Describe the change, get a reviewable diff before anything is written to disk.
- **Validate in a tight loop**: Every proposed change compiles and runs against your warehouse, catching issues before they reach production.
- **Navigate with full project context**: Traverse the [DAG](/docs/explore/explore-projects), surface downstream impact, and flag affected models, tests, and metrics before acting.

[8] Develop with AI > Develop with AI in the Studio IDE
https://docs.getdbt.com/docs/platform/studio-ide/develop-studio-ai
Leverage AI to develop dbt projects in the .

[](/docs/platform/wizard-platform) in [](/docs/platform/studio-ide/develop-in-studio) is the new and recommended way to develop governed dbt projects with AI. It uses your project context to help you develop governed dbt changes faster. Think of it like a smart AI agent that has a map of your project: instead of reading through each file to understand context, it can answer questions and help you develop and validate changes faster.

dbt also supports dbt Copilot, a separate inline AI assistance experience for single-click generation of SQL, documentation, tests, and semantic models in , , and .

[9] Use subagents with dbt Wizard CLI > Use subagents with  CLI > Related docs
https://docs.getdbt.com/docs/dbt-ai/wizard-subagents
- [Use MCP servers with the  CLI](/docs/dbt-ai/wizard-mcp) to give agents more tools and context
- [Use skills](/docs/dbt-ai/wizard-skills) for reusable, project-specific instructions
- [ slash commands](/docs/dbt-ai/wizard-slash-commands) for `/agent` and `/subagents`
- [ CLI config](/docs/dbt-ai/wizard-config) for `config.toml` keys and precedence
- [How  works](/docs/dbt-ai/wizard-how-it-works) for approvals and sandboxing

[10] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |
````

**Answer to label**

```text
Change the AI model for a specific project by setting the `model` key in the `wizard_config.toml` file for that project. This can be done through the CLI or the text-based user interface (TUI). [5][6]
```

LABEL: false
NOTE: 

---

## Item 29 of 63

**Question**

> How do I export a database to a directory using CSV format in DuckDB?

**Passages shown to the model**

````text
[1] EXPORT and IMPORT DATABASE Statements > Examples
https://duckdb.org/docs/stable/sql/statements/export
Export the database to the target directory 'target_directory' as CSV files:

```sql
EXPORT DATABASE 'target_directory';
```

Export to directory 'target_directory', using the given options for the CSV serialization:

```sql
EXPORT DATABASE 'target_directory' (FORMAT csv, DELIMITER '|');
```

Export to directory 'target_directory', tables serialized as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

Export to directory 'target_directory', tables serialized as Parquet, compressed with Zstd, with a row_group_size of 100,000:

```sql
EXPORT DATABASE 'target_directory' (
    FORMAT parquet,
    COMPRESSION zstd,
    ROW_GROUP_SIZE 100_000
);
```

Reload the database again:

```sql
IMPORT DATABASE 'source_directory';
```

Alternatively, use a `PRAGMA`:

```sql
PRAGMA import_database('source_directory');
```

For details regarding the writing of Parquet files, see the [Parquet Files page in the Data Import section]({% link docs/current/data/parquet/overview.md %}#writing-to-parquet-files) and the [`COPY` Statement page]({% link docs/current/sql/statements/copy.md %}).

[2] Reading and Writing Parquet Files > Writing to Parquet Files
https://duckdb.org/docs/stable/data/parquet/overview
```sql
COPY
    lineitem
    TO 'lineitem-with-custom-dictionary-size.parquet'
    (FORMAT parquet, STRING_DICTIONARY_PAGE_SIZE_LIMIT 100_000);
```

DuckDB's `EXPORT` command can be used to export an entire database to a series of Parquet files. See the [“`EXPORT` statement” page]({% link docs/current/sql/statements/export.md %}) for more details:

Export the table contents of the entire database as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[3] Relational API > Output > `to_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
to_csv(self: _duckdb.DuckDBPyRelation, file_name: str, *, sep: object = None, na_rep: object = None, header: object = None, quotechar: object = None, escapechar: object = None, date_format: object = None, timestamp_format: object = None, quoting: object = None, encoding: object = None, compression: object = None, overwrite: object = None, per_thread_output: object = None, use_tmp_file: object = None, partition_by: object = None, write_partition_columns: object = None) -> None
```

[4] Dot Commands > `.output`: Writing Results to a File
https://duckdb.org/docs/stable/clients/cli/dot_commands
A common output format is CSV, or comma separated values. DuckDB supports [SQL syntax to export data as CSV or Parquet]({% link docs/current/sql/statements/copy.md %}#copy-to), but the CLI-specific commands may be used to write a CSV instead if desired.

```sql
.mode csv
.once my_output_file.csv
SELECT 1 AS col_1, 2 AS col_2
UNION ALL
SELECT 10 AS col1, 20 AS col_2;
```

The file `my_output_file.csv` will then contain:

```csv
col_1,col_2
1,2
10,20
```

By passing special options (flags) to the `.once` command, query results can also be sent to a temporary file and automatically opened in the user's default program. Use either the `-e` flag for a text file (opened in the default text editor), or the `-x` flag for a CSV file (opened in the default spreadsheet editor). This is useful for more detailed inspection of query results, especially if there is a relatively large result set. The `.excel` command is equivalent to `.once -x`.

```sql
.once -e
SELECT 'quack' AS hello;
```

The results then open in the default text file editor of the system, for example:

[5] CSV Import > Writing CSV Files
https://duckdb.org/docs/stable/data/csv/overview
DuckDB can write CSV files using the [`COPY ... TO` statement]({% link docs/current/sql/statements/copy.md %}#copy--to).

[6] Data Import > Recommended Import Methods
https://duckdb.org/docs/stable/guides/performance/import
When importing data from other systems to DuckDB, there are several considerations to take into account.
We recommend importing using the following order:

1. For systems which are supported by a DuckDB scanner extension, it's preferable to use the scanner. DuckDB currently offers scanners for [MySQL]({% link docs/current/guides/database_integration/mysql.md %}), [PostgreSQL]({% link docs/current/guides/database_integration/postgres.md %}) and [SQLite]({% link docs/current/guides/database_integration/sqlite.md %}), as well as a generic [ODBC scanner]({% link docs/current/core_extensions/odbc/overview.md %}).
2. If there is a bulk export feature in the data source system, export the data to Parquet or CSV format, then load it using DuckDB's [Parquet]({% link docs/current/guides/file_formats/parquet_import.md %}) or [CSV loader]({% link docs/current/guides/file_formats/csv_import.md %}).
3. If the approaches above are not applicable, consider using the DuckDB [appender]({% link docs/current/data/appender.md %}), currently available in the C, C++, Go, Java, and Rust APIs.

[7] Reading and Writing Parquet Files > Examples
https://duckdb.org/docs/stable/data/parquet/overview
Export the table contents of the entire database as parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[8] Importing Duckbox Tables > Loading Duckbox Tables to DuckDB
https://duckdb.org/docs/stable/guides/snippets/importing_duckbox_tables
First, we save the table above as `duckbox.csv`.
Then, we clean it using `sed`:

```bash
echo -n > duckbox-cleaned.csv
sed -n "2s/^│ *//;s/ *│$//;s/ *│ */│/p;2q" duckbox.csv >> duckbox-cleaned.csv
sed "1,4d;\$d;s/^│ *//;s/ *│$//;s/ *│ */│/g" duckbox.csv >> duckbox-cleaned.csv
```

The `duckbox-cleaned.csv` file looks as follows:

```text
a│b
hello│42
world│84
```

We can then simply load this to DuckDB via:

```sql
FROM read_csv('duckbox-cleaned.csv', delim = '│');
```

And export it to a CSV:

```sql
COPY (FROM read_csv('duckbox-cleaned.csv', delim = '│')) TO 'out.csv';
```

```text
a,b
hello,42
world,84
```

[9] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[10] Guides > Data Import and Export > CSV Files
https://duckdb.org/docs/stable/guides/overview
* [How to load a CSV file into a table]({% link docs/current/guides/file_formats/csv_import.md %})
* [How to export a table to a CSV file]({% link docs/current/guides/file_formats/csv_export.md %})
````

**Answer to label**

````text
Export the database to the target directory 'target_directory' as CSV files:

```sql
EXPORT DATABASE 'target_directory';
```
````

LABEL: true
NOTE: 

---

## Item 30 of 63

**Question**

> How do I configure a dbt model to be materialized as a Snowflake Semantic View?

**Passages shown to the model**

````text
[1] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
When you run dbt, this model compiles to a Snowflake `CREATE SEMANTIC VIEW` statement.

[2] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics.

Semantic view models use Snowflake’s semantic view syntax (for example, `TABLES`, `DIMENSIONS`, and `METRICS`) rather than a standard `SELECT` query.

The example below is adapted from [Getting Started with Snowflake Semantic View](https://quickstarts.snowflake.com/guide/snowflake-semantic-view/index.html?index=..%2F..index#3).

[3] Quickstart for dbt and Teradata > Change the way your model is materialized
https://docs.getdbt.com/guides/teradata-qs
One of the most powerful features of dbt is that you can change the way a model is materialized in your warehouse, simply by changing a configuration value.  You can change things between tables and views by changing a keyword rather than writing the data definition language (DDL) to do this behind the scenes.

By default, everything gets created as a view. You can override that at the directory level so everything in that directory will materialize to a different materialization.

1. Edit your `dbt_project.yml` file.
    - Update your project `name` to:

```yaml
      name: 'jaffle_shop'
      ```

- Configure `jaffle_shop` so everything in it will be materialized as a table; and configure `example` so everything in it will be materialized as a view. Update your `models` config in the project YAML file to:

```yaml
      models:
        jaffle_shop:
          +materialized: table
      ```

- Click **Save**.

2. Enter the `dbt run` command. Your `bi_customers` model should now be built as a table!
    :::info
    To do this, dbt had to first run a `drop view` statement (or API call on BigQuery), then a `create table as` statement.
    :::

[4] Doris/SelectDB configurations > Models > View Materialization
https://docs.getdbt.com/reference/resource-configs/doris-configs
A dbt model can be created as a Doris view and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[5]  About properties.yml context > Example configuration
https://docs.getdbt.com/reference/dbt-jinja-functions/properties-yml-context
```yml
# Configure this model to be materialized as a view
# in development and a table in production/CI contexts

models:
  - name: dim_customers
    config:
      materialized: "{{ 'view' if target.name == 'dev' else 'table' }}"
```

[6] Snowflake configurations > Dynamic tables > Highlighted features > Reference Semantic Views in other dbt models
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use `ref()` for Semantic Views defined in your dbt project, and use `source()` for existing external Semantic Views.

```sql
{{ config(materialized='view') }}

select * from semantic_view(
  {{ ref('<semantic_view_model_name>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

```sql
{{ config(materialized='table') }}

select * from semantic_view(
  {{ source('<source_name>', '<semantic_view>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

[7] ClickHouse configurations > ClickHouse configurations > View materialization
https://docs.getdbt.com/reference/resource-configs/clickhouse-configs
A dbt model can be created as a [ClickHouse view](https://clickhouse.com/docs/en/sql-reference/table-functions/view/)
and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[8] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
### Install the package
Prerequisite
- This package requires `dbt` version `>=1.0.0, <2.0.0`. For the latest compatibility details, refer to the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/).
- Your Snowflake account supports Semantic Views.
- Your role has permission to create Semantic Views.
- You can write to a database and schema where you have create privileges.

Add `dbt_semantic_view` to your `packages.yml` file:

```yaml
packages:
  - package: Snowflake-Labs/dbt_semantic_view
    version: 1.0.3
```

Run `dbt deps` to install package dependencies:

```shell
dbt deps
```

Verify the package was installed by confirming `dbt_semantic_view` is present in your `dbt_packages/` directory.

[9] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
If your dynamic table model fails to rerun with the following error message after the initial execution:

```sql
SnowflakeDynamicTableConfig.__init__() missing 6 required positional arguments: 'name', 'schema_name', 'database_name', 'query', 'target_lag', and 'snowflake_warehouse'
```

Ensure that `QUOTED_IDENTIFIERS_IGNORE_CASE` on your account is set to `FALSE`.

## Semantic Views
[Snowflake Semantic Views](https://docs.snowflake.com/en/user-guide/views-semantic/overview) provide a native schema-level object for centralizing metric definitions and reducing fragmented metric logic across BI and analytics tools.

Use the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/) to define and manage Snowflake Semantic Views in your dbt project. This lets you keep Semantic View definitions in version control and apply your existing testing and CI/CD workflows to your .

[10] Semantic models
https://docs.getdbt.com/docs/build/semantic-models
Semantic models are the foundation for data definition in MetricFlow, which powers the :

- Think of semantic models as nodes connected by entities in a semantic graph.
- MetricFlow uses YAML configuration files to create this graph for querying metrics.
- Each semantic model corresponds to a dbt model in your DAG, requiring a unique YAML configuration for each semantic model.
- You can create multiple semantic models from a single dbt model (SQL or Python), as long as you give each semantic model a unique name.
- Configure semantic models in a YAML file within your dbt project directory. Refer to the [best practices guide](/best-practices/how-we-build-our-metrics/semantic-layer-1-intro) for more info on project structuring.
- Organize them under a `metrics:` folder or within project sources as needed.
````

**Answer to label**

```text
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics. [2]
```

LABEL: true
NOTE: 

---

## Item 31 of 63

**Question**

> How do I configure a dbt model to be materialized as a Snowflake Semantic View?

**Passages shown to the model**

````text
[1] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
When you run dbt, this model compiles to a Snowflake `CREATE SEMANTIC VIEW` statement.

[2] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics.

Semantic view models use Snowflake’s semantic view syntax (for example, `TABLES`, `DIMENSIONS`, and `METRICS`) rather than a standard `SELECT` query.

The example below is adapted from [Getting Started with Snowflake Semantic View](https://quickstarts.snowflake.com/guide/snowflake-semantic-view/index.html?index=..%2F..index#3).

[3] Quickstart for dbt and Teradata > Change the way your model is materialized
https://docs.getdbt.com/guides/teradata-qs
One of the most powerful features of dbt is that you can change the way a model is materialized in your warehouse, simply by changing a configuration value.  You can change things between tables and views by changing a keyword rather than writing the data definition language (DDL) to do this behind the scenes.

By default, everything gets created as a view. You can override that at the directory level so everything in that directory will materialize to a different materialization.

1. Edit your `dbt_project.yml` file.
    - Update your project `name` to:

```yaml
      name: 'jaffle_shop'
      ```

- Configure `jaffle_shop` so everything in it will be materialized as a table; and configure `example` so everything in it will be materialized as a view. Update your `models` config in the project YAML file to:

```yaml
      models:
        jaffle_shop:
          +materialized: table
      ```

- Click **Save**.

2. Enter the `dbt run` command. Your `bi_customers` model should now be built as a table!
    :::info
    To do this, dbt had to first run a `drop view` statement (or API call on BigQuery), then a `create table as` statement.
    :::

[4] Doris/SelectDB configurations > Models > View Materialization
https://docs.getdbt.com/reference/resource-configs/doris-configs
A dbt model can be created as a Doris view and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[5]  About properties.yml context > Example configuration
https://docs.getdbt.com/reference/dbt-jinja-functions/properties-yml-context
```yml
# Configure this model to be materialized as a view
# in development and a table in production/CI contexts

models:
  - name: dim_customers
    config:
      materialized: "{{ 'view' if target.name == 'dev' else 'table' }}"
```

[6] Snowflake configurations > Dynamic tables > Highlighted features > Reference Semantic Views in other dbt models
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use `ref()` for Semantic Views defined in your dbt project, and use `source()` for existing external Semantic Views.

```sql
{{ config(materialized='view') }}

select * from semantic_view(
  {{ ref('<semantic_view_model_name>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

```sql
{{ config(materialized='table') }}

select * from semantic_view(
  {{ source('<source_name>', '<semantic_view>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

[7] ClickHouse configurations > ClickHouse configurations > View materialization
https://docs.getdbt.com/reference/resource-configs/clickhouse-configs
A dbt model can be created as a [ClickHouse view](https://clickhouse.com/docs/en/sql-reference/table-functions/view/)
and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[8] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
### Install the package
Prerequisite
- This package requires `dbt` version `>=1.0.0, <2.0.0`. For the latest compatibility details, refer to the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/).
- Your Snowflake account supports Semantic Views.
- Your role has permission to create Semantic Views.
- You can write to a database and schema where you have create privileges.

Add `dbt_semantic_view` to your `packages.yml` file:

```yaml
packages:
  - package: Snowflake-Labs/dbt_semantic_view
    version: 1.0.3
```

Run `dbt deps` to install package dependencies:

```shell
dbt deps
```

Verify the package was installed by confirming `dbt_semantic_view` is present in your `dbt_packages/` directory.

[9] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
If your dynamic table model fails to rerun with the following error message after the initial execution:

```sql
SnowflakeDynamicTableConfig.__init__() missing 6 required positional arguments: 'name', 'schema_name', 'database_name', 'query', 'target_lag', and 'snowflake_warehouse'
```

Ensure that `QUOTED_IDENTIFIERS_IGNORE_CASE` on your account is set to `FALSE`.

## Semantic Views
[Snowflake Semantic Views](https://docs.snowflake.com/en/user-guide/views-semantic/overview) provide a native schema-level object for centralizing metric definitions and reducing fragmented metric logic across BI and analytics tools.

Use the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/) to define and manage Snowflake Semantic Views in your dbt project. This lets you keep Semantic View definitions in version control and apply your existing testing and CI/CD workflows to your .

[10] Semantic models
https://docs.getdbt.com/docs/build/semantic-models
Semantic models are the foundation for data definition in MetricFlow, which powers the :

- Think of semantic models as nodes connected by entities in a semantic graph.
- MetricFlow uses YAML configuration files to create this graph for querying metrics.
- Each semantic model corresponds to a dbt model in your DAG, requiring a unique YAML configuration for each semantic model.
- You can create multiple semantic models from a single dbt model (SQL or Python), as long as you give each semantic model a unique name.
- Configure semantic models in a YAML file within your dbt project directory. Refer to the [best practices guide](/best-practices/how-we-build-our-metrics/semantic-layer-1-intro) for more info on project structuring.
- Organize them under a `metrics:` folder or within project sources as needed.
````

**Answer to label**

```text
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics.
Use the `ref()` function for Semantic Views defined in your dbt project, and use `source()` for existing external Semantic Views.

{{ config(materialized='view') }}
select * from semantic_view(
  {{ ref('<semantic_view_model_name>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)

{{ config(materialized='table') }}
select * from semantic_view(
  {{ source('<source_name>', '<semantic_view>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

LABEL: true
NOTE: 

---

## Item 32 of 63

**Question**

> How are Dagster runs correlated to snapshots in PyIceberg?

**Passages shown to the model**

````text
[1] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
| Snapshot properties      | ✅        | https://py.iceberg.apache.org/api/#snapshot-properties                                                | Useful for correlating Dagster runs to snapshots by adding tags to snapshot. Not configurable by end-user.                                                                                                                                                                                                                                                                                                                                                                                                                                      |

[2] Features > Supported catalog backends
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports most catalog backends that are available through `pyiceberg`. See overview and configuration options [here](https://py.iceberg.apache.org/configuration/#catalogs).

[3] dbt patterns and best practices > Preventing concurrent dbt snapshots > Option 3: Manage multiple snapshot groups with Dagster components
https://docs.dagster.io/integrations/libraries/dbt/dbt-patterns
For large projects with many snapshots, you can create multiple snapshot groups while still preventing concurrency issues within each group. Create separate [Dagster components](/guides/build/components/creating-new-components/creating-and-registering-a-component) for different business domains:

```bash
# Create component for sales snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_sales

# Create component for inventory snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_inventory
```

Sales snapshots component:

Inventory snapshots component:

Configure separate [pool limits for each domain](/guides/operate/managing-concurrency/concurrency-pools#limit-the-number-of-assets-or-ops-actively-executing-across-all-runs). This approach allows snapshots from different business domains to run in parallel while preventing concurrent execution within each domain, reducing the risk of corruption while maintaining reasonable performance.

[4] Features > Configuration
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports setting configuration values using a `.pyiceberg.yaml` configuration file and environment variables. For more information, see the [PyIceberg documentation](https://py.iceberg.apache.org/configuration/#setting-configuration-values).

You may also pass your catalog configuration through use of the `IcebergCatalogConfig` object, e.g:

[5] Usage > Configuring table behavior using table properties
https://docs.dagster.io/integrations/libraries/iceberg/usage
PyIceberg tables support table properties to configure table behavior. You can find a [full list of properties in the PyIceberg documentation](https://py.iceberg.apache.org/configuration).

Use asset metadata to set table properties:

[6] Legacy snapshot configurations > Legacy snapshot configuration > Configuration reference
https://docs.getdbt.com/reference/resource-configs/snapshots-jinja-legacy
Configure your snapshot to tell dbt how to detect record changes. Snapshots are `select` statements, defined within a snapshot block in a `.sql` file (typically in your `snapshots` directory or any other directory).

The following table outlines the configurations available for snapshots:

[7] Subqueries > Correlated Subqueries
https://duckdb.org/docs/stable/sql/expressions/subqueries
All the subqueries presented here so far have been **uncorrelated** subqueries, where the subqueries themselves are entirely self-contained and can be run without the parent query. There exists a second type of subqueries called **correlated** subqueries. For correlated subqueries, the subquery uses values from the parent subquery.

Conceptually, the subqueries are run once for every single row in the parent query. Perhaps a simple way of envisioning this is that the correlated subquery is a **function** that is applied to every row in the source dataset.

For example, suppose that we want to find the minimum grade for every course. We could do that as follows:

```sql
SELECT *
FROM grades grades_parent
WHERE grade =
    (SELECT min(grade)
     FROM grades
     WHERE grades.course = grades_parent.course);
```

| grade | course |
|------:|--------|
| 7     | Math   |
| 8     | CS     |

The subquery uses a column from the parent query (`grades_parent.course`). Conceptually, we can see the subquery as a function where the correlated column is a parameter to that function:

```sql
SELECT min(grade)
FROM grades
WHERE course = ?;
```

[8] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
The table below shows which PyIceberg features are currently available.

| Feature                  | Supported | Link                                                                                                  | Comment                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

[9] Code location snapshot size limits
https://docs.dagster.io/deployment/dagster-plus/management/snapshot-size-limits
When a code location is deployed, Dagster+ stores a serialized **snapshot** of its
definitions — a repository snapshot describing all of your assets, jobs, schedules,
sensors, and resources, plus a separate snapshot for each job — including the
built-in job Dagster uses to materialize your assets when a run doesn't target a
specific named job. These snapshots are what the Dagster+ UI and agents read to
display and run your definitions.

Each individual snapshot can be at most **130 MB** uncompressed.

[10] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).
````

**Answer to label**

```text
Useful for correlating Dagster runs to snapshots by adding tags to snapshot. Not configurable by end-user.
```

LABEL: true
NOTE: 

---

## Item 33 of 63

**Question**

> How do I set the maximum seconds to wait before a connection attempt fails?

**Passages shown to the model**

````text
[1] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_retry_deadline_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
After a query job times out, or encounters a transient error, dbt will wait one second before retrying the same query. In cases where queries are repeatedly timing out, this can add up to a long wait. You can set the `job_retry_deadline_seconds` configuration to set the total number of seconds you're willing to wait ("deadline") while retrying the same query. If dbt hits the deadline, it will give up and return an error.

Combining the four configurations above, we can maximize our chances of mitigating intermittent query errors. In the example below, we will wait up to 30 seconds for initial job creation. Then, we'll wait up to 10 minutes (600 seconds) for the query to return results. If the query times out, or encounters a transient error, we will retry it up to 5 times. The whole process cannot take longer than 20 minutes (1200 seconds). At that point, dbt will raise an error.

```yaml
my-profile:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth
      project: abc-123
      dataset: my_dataset
      job_creation_timeout_seconds: 30
      job_execution_timeout_seconds: 600
      job_retries: 5
      job_retry_deadline_seconds: 1200

```

[2] Connect Teradata to dbt Core > dbt dependent packages version compatibility > Connecting to Teradata > Description of Teradata Profile Fields
https://docs.getdbt.com/docs/local/connect-data-platform/teradata-setup
`retries`               |   `0`       | integer        | Allows an adapter to automatically try again when the attempt to open a new connection on the database has a transient, infrequent error. This option can be set using the retries configuration. Default value is 0. The default wait period between connection attempts is one second. retry_timeout (seconds) option allows us to adjust this waiting period.
`runstartup`            |  "false"    | quoted boolean | Controls whether the user's STARTUP SQL request is executed after logon. For more information, refer to User STARTUP SQL Request. Equivalent to the Teradata JDBC Driver RUNSTARTUP connection parameter. If retries is set to 3, the adapter will try to establish a new connection three times if an error occurs.
`sessions`              |             | quoted integer | Specifies the number of data transfer connections for FastLoad or FastExport. The default (recommended) lets the database choose the appropriate number of connections. Equivalent to the Teradata JDBC Driver SESSIONS connection parameter.

[3] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
For a general overview of this process, see the official docs for [Creating Short-lived Service Account Credentials](https://cloud.google.com/iam/docs/create-short-lived-credentials-direct).

Job retry deadline seconds is the maximum amount of time BigQuery will spend retrying a job before it gives up.

Job creation timeout seconds is the maximum time BigQuery will wait to start the job. If the job doesn’t start within that time, it times out.

[4] Full deployment settings > Settings > Run monitoring (run_monitoring)
https://docs.dagster.io/deployment/dagster-plus/deploying-code/full-deployments/full-deployment-settings-reference
The `run_monitoring` settings allow you to define how long Dagster+ should wait for runs to start before making them as failed, or to terminate before marking them as canceled.

```yaml
run_monitoring:
  start_timeout_seconds: 1200
  cancel_timeout_seconds: 1200
  max_runtime_seconds: 7200
  free_slots_after_run_end_seconds: 300
```

[5] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[6] Connect Microsoft SQL Server to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/mssql-setup
| `trust_cert`           | Set this to `true` to trust the server certificate. See [above](#connection-encryption).                                                           |                    | `false`       |
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[7] PostgreSQL Extension Functions > postgres_configure_pool > Returns
https://duckdb.org/docs/stable/core_extensions/postgres/functions
A table with the following columns:

* `catalog_name` (`VARCHAR`): the name (alias) of the attached Postgres database
* `acquire_mode` (`VARCHAR`): how to acquire connections from the pool: `'force'` (always connect, ignore pool limit), `'wait'` (block until available), `'try'` (fail immediately if unavailable)
* `available_connections` (`UBIGINT`): the number of idle connection that are currently available in the pool
* `max_connections` (`UBIGINT`): maximum number of connections that are allowed to be cached in the pool.
* `wait_timeout_millis` (`UBIGINT`): maximum number of milliseconds to wait when acquiring a connection from a pool where all available connections are already taken; only applicable to the `wait` acquire-mode
* `cache_hits` (`UBIGINT`): number of times a cached connection was successfully returned from the pool
* `cache_misses` (`UBIGINT`): number of times a new connection was created by the pool

[8] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_execution_timeout_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
No timeout is set by default. For historical reasons, some query types use a default of 300 seconds when the `job_execution_timeout_seconds` configuration is not set. When you do set the `job_execution_timeout_seconds`, if any dbt query takes more than the configured number of seconds to finish, the `dbt-bigquery` adapter will run into an exception:

```
 Operation did not complete within the designated timeout.
```

Note

The `job_execution_timeout_seconds` represents the number of seconds to wait for the [underlying HTTP transport](https://cloud.google.com/python/docs/reference/bigquery/latest/google.cloud.bigquery.job.QueryJob#google_cloud_bigquery_job_QueryJob_result). It _doesn't_ represent the maximum allowable time for a BigQuery job itself. 
Normally, BigQuery keeps running the job even if this timeout is reached; however, `dbt-bigquery` will send a request to BigQuery to cancel it.

[9] Connect Microsoft Fabric Data Warehouse to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/fabric-setup
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[10] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
| [Impersonate service account](#impersonate-service-account)    | Allows users authenticated locally to access BigQuery resources under a specified service account   | String  | `service-account@project.iam.gserviceaccount.com` |
| [Job retry deadline seconds](#job-retry-deadline-seconds)     | Sets the total number of seconds BigQuery will attempt to retry a job if it fails    | Integer | `600`                       |
| [Job creation timeout seconds](#job-creation-timeout-seconds)   | Specifies the maximum timeout for the job creation step       | Integer | `120`                       |
| [Google cloud storage-bucket](#google-cloud-storage-bucket)    | Location for storing objects in Google Cloud Storage   | String  | `my-bucket`                 |
| [Dataproc region](#dataproc-region)                | Specifies the cloud region for running data processing jobs    | String  | `US`, `EU`, `asia-northeast1` |
| [Dataproc cluster name](#dataproc-cluster-name)          | Assigns a unique identifier to a group of virtual machines in Dataproc          | String  | `my-cluster`                |
````

**Answer to label**

```text
For BigQuery, you can set the `job_execution_timeout_seconds` to define the maximum time to wait before a connection attempt fails. For Teradata, the `job_retries` and `retry_timeout` (seconds) can be used to adjust the waiting period between connection attempts. For Microsoft SQL Server, the `login_timeout` can be set to specify the amount of seconds to wait until a response from the server is received when establishing a connection.
```

LABEL: false
NOTE: 

---

## Item 34 of 63

**Question**

> How do I configure a job to start only after another job has finished?

**Passages shown to the model**

````text
[1] Deploy jobs > Create and schedule jobs {#create-and-schedule-jobs} > Scheduled jobs and `state:modified`
https://docs.getdbt.com/docs/deploy/deploy-jobs
### Trigger on job completion  
To _chain_ deploy jobs together:
1. In the **Triggers** section, enable the **Run when another job finishes** option.
2. Select the project that has the deploy job you want to run after completion.
3. Specify the upstream (parent) job that, when completed, will trigger your job.
   - You can also use the [Create Job API](/dbt-cloud/api-v2#/operations/Create%20Job) to do this.
4. In the **Completes on** option, select the job run status(es) that will [enqueue](/docs/deploy/job-scheduler#scheduler-queue) the deploy job.

5. You can set up a configuration where an upstream job triggers multiple downstream (child) jobs and jobs in other projects. You must have proper [permissions](/docs/platform/manage-access/enterprise-permissions#project-role-permissions) to the project and job to configure the trigger.

If another job triggers your job to run, you can find a link to the upstream job in the [run details section](/docs/deploy/run-visibility#job-run-details).

[2] Productionize your dbt Databricks project > Create and schedule a production job
https://docs.getdbt.com/guides/productionize-your-dbt-databricks-project
- If you want your  job scheduled by another orchestrator, like Databricks Workflows, see the [Advanced Considerations](#advanced-considerations) section below.

This is just one example of an all-or-nothing command list designed to minimize wasted computing. The [job command list](/docs/deploy/job-commands) and [selectors](/reference/node-selection/syntax) provide a lot of flexibility on how your DAG will execute. You may want to design yours to continue running certain models if others fail. You may want to set up multiple jobs to refresh models at different frequencies. See our [Job Creation Best Practices discourse](https://discourse.getdbt.com/t/job-creation-best-practices-in-dbt-cloud-feat-my-moms-lasagna/2980) for more job design suggestions.

After your job is set up and runs successfully, configure your **[project artifacts](/docs/deploy/artifacts)** to make this job inform your production docs site and data sources dashboard that can be reached from the UI.

This will be our main production job to refresh data that will be used by end users. Another job everyone should include in their dbt project is a continuous integration job.

[3] Airflow and dbt > Introduction
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
Many organizations already use [Airflow](https://airflow.apache.org/) to orchestrate their data workflows.  works great with Airflow, letting you execute your dbt code in  while keeping orchestration duties with Airflow. This ensures your project's metadata (important for tools like ) is available and up-to-date, while still enabling you to use Airflow for general tasks such as:

- Scheduling other processes outside of dbt runs
- Ensuring that a [dbt job](/docs/deploy/job-scheduler) kicks off before or after another process outside of 
- Triggering a dbt job only after another has completed

In this guide, you'll learn how to:

1. Create a working local Airflow environment
2. Invoke a  job with Airflow
3. Reuse tested and trusted Airflow code for your specific use cases

You’ll also gain a better understanding of how this will:

- Reduce the cognitive load when building and maintaining pipelines
- Avoid dependency hell (think: `pip install` conflicts)
- Define clearer handoff of workflows between data engineers and analytics engineers

[4] Continuous deployment in dbt > Trigger jobs with automation or APIs
https://docs.getdbt.com/docs/deploy/continuous-deployment
[Merge jobs](/docs/deploy/merge-jobs) and [deploy jobs](/docs/deploy/deploy-jobs) start from your [ provider](/docs/platform/git/configure-git) or from other triggers you configure inside . Merge jobs that react to merges use the webhook flow summarized in [How merge jobs work](#how-merge-jobs-work) below and detailed under [Set up job trigger on Git merge](/docs/deploy/merge-jobs#set-up-merge-jobs).

To start the same merge or deployment job from your own tooling, use the [Administrative API](/docs/dbt-apis/admin-api) and [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run). Configure and validate the job in  first, note the account and job identifiers from the deployment URL or job settings, authenticate with [service tokens](/docs/dbt-apis/service-tokens) or [personal access tokens](/docs/dbt-apis/user-tokens), assemble the HTTPS request headers and JSON body from [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run), then monitor the resulting run alongside any webhook-triggered executions in job history.

[5] About state-aware orchestration > About state-aware orchestration > Optimizing builds with state-aware orchestration > Handling concurrent jobs
https://docs.getdbt.com/docs/deploy/state-aware-about
- If both jobs reach the same model at exactly the same time, one job waits until the other finishes. This is to prevent collisions in the data warehouse when two jobs try to build the same model at the same time.
- After the first job finishes building the model, the second job still checks whether a rebuild is needed. If there are new data or code changes to incorporate, the second job builds the model again. If there are no changes and building the model would produce the same result, the second job reuses the model.

To prevent a job from being built too frequently even when the code or data state has changed, you can reduce build frequency by using the `build_after` config. For information on how to use `build_after`, refer to [Model freshness](/reference/resource-configs/freshness) and [Advanced configurations](/docs/deploy/state-aware-setup#advanced-configurations).

[6] Connect Decodable to dbt Core > Supported features
https://docs.getdbt.com/docs/local/connect-data-platform/decodable-setup
| Seeds | Yes | Running the `dbt seed` command performs the following steps for each specified seed:     Create a REST connection and an associated stream with the same name as the seed.   Activate the connection.   Send the data stored in the seed’s `.csv` file to the connection as events.  Deactivate the connection.   After the `dbt seed` command has finished running, you can access the seed's data on the newly created stream.  |
| Tests | Yes | The `dbt test` command behaves differently depending on the `materialize_tests` option set for the specified target.   If `materialize_tests = false`, then tests are only run after the preview job has completed and returned results. How long a preview job takes as well as what records are returned are defined by the `timeout` and `preview_start` configurations respectively.   If `materialize_tests = true`, then dbt persists the specified tests as pipeline/stream pairs in Decodable. Use this configuration to allow for continuous testing of your models. You can run a preview on the created stream with the Decodable CLI or web interface to monitor the results.  |

[7] Continuous integration jobs in dbt > Troubleshooting
https://docs.getdbt.com/docs/deploy/ci-jobs
This usually means the comparison manifest does not line up with your branch’s commits. Another job overwrote `manifest.json` with different settings, Production (or another deferred environment) advanced after someone else merged while your pull request stayed open, or the manifest is stale right after a merge. Built-in deferral targets an environment, not a hand-picked job ID.

To resolve this, merge or rebase the latest base branch into your pull request so your branch includes recent merges. To refresh the comparison manifest without waiting on a long deploy, use a [merge job](/docs/deploy/merge-jobs) in the same environment your CI job defers to. For example, one that runs `dbt parse --no-partial-parse` (or [`dbt compile`](/reference/commands/compile)) immediately after merges.

won't trigger a CI job run if the latest commit in a pull or merge request has already triggered a run for that job. However, some providers (like GitHub) will enforce the result of the existing run on multiple pull/merge requests.

Scenarios where  does not trigger a CI job with Azure DevOps:

[8] Job scheduler > Deactivation of jobs
https://docs.getdbt.com/docs/deploy/job-scheduler
To reduce unnecessary resource consumption and reduce contention for run slots in your account,  will deactivate a [deploy job](/docs/deploy/deploy-jobs) or a [CI job](/docs/deploy/ci-jobs) if it reaches 100 consecutive failing runs. A banner containing this message is displayed when a job is deactivated: "Job has been deactivated due to repeated run failures. To reactivate, verify the job is configured properly and run manually or reenable any trigger". When this happens, scheduled and triggered-to-run jobs will no longer be enqueued.

Jobs can also be deactivated when a  account is inactive. Account owners receive a warning after 90 days without account activity. If there is no activity for another 7 days,  deactivates jobs in the account. A banner containing this message is displayed when a job is deactivated because the account is inactive: "Job has been deactivated because the account is inactive. To reactivate, either log out and log back in to dbt, then wait up to 30 minutes for the system to reactivate the job, or manually edit and save the job."

[9] Setting up state-aware orchestration > Setting up state-aware orchestration > Example
https://docs.getdbt.com/docs/deploy/state-aware-setup
Let's use an example to illustrate how to customize our project so a model and its parent model are rebuilt only if they haven't been refreshed in the past 4 hours &mdash; even if a job runs more frequently than that.

A Jaffle shop has recently expanded globally and wanted to make savings. To reduce spend, they found out about 's state-aware orchestration and want to rebuild models only when needed. Maggie &mdash; the analytics engineer &mdash; wants to configure her dbt `jaffle_shop` project to only rebuild certain models if they haven't been refreshed in the last 4 hours, even if a job runs more often than that.

To do this, she uses the model `freshness` config. This config helps state-aware orchestration decide _when_ a model should be rebuilt.

Note that for every `freshness` config, you're required to set values for both `count` and `period`. This applies to all `freshness` types: `freshness.warn_after`, `freshness.error_after`, and `freshness.build_after`.

Refer to the following examples for using the `freshness` config in the model file, in the project YAML file, and in the config block of the `model.sql` file:

[10] Airflow and dbt > Create a dbt job
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
[Create a job in your  account](/docs/deploy/deploy-jobs#create-and-schedule-jobs), paying special attention to the information in the bullets below.

- Configure the job with the full commands that you want to include when this job kicks off. This sample code has Airflow triggering the  job and all of its commands, instead of explicitly identifying individual models to run from inside of Airflow.
- Ensure that the schedule is turned **off** since we’ll be using Airflow to kick things off.
- Once you hit `save` on the job, make sure you copy the URL and save it for referencing later. The url will look similar to this:

```html
https://YOUR_ACCESS_URL/#/accounts/{account_id}/projects/{project_id}/jobs/{job_id}/
```
````

**Answer to label**

```text
To configure a job to start only after another job has finished, in the Triggers section, enable the Run when another job finishes option. Then, select the upstream (parent) job that, when completed, will trigger your job.
```

LABEL: true
NOTE: 

---

## Item 35 of 63

**Question**

> How do I export a database to a directory using CSV format in DuckDB?

**Passages shown to the model**

````text
[1] EXPORT and IMPORT DATABASE Statements > Examples
https://duckdb.org/docs/stable/sql/statements/export
Export the database to the target directory 'target_directory' as CSV files:

```sql
EXPORT DATABASE 'target_directory';
```

Export to directory 'target_directory', using the given options for the CSV serialization:

```sql
EXPORT DATABASE 'target_directory' (FORMAT csv, DELIMITER '|');
```

Export to directory 'target_directory', tables serialized as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

Export to directory 'target_directory', tables serialized as Parquet, compressed with Zstd, with a row_group_size of 100,000:

```sql
EXPORT DATABASE 'target_directory' (
    FORMAT parquet,
    COMPRESSION zstd,
    ROW_GROUP_SIZE 100_000
);
```

Reload the database again:

```sql
IMPORT DATABASE 'source_directory';
```

Alternatively, use a `PRAGMA`:

```sql
PRAGMA import_database('source_directory');
```

For details regarding the writing of Parquet files, see the [Parquet Files page in the Data Import section]({% link docs/current/data/parquet/overview.md %}#writing-to-parquet-files) and the [`COPY` Statement page]({% link docs/current/sql/statements/copy.md %}).

[2] Reading and Writing Parquet Files > Writing to Parquet Files
https://duckdb.org/docs/stable/data/parquet/overview
```sql
COPY
    lineitem
    TO 'lineitem-with-custom-dictionary-size.parquet'
    (FORMAT parquet, STRING_DICTIONARY_PAGE_SIZE_LIMIT 100_000);
```

DuckDB's `EXPORT` command can be used to export an entire database to a series of Parquet files. See the [“`EXPORT` statement” page]({% link docs/current/sql/statements/export.md %}) for more details:

Export the table contents of the entire database as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[3] Relational API > Output > `to_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
to_csv(self: _duckdb.DuckDBPyRelation, file_name: str, *, sep: object = None, na_rep: object = None, header: object = None, quotechar: object = None, escapechar: object = None, date_format: object = None, timestamp_format: object = None, quoting: object = None, encoding: object = None, compression: object = None, overwrite: object = None, per_thread_output: object = None, use_tmp_file: object = None, partition_by: object = None, write_partition_columns: object = None) -> None
```

[4] Dot Commands > `.output`: Writing Results to a File
https://duckdb.org/docs/stable/clients/cli/dot_commands
A common output format is CSV, or comma separated values. DuckDB supports [SQL syntax to export data as CSV or Parquet]({% link docs/current/sql/statements/copy.md %}#copy-to), but the CLI-specific commands may be used to write a CSV instead if desired.

```sql
.mode csv
.once my_output_file.csv
SELECT 1 AS col_1, 2 AS col_2
UNION ALL
SELECT 10 AS col1, 20 AS col_2;
```

The file `my_output_file.csv` will then contain:

```csv
col_1,col_2
1,2
10,20
```

By passing special options (flags) to the `.once` command, query results can also be sent to a temporary file and automatically opened in the user's default program. Use either the `-e` flag for a text file (opened in the default text editor), or the `-x` flag for a CSV file (opened in the default spreadsheet editor). This is useful for more detailed inspection of query results, especially if there is a relatively large result set. The `.excel` command is equivalent to `.once -x`.

```sql
.once -e
SELECT 'quack' AS hello;
```

The results then open in the default text file editor of the system, for example:

[5] CSV Import > Writing CSV Files
https://duckdb.org/docs/stable/data/csv/overview
DuckDB can write CSV files using the [`COPY ... TO` statement]({% link docs/current/sql/statements/copy.md %}#copy--to).

[6] Data Import > Recommended Import Methods
https://duckdb.org/docs/stable/guides/performance/import
When importing data from other systems to DuckDB, there are several considerations to take into account.
We recommend importing using the following order:

1. For systems which are supported by a DuckDB scanner extension, it's preferable to use the scanner. DuckDB currently offers scanners for [MySQL]({% link docs/current/guides/database_integration/mysql.md %}), [PostgreSQL]({% link docs/current/guides/database_integration/postgres.md %}) and [SQLite]({% link docs/current/guides/database_integration/sqlite.md %}), as well as a generic [ODBC scanner]({% link docs/current/core_extensions/odbc/overview.md %}).
2. If there is a bulk export feature in the data source system, export the data to Parquet or CSV format, then load it using DuckDB's [Parquet]({% link docs/current/guides/file_formats/parquet_import.md %}) or [CSV loader]({% link docs/current/guides/file_formats/csv_import.md %}).
3. If the approaches above are not applicable, consider using the DuckDB [appender]({% link docs/current/data/appender.md %}), currently available in the C, C++, Go, Java, and Rust APIs.

[7] Reading and Writing Parquet Files > Examples
https://duckdb.org/docs/stable/data/parquet/overview
Export the table contents of the entire database as parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[8] Importing Duckbox Tables > Loading Duckbox Tables to DuckDB
https://duckdb.org/docs/stable/guides/snippets/importing_duckbox_tables
First, we save the table above as `duckbox.csv`.
Then, we clean it using `sed`:

```bash
echo -n > duckbox-cleaned.csv
sed -n "2s/^│ *//;s/ *│$//;s/ *│ */│/p;2q" duckbox.csv >> duckbox-cleaned.csv
sed "1,4d;\$d;s/^│ *//;s/ *│$//;s/ *│ */│/g" duckbox.csv >> duckbox-cleaned.csv
```

The `duckbox-cleaned.csv` file looks as follows:

```text
a│b
hello│42
world│84
```

We can then simply load this to DuckDB via:

```sql
FROM read_csv('duckbox-cleaned.csv', delim = '│');
```

And export it to a CSV:

```sql
COPY (FROM read_csv('duckbox-cleaned.csv', delim = '│')) TO 'out.csv';
```

```text
a,b
hello,42
world,84
```

[9] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[10] Guides > Data Import and Export > CSV Files
https://duckdb.org/docs/stable/guides/overview
* [How to load a CSV file into a table]({% link docs/current/guides/file_formats/csv_import.md %})
* [How to export a table to a CSV file]({% link docs/current/guides/file_formats/csv_export.md %})
````

**Answer to label**

````text
Export the database to the target directory 'target_directory' as CSV files:

```sql
EXPORT DATABASE 'target_directory';
```
[1]
````

LABEL: true
NOTE: 

---

## Item 36 of 63

**Question**

> How do I configure a dbt model to be materialized as a Snowflake Semantic View?

**Passages shown to the model**

````text
[1] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
When you run dbt, this model compiles to a Snowflake `CREATE SEMANTIC VIEW` statement.

[2] Snowflake configurations > Dynamic tables > Highlighted features > Materialize models as Snowflake Semantic Views
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics.

Semantic view models use Snowflake’s semantic view syntax (for example, `TABLES`, `DIMENSIONS`, and `METRICS`) rather than a standard `SELECT` query.

The example below is adapted from [Getting Started with Snowflake Semantic View](https://quickstarts.snowflake.com/guide/snowflake-semantic-view/index.html?index=..%2F..index#3).

[3] Quickstart for dbt and Teradata > Change the way your model is materialized
https://docs.getdbt.com/guides/teradata-qs
One of the most powerful features of dbt is that you can change the way a model is materialized in your warehouse, simply by changing a configuration value.  You can change things between tables and views by changing a keyword rather than writing the data definition language (DDL) to do this behind the scenes.

By default, everything gets created as a view. You can override that at the directory level so everything in that directory will materialize to a different materialization.

1. Edit your `dbt_project.yml` file.
    - Update your project `name` to:

```yaml
      name: 'jaffle_shop'
      ```

- Configure `jaffle_shop` so everything in it will be materialized as a table; and configure `example` so everything in it will be materialized as a view. Update your `models` config in the project YAML file to:

```yaml
      models:
        jaffle_shop:
          +materialized: table
      ```

- Click **Save**.

2. Enter the `dbt run` command. Your `bi_customers` model should now be built as a table!
    :::info
    To do this, dbt had to first run a `drop view` statement (or API call on BigQuery), then a `create table as` statement.
    :::

[4] Doris/SelectDB configurations > Models > View Materialization
https://docs.getdbt.com/reference/resource-configs/doris-configs
A dbt model can be created as a Doris view and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[5]  About properties.yml context > Example configuration
https://docs.getdbt.com/reference/dbt-jinja-functions/properties-yml-context
```yml
# Configure this model to be materialized as a view
# in development and a table in production/CI contexts

models:
  - name: dim_customers
    config:
      materialized: "{{ 'view' if target.name == 'dev' else 'table' }}"
```

[6] Snowflake configurations > Dynamic tables > Highlighted features > Reference Semantic Views in other dbt models
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
Use `ref()` for Semantic Views defined in your dbt project, and use `source()` for existing external Semantic Views.

```sql
{{ config(materialized='view') }}

select * from semantic_view(
  {{ ref('<semantic_view_model_name>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

```sql
{{ config(materialized='table') }}

select * from semantic_view(
  {{ source('<source_name>', '<semantic_view>') }}
  METRICS ...
  DIMENSIONS ...
  WHERE ...
)
```

[7] ClickHouse configurations > ClickHouse configurations > View materialization
https://docs.getdbt.com/reference/resource-configs/clickhouse-configs
A dbt model can be created as a [ClickHouse view](https://clickhouse.com/docs/en/sql-reference/table-functions/view/)
and configured using the following syntax:

```yaml
models:
  <resource-path>:
    +materialized: view
```

```jinja
{{ config(materialized = "view") }}
```

[8] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
### Install the package
Prerequisite
- This package requires `dbt` version `>=1.0.0, <2.0.0`. For the latest compatibility details, refer to the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/).
- Your Snowflake account supports Semantic Views.
- Your role has permission to create Semantic Views.
- You can write to a database and schema where you have create privileges.

Add `dbt_semantic_view` to your `packages.yml` file:

```yaml
packages:
  - package: Snowflake-Labs/dbt_semantic_view
    version: 1.0.3
```

Run `dbt deps` to install package dependencies:

```shell
dbt deps
```

Verify the package was installed by confirming `dbt_semantic_view` is present in your `dbt_packages/` directory.

[9] Snowflake configurations > Dynamic tables > Troubleshooting dynamic tables
https://docs.getdbt.com/reference/resource-configs/snowflake-configs
If your dynamic table model fails to rerun with the following error message after the initial execution:

```sql
SnowflakeDynamicTableConfig.__init__() missing 6 required positional arguments: 'name', 'schema_name', 'database_name', 'query', 'target_lag', and 'snowflake_warehouse'
```

Ensure that `QUOTED_IDENTIFIERS_IGNORE_CASE` on your account is set to `FALSE`.

## Semantic Views
[Snowflake Semantic Views](https://docs.snowflake.com/en/user-guide/views-semantic/overview) provide a native schema-level object for centralizing metric definitions and reducing fragmented metric logic across BI and analytics tools.

Use the [`dbt_semantic_view` package](https://hub.getdbt.com/Snowflake-Labs/dbt_semantic_view/latest/) to define and manage Snowflake Semantic Views in your dbt project. This lets you keep Semantic View definitions in version control and apply your existing testing and CI/CD workflows to your .

[10] Semantic models
https://docs.getdbt.com/docs/build/semantic-models
Semantic models are the foundation for data definition in MetricFlow, which powers the :

- Think of semantic models as nodes connected by entities in a semantic graph.
- MetricFlow uses YAML configuration files to create this graph for querying metrics.
- Each semantic model corresponds to a dbt model in your DAG, requiring a unique YAML configuration for each semantic model.
- You can create multiple semantic models from a single dbt model (SQL or Python), as long as you give each semantic model a unique name.
- Configure semantic models in a YAML file within your dbt project directory. Refer to the [best practices guide](/best-practices/how-we-build-our-metrics/semantic-layer-1-intro) for more info on project structuring.
- Organize them under a `metrics:` folder or within project sources as needed.
````

**Answer to label**

```text
Use the `semantic_view` materialization to define Snowflake Semantic Views in dbt, including tables, relationships, facts, dimensions, and metrics. The example below is adapted from [Getting Started with Snowflake Semantic View](https://quickstarts.snowflake.com/guide/snowflake-semantic-view/index.html?index=..%2F..index#3).
```

LABEL: true
NOTE: 

---

## Item 37 of 63

**Question**

> How do I include a single quote in a string literal in duckdb?

**Passages shown to the model**

````text
[1] Literal Types > String Literals > Escape String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
To escape a single quote (apostrophe) character in a string literal, use `''`. For example, `SELECT '''' AS s` returns `'`.

To enable some common escape sequences, such as `\n` for the newline character, prefix a string literal with `e` (or `E`).

```sql
SELECT e'Hello\nworld' AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

The following backslash escape sequences are supported:

| Escape sequence | Name | ASCII code |
|:--|:--|--:|
| `\b` | backspace | 8 |
| `\f` | form feed | 12 |
| `\n` | newline | 10 |
| `\r` | carriage return |  13 |
| `\t` | tab | 9 |

[2] About cross-database macros > Cross-database macros > SQL expressions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
A SQL expression may take forms like the following:
- function
- column name
- date literal
- string literal
- &lt;other data type&gt; literal (number, etc)
- `NULL`

Example:
Suppose there is an `orders` table with a column named `order_date`. The following shows 3 different types of expressions:

```sql
select
    date_trunc(month, order_date) as expression_function,
    order_date as expression_column_name,
    '2016-03-09' as expression_date_literal,
    'Pennsylvania' as expression_string_literal,
    3 as expression_number_literal,
    NULL as expression_null,
from orders
```

Note that the string literal example includes single quotes. (Note: the string literal character may vary per database. For this example, we suppose a single quote.) To refer to a SQL string literal in Jinja, surrounding double quotes are required.

So within Jinja, the string values would be:
- `"date_trunc(month, order_date)"`
- `"order_date"`
- `"'2016-03-09'"`
- `"'Pennsylvania'"`
- `"NULL"`

[3] About cross-database macros > Cross-database macros > String literal functions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
### escape_single_quotes
__Args__:

* `value`: Jinja string literal value

This macro adds escape characters for any single quotes within the provided string literal. Note: if given a column, it will only operate on the column _name_, not the values within the column.

To escape quotes for column values, consider a macro like [replace](#replace) or a regular expression replace.

**Usage**:

```sql
{{ dbt.escape_single_quotes("they're") }}
{{ dbt.escape_single_quotes("ain't ain't a word") }}
```

**Sample Output (PostgreSQL)**:

```sql
they''re
ain''t ain''t a word
```

### string_literal
__Args__:

* `value`: Jinja string value

This macro converts a Jinja string into a SQL string literal.

To cast column values to a string, consider a macro like [safe_cast](#safe_cast) or an ordinary cast.

**Usage**:

```sql
select {{ dbt.string_literal("Pennsylvania") }}
```

**Sample Output (PostgreSQL)**:

```sql
select 'Pennsylvania'
```

[4] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Auto-materialize       | `auto_materialize`       | Controls how assets are auto-materialized.                                                                                                      |
| Backfills              | `backfills`              | Controls how backfills are processed.                                                                                                           |

Environment variables in YAML configuration are supported by using an `env:` key instead of a literal string value. Sample configurations in this reference include examples using environment variables.

[5] Execution Format > Vector Format > Constant Vectors
https://duckdb.org/docs/stable/internals/vector
Constant vectors are physically stored as a single constant value.

Constant vectors are useful when data elements are repeated – for example, when representing the result of a constant expression in a function call, the constant vector allows us to only store the value once.

```sql
SELECT lst || 'duckdb'
FROM range(1000) tbl(lst);
```

Since `duckdb` is a string literal, the value of the literal is the same for every row. In a flat vector, we would have to duplicate the literal 'duckdb' once for every row. The constant vector allows us to only store the literal once.

Constant vectors are also emitted by the storage when decompressing from constant compression.

[6] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
DuckDB supports dollar-quoted string literals, which are surrounded by double-dollar symbols (`$$`):

```sql
SELECT $$Hello
world$$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

```sql
SELECT $$The price is $9.95$$ AS msg;
```

|        msg         |
|--------------------|
| The price is $9.95 |

Even more, you can insert alphanumeric tags in the double-dollar symbols to allow for the use of regular double-dollar symbols *within* the string literal:

```sql
SELECT $tag$ this string can contain newlines,
'single quotes',
"double quotes",
and $$dollar quotes$$ $tag$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

[7] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
```text
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                              msg                                               │
│                                            varchar                                             │
├────────────────────────────────────────────────────────────────────────────────────────────────┤
│  this string can contain newlines,\n'single quotes',\n"double quotes",\nand $$dollar quotes$$  │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

[Implicit concatenation](#implicit-string-literal-concatenation) only works for single-quoted string literals, not with dollar-quoted ones.

[8] Expression API > Constant Expression
https://duckdb.org/docs/stable/clients/python/expression
This expression contains a single value.

```python
import duckdb
import pandas as pd

df = pd.DataFrame({
    'a': [1, 2, 3, 4],
    'b': [True, None, False, True],
    'c': [42, 21, 13, 14]
})

const = duckdb.ConstantExpression('hello')
duckdb.df(df).select(const).show()
```

```text
┌─────────┐
│ 'hello' │
│ varchar │
├─────────┤
│ hello   │
│ hello   │
│ hello   │
│ hello   │
└─────────┘
```

[9] About cross-database macros > Cross-database macros > All functions (alphabetical)
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
[**String functions**](#string-functions)
- [concat](#concat)
- [hash](#hash)
- [length](#length)
- [position](#position)
- [replace](#replace)
- [right](#right)
- [split_part](#split_part)

[**String literal functions**](#string-literal-functions)
- [escape_single_quotes](#escape_single_quotes)
- [string_literal](#string_literal)

[**Aggregate and window functions**](#aggregate-and-window-functions)
- [any_value](#any_value)
- [bool_or](#bool_or)
- [listagg](#listagg)

[**Cast functions**](#cast-functions)
- [cast](#cast)
- [cast_bool_to_text](#cast_bool_to_text)
- [safe_cast](#safe_cast)

[**Comparison functions**](#comparison-functions)
- [equals](#equals)

[**Date and time functions**](#date-and-time-functions)
- [date](#date)
- [dateadd](#dateadd)
- [datediff](#datediff)
- [date_trunc](#date_trunc)
- [last_day](#last_day)

[10] Literal Types > String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
String literals are delimited using single quotes (`'`, apostrophe) and result in `STRING_LITERAL` values.
Note that double quotes (`"`) cannot be used as string delimiter character: instead, double quotes are used to delimit [quoted identifiers]({% link docs/current/sql/dialect/keywords_and_identifiers.md %}#identifiers).
````

**Answer to label**

```text
To escape a single quote (apostrophe) character in a string literal, use `''`. For example, `SELECT '''' AS s` returns `'` [1].
```

LABEL: true
NOTE: 

---

## Item 38 of 63

**Question**

> How can I specify a configuration schema for an op in Dagster?

**Passages shown to the model**

```text
[1] Ops > Defining an op > Op configuration
https://docs.dagster.io/guides/build/ops
Ops in Dagster can specify a config schema which makes them configurable and parameterizable at execution time. The configuration system is explained in detail in the [Config schema documentation](/guides/operate/configuration/run-configuration).

Op functions can specify an annotated `config` parameter for the op's configuration. The config class, which subclasses  (which wraps [`pydantic.BaseModel`](https://docs.pydantic.dev/usage/models/#basic-model-usage)) specifies the configuration schema for the op. Op configuration can be used to specify op behavior at runtime, making ops more flexible and reusable.

For example, we can define an op where the API endpoint it queries is defined through its configuration:

[2] Run configuration
https://docs.dagster.io/guides/operate/configuration/run-configuration
When you launch a job that materializes, executes, or instantiates a configurable entity, such as an asset, op, or resource, you can provide _run configuration_ for that entity. Within the function that defines the entity, you can access the passed-in configuration through the `config` parameter. Typically, the provided run configuration values correspond to a _configuration schema_ attached to the asset, op, or resource definition. Dagster validates the run configuration against the schema and proceeds only if validation is successful.

A common use of configuration is for a [schedule](/guides/automate/schedules) or [sensor](/guides/automate/sensors) to provide configuration to the job run it is launching. For example, a daily schedule might provide the day it's running on to one of the assets as a config value, and that asset might use that config value to decide what day's data to read.

The code examples in this guide conform to the project structure generated by the [`create-dagster project` CLI command](/api/clis/create-dagster#create-dagster-project). For more information, see [Creating Dagster projects](/guides/build/projects/creating-projects).

[3] dagster-duckdb integration reference > DuckDB I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may want to have different assets stored in different DuckDB schemas. The DuckDB I/O manager allows you to specify the schema in several ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, as we did in [Step 1: Configure the DuckDB I/O manager](/integrations/libraries/motherduck/using-duckdb-with-dagster#step-1-configure-the-duckdb-io-manager) of the [Using Dagster with DuckDB tutorial](/integrations/libraries/motherduck/using-duckdb-with-dagster).

If you want to store assets in different schemas, you can specify the schema as metadata:

You can also specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[4] dagster-snowflake integration reference > Using the Snowflake I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/snowflake/reference
If you want to have different assets stored in different Snowflake schemas, the Snowflake I/O manager allows you to specify the schema in a few ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, like we did in [Step 1](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers#step-1-configure-the-snowflake-io-manager) of the [Snowflake I/O manager tutorial](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers).

To store assets in different schemas, specify the schema as metadata:

You can also specify the schema as part of the asset's asset key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[5] dagster-deltalake integration reference > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/deltalake/reference
You may want to have different assets stored in different Delta Lake schemas. The Delta Lake I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager, as we did in [Step 1](/integrations/libraries/deltalake/using-deltalake-with-dagster#step-1-configure-the-delta-lake-io-manager) of the [Using Dagster with Delta Lake tutorial](/integrations/libraries/deltalake/using-deltalake-with-dagster).

If you want to store assets in different schemas, you can specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The two options for specifying schema are mutually exclusive. If you provide `schema` configuration to the I/O manager, you cannot also provide it via the asset key and vice versa. If no `schema` is provided, either from configuration or asset keys, the default schema `public` will be used.

[6] Usage > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/iceberg/usage
You may want to have different assets stored in different Iceberg schemas. The Iceberg I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager.

If you want to store assets in different schemas, you can specify the schema as part of the asset key:

In this example, the `iris_dataset` asset will be stored in the `iris` schema, and the `daffodil_dataset` asset will be found in the `daffodil` schema.

Specifying a schema
The two options for specifying schema are mutually exclusive. If you provide
`schema` configuration to the I/O manager, you cannot also provide
it via the asset key, and vice versa. If no `schema` is provided,
either from configuration or asset keys, the default `public` schema
will be used.

[7] Executing jobs > Executing job subsets > Op selection syntax
https://docs.dagster.io/guides/build/jobs/job-execution
To specify op selection, Dagster supports a simple query syntax.

It works as follows:

- A query includes a list of clauses.
- A clause can be an op name, in which case that op is selected.
- A clause can be an op name preceded by `*`, in which case that op and all of its ancestors (upstream dependencies) are selected.
- A clause can be an op name followed by `*`, in which case that op and all of its descendants (downstream dependencies) are selected.
- A clause can be an op name followed by any number of `+`s, in which case that op and descendants up to that many hops away are selected.
- A clause can be an op name preceded by any number of `+`s, in which case that op and ancestors up to that many hops away are selected.

Let's take a look at some examples:

[8] Defining a custom I/O manager > Writing a per-input I/O manager
https://docs.dagster.io/guides/build/io-managers/defining-a-custom-io-manager
In some cases you may find that you need to load an input in a way other than the `load_input` function of the corresponding output's I/O manager. For example, let's say Team A has an op that returns an output as a Pandas DataFrame and specifies an I/O manager that knows how to store and load Pandas DataFrames. Your team is interested in using this output for a new op, but you are required to use PySpark to analyze the data. Unfortunately, you don't have permission to modify Team A's I/O manager to support this case. Instead, you can specify an input manager on your op that will override some of the behavior of Team A's I/O manager.

Since the method for loading an input is directly affected by the way the corresponding output was stored, we recommend defining your input managers as subclasses of existing I/O managers and just updating the `load_input` method. In this example, we load an input as a NumPy array rather than a Pandas DataFrame by writing the following:

[9] Ops
https://docs.dagster.io/guides/build/ops
- **Configuration**: Operations in a data pipeline are often parameterized by both upstream data (e.g. a stream of database records) and configuration parameters independent of upstream data (e.g. a "chunk size" of incoming records to operate on). Define configuration parameters by providing an associated [config schema](/guides/operate/configuration/run-configuration) to the op.

- **Event streams**: Ops emit a stream of [events](/guides/build/ops/op-events) during execution. Certain events are emitted by default - such as indicating the start of an op's execution - but op authors are additionally given access to an event API.

This can be used to report data asset creation or modification (), the result of a data quality check (), or other arbitrary information. Event streams can be visualized in [the Dagster UI](/guides/operate/webserver#dagster-ui-reference). This rich log of execution facilitates debugging, inspection, and real-time monitoring of running jobs.

[10] Dagster OSS deployment architecture > Deployment configuration
https://docs.dagster.io/deployment/oss/oss-deployment-architecture
| [Dagster instance](/deployment/oss/oss-instance-configuration) | `dagster.yaml`   | The Dagster instance is responsible for managing all deployment-wide components, such as the database. You can specify the configuration for instance-level components in `dagster.yaml`.                                                                                                                                                                   |
| [Workspace](/guides/build/projects/workspaces/workspace-yaml)  | `workspace.yaml` | Workspace files define how to access and load your code. You can define workspace configuration using `workspace.yaml`.                                                                                                                                                                                                                                     |
```

**Answer to label**

```text
Ops in Dagster can specify a config schema which makes them configurable and parameterizable at execution time. The configuration system is explained in detail in the [Config schema documentation](/guides/operate/configuration/run-configuration). Op functions can specify an annotated `config` parameter for the op's configuration. The config class, which subclasses  (which wraps [`pydantic.BaseModel`](https://docs.pydantic.dev/usage/models/#basic-model-usage)) specifies the configuration schema for the op.
```

LABEL: true
NOTE: 

---

## Item 39 of 63

**Question**

> How do I configure the LookerComponent to build a PDT in Dagster?

**Passages shown to the model**

````text
[1] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
You can configure the `LookerComponent` to create executable assets for Looker Persistent Derived Tables (PDTs). This allows Dagster to orchestrate the materialization of these tables.

To enable this, add the `pdt_builds` key to your configuration. You must specify the `model_name` and `view_name` for each PDT you wish to build.

You can also specify a `resource_key` if your Looker resource has a custom name (defaults to "looker").

[2] Dagster & Looker (Component)
https://docs.dagster.io/integrations/libraries/looker
The [dagster-looker](/integrations/libraries/looker) library provides a `LookerComponent` which can be used to easily represent Looker dashboards, explores, and Persistent Derived Tables (PDTs) as assets in Dagster.

`LookerComponent` is a [state-backed component](/guides/build/components/state-backed-components), which fetches and caches Looker instance metadata. For information on managing component state, see [Configuring state-backed components](/guides/build/components/state-backed-components/configuring-state-backed-components).

[3] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
```yaml
type: dagster_looker.LookerComponent
attributes:
  looker_resource:
    base_url: "{{ env.LOOKER_BASE_URL }}"
    client_id: "{{ env.LOOKER_CLIENT_ID }}"
    client_secret: "{{ env.LOOKER_CLIENT_SECRET }}"
  resource_key: "looker"
  pdt_builds:
    - model_name: my_model
      view_name: my_pdt_view
      force_rebuild: "true"
    - model_name: sales_model
      view_name: monthly_report_pdt
      workspace: dev

## 6. Customize Looker asset metadata

You can customize the metadata and grouping of Looker assets using the `translation` key:

<CodeExample
  path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/9-customized-component.yaml"
  title="my_project/defs/looker_ingest/defs.yaml"
  language="yaml"
/>

<WideContent maxSize={1100}>
  <CliInvocationExample path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/10-list-defs.txt" />
</WideContent>

### Customize specific data types

You may also specify distinct translation behavior for specific data types. For example, you can add a tag to all dashboards:

<CodeExample

[4] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[5] Using Snowflake with with Dagster I/O managers > Step 2: Create tables in Snowflake > Store a Dagster asset as a table in Snowflake
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
You may already have tables in Snowflake that you want to make available to other Dagster assets. You can define [external assets](/guides/build/assets/external-assets) for these tables. By defining an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for a pre-existing table - perhaps created by an external data ingestion tool - that contains data about iris harvests. To make the data available to other Dagster assets, we need to tell the Snowflake I/O manager how to find the data.

Since we supply the database and the schema in the I/O manager configuration in [Step 1: Configure the Snowflake I/O manager](#step-1-configure-the-snowflake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `FLOWERS.IRIS.IRIS_HARVEST_DATA` table as a Pandas DataFrame and provide it to the downstream asset.

[6] Using Snowflake with Dagster resources
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using Dagster's . A [**resource**](/guides/build/external-resources) allows you to directly run SQL queries against tables within an asset's compute function.

By the end of the tutorial, you will:

- Configure a Snowflake resource
- Use the Snowflake resource to execute a SQL query that creates a table
- Load Snowflake tables in downstream assets
- Add the assets and Snowflake resource to a `Definitions` object

**Prefer to use an I/O manager?** Unlike resources, an [I/O manager](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster. Refer to the [Snowlake I/O manager guide](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers) for more info.

[7] Dagster & Looker (Pythonic) > Materialize Looker PDTs from Dagster
https://docs.dagster.io/integrations/libraries/looker/looker-pythonic
You can use Dagster to orchestrate the materialization of Looker PDTs. To model PDTs as assets, build their asset definitions by passing a list of  to  function.

[8] Using Delta Lake with Dagster > Step 2: Create Delta Lake tables > Make an existing table available in Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
If you already have tables in your Delta Lake, you may want to make them available to other Dagster assets. You can accomplish this by defining [external assets](/guides/build/assets/external-assets) for these tables. By creating an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for an existing table containing iris harvest data. To make the data available to other Dagster assets, we need to tell the Delta Lake I/O manager how to find the data.

Because we already supplied the database and schema in the I/O manager configuration in [Step 1](#step-1-configure-the-delta-lake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `iris/iris_harvest_data` folder as a Pandas DataFrame and provide it to the downstream asset.

[9] Using Snowflake with with Dagster I/O managers
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using a Snowflake I/O manager. An [**I/O manager**](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster.

By the end of the tutorial, you will:

- Configure a Snowflake I/O manager
- Create a table in Snowflake using a Dagster asset
- Make a Snowflake table available in Dagster
- Load Snowflake tables in downstream assets

This guide focuses on storing and loading Pandas DataFrames in Snowflake, but Dagster also supports using PySpark DataFrames with Snowflake. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the Snowflake I/O manager with PySpark DataFrames in the [Snowflake reference](/integrations/libraries/snowflake/reference).

**Prefer to use resources instead?** Unlike an I/O manager, resources allow you to run SQL queries directly against tables within an asset's compute function. For details, see [Using Snowlake with Dagster resources](/integrations/libraries/snowflake/using-snowflake-with-dagster).

[10] Using Delta Lake with Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
This tutorial focuses on how to store and load Dagster [asset definitions](/guides/build/assets/defining-assets) in a Delta Lake.

By the end of the tutorial, you will:

- Configure a Delta Lake I/O manager
- Create a table in Delta Lake using a Dagster asset
- Make a Delta Lake table available in Dagster
- Load Delta tables in downstream assets

While this guide focuses on storing and loading Pandas DataFrames in Delta Lakes, Dagster also supports using PyArrow Tables and Polars DataFrames. Learn more about setting up and using the Delta Lake I/O manager with PyArrow Tables and Polars DataFrames in the [Delta Lake reference](/integrations/libraries/deltalake/reference).
````

**Answer to label**

```text
To configure the LookerComponent to build a PDT in Dagster, you need to add the `pdt_builds` key to your configuration. You must specify the `model_name` and `view_name` for each PDT you wish to build. You can also specify a `resource_key` if your Looker resource has a custom name (defaults to 'looker'). [1]
```

LABEL: true
NOTE: 

---

## Item 40 of 63

**Question**

> How do I get the numeric value of an enum value in DuckDB?

**Passages shown to the model**

```text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[2] Values > API Reference Overview > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[3] Enum Functions
https://duckdb.org/docs/stable/sql/functions/enum
| Name | Description |
|:--|:-------|
| [`enum_code(enum_value)`](#enum_codeenum_value) | Returns the (0-based) numeric value backing the given enum value. |
| [`enum_first(enum)`](#enum_firstenum) | Returns the first value of the input enum type. |
| [`enum_last(enum)`](#enum_lastenum) | Returns the last value of the input enum type. |
| [`enum_range(enum)`](#enum_rangeenum) | Returns all values of the input enum type as an array. |
| [`enum_range_boundary(enum, enum)`](#enum_range_boundaryenum-enum) | Returns the range between the two given enum values as an array. |

[4] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/api
* `value`: A duckdb_value containing an enum

[5] Values > API Reference Overview > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/value
* `value`: A duckdb_value containing an enum

[6] Enum Functions > `enum_code(enum_value)`
https://duckdb.org/docs/stable/sql/functions/enum
| **Description** | Returns the (0-based) numeric value backing the given enum value. |
| **Example** | `enum_code('happy'::mood)` |
| **Result** | `2` |

[7] Complete API > API Reference Overview > Expression Interface > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[8] Values > API Reference Overview > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[9] Complete API > API Reference Overview > Value Interface
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);

[10] Values > API Reference Overview
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);
```

**Answer to label**

```text
The `enum_code` function takes an enum value as input and returns its corresponding numeric value. [6]
```

LABEL: true
NOTE: 

---

## Item 41 of 63

**Question**

> How do I create a prepared statement in DuckDB with a boolean parameter?

**Passages shown to the model**

````text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_boolean` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_boolean(
  duckdb_prepared_statement prepared_statement,
  idx_t param_idx,
  bool val
);

[2] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
```c
duckdb_prepared_statement stmt;
duckdb_result result;
if (duckdb_prepare(con, "INSERT INTO integers VALUES ($1, $2)", &stmt) == DuckDBError) {
    // handle error
}

duckdb_bind_int32(stmt, 1, 42); // the parameter index starts counting at 1!
duckdb_bind_int32(stmt, 2, 43);
// NULL as second parameter means no result set is requested
duckdb_execute_prepared(stmt, NULL);
duckdb_destroy_prepare(&stmt);

// we can also query result sets using prepared statements
if (duckdb_prepare(con, "SELECT * FROM integers WHERE i = ?", &stmt) == DuckDBError) {
    // handle error
}
duckdb_bind_int32(stmt, 1, 42);
duckdb_execute_prepared(stmt, &result);

// do something with result

// clean up
duckdb_destroy_result(&result);
duckdb_destroy_prepare(&stmt);
```

After calling `duckdb_prepare`, the prepared statement parameters can be inspected using `duckdb_nparams` and `duckdb_param_type`. In case the prepare fails, the error can be obtained through `duckdb_prepare_error`.

[3] DuckDB_% Metadata Functions > `duckdb_prepared_statements`
https://duckdb.org/docs/stable/sql/meta/duckdb_table_functions
The `duckdb_prepared_statements()` function provides metadata about the [prepared statements]({% link docs/current/sql/query_syntax/prepared_statements.md %}) that exist in the current DuckDB session.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the prepared statement. | `VARCHAR` |
| `statement` | The SQL statement. | `VARCHAR` |
| `parameter_types` | The expected parameter types for the statement's parameters. Currently returns `UNKNOWN` for all parameters. | `VARCHAR[]` |
| `result_types` | The types of the columns in the table returned by the prepared statement. | `VARCHAR[]` |

[4] Complete API > API Reference Overview > Bind Values to Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_value(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_value val);
duckdb_state duckdb_bind_parameter_index(duckdb_prepared_statement prepared_statement, idx_t *param_idx_out, const char *name);
duckdb_state duckdb_bind_boolean(duckdb_prepared_statement prepared_statement, idx_t param_idx, bool val);
duckdb_state duckdb_bind_int8(duckdb_prepared_statement prepared_statement, idx_t param_idx, int8_t val);
duckdb_state duckdb_bind_int16(duckdb_prepared_statement prepared_statement, idx_t param_idx, int16_t val);
duckdb_state duckdb_bind_int32(duckdb_prepared_statement prepared_statement, idx_t param_idx, int32_t val);
duckdb_state duckdb_bind_int64(duckdb_prepared_statement prepared_statement, idx_t param_idx, int64_t val);
duckdb_state duckdb_bind_hugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_hugeint val);
duckdb_state duckdb_bind_uhugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_uhugeint val);
duckdb_state duckdb_bind_decimal(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_decimal val);

[5] Complete API > API Reference Overview > Expression Interface > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/api
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[6] Prepared Statements > API Reference Overview > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/prepared
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[7] Complete API > API Reference Overview > Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[8] Prepared Statements > API Reference Overview
https://duckdb.org/docs/stable/clients/c/prepared
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[9] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
It is not required that the `duckdb_bind` family of functions matches the prepared statement parameter type exactly. The values will be auto-cast to the required value as required. For example, calling `duckdb_bind_int8` on a parameter type of `DUCKDB_TYPE_INTEGER` will work as expected.

> Warning Do **not** use prepared statements to insert large amounts of data into DuckDB. Instead it is recommended to use the [Appender]({% link docs/current/clients/c/appender.md %}).

[10] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_parameter_index` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_parameter_index(
  duckdb_prepared_statement prepared_statement,
  idx_t *param_idx_out,
  const char *name
);
````

**Answer to label**

```text
To create a prepared statement in DuckDB with a boolean parameter, you use the `duckdb_bind_boolean` function. This function takes a prepared statement, the parameter index, and the boolean value as arguments. The parameter index starts counting at 1. [1][4]
```

LABEL: true
NOTE: 

---

## Item 42 of 63

**Question**

> How do I configure dbt-oracle to handle long-running Python jobs?

**Passages shown to the model**

````text
[1] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Python model configurations
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
| Configuration | Datatype | Examples                                                                                      |
|--|--------|-----------------------------------------------------------------------------------------------|
| Materialization | String | `dbt.config(materialized="incremental")` or `dbt.config(materialized="table")`                |
| Service | String | `dbt.config(service="HIGH")` or `dbt.config(service="MEDIUM")` or `dbt.config(service="LOW")` |
| Async Mode | Boolean    | `dbt.config(async_flag=True)`  
| Timeout in seconds only to be used with **_async_** mode (`min: 1800` and `max: 43200`) | Integer    | `dbt.config(timeout=1800)`  |
| Conda environment | String | `dbt.config(conda_env_name="dbt_py_env")` |

In async mode, dbt-oracle will schedule a Python job, poll the job's status, and wait for it to complete.
Without async mode, dbt-oracle will immediately invoke the Python job in a blocking manner.

Note
Use `dbt.config(async_flag=True)` for long-running Python jobs.

[2] Connect Oracle to dbt Core > Python models using Oracle Autonomous Database (ADB-S) > Use Custom Conda environment
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
1. As ADMIN user, create a conda environment using [OML4PY Conda Notebook](https://docs.oracle.com/en/database/oracle/machine-learning/oml4py/1/mlpug/administrative-task-create-and-conda-environments.html):

```bash
conda create -n dbt_py_env -c conda-forge --override-channels --strict-channel-priority python=3.12.1 nltk gensim
```

2. Save this environment using the following command from the OML4PY Conda Notebook:

```bash
conda upload --overwrite dbt_py_env -t application OML4PY
```

3. Use the environment in dbt Python models:

```python
# Import custom packages from Conda environments
import nltk
import gensim

def model(dbt, session):
    dbt.config(materialized="table")
    dbt.config(conda_env_name="dbt_py_env")  # Refer the conda environment
    dbt.config(async_flag=True) # Use async mode for long running Python jobs
    dbt.config(timeout=900)
    # oml.core.DataFrame referencing a dbt-sql model
    promotion_cost = dbt.ref("direct_sales_channel_promo_cost")
    return promotion_cost
```

[3] Connect Oracle to dbt Core > Configure the Python driver mode
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
[python-oracledb](https://oracle.github.io/python-oracledb/) makes it optional to install the Oracle Client libraries.
This driver supports 2 modes

1. **Thin mode (preferred)**: Python process directly connects to the Oracle database. This mode does not need the Oracle Client libraries
2. **Thick mode**: Python process links with the Oracle Client libraries. Some advanced Oracle database functionalities (for example: Advanced Queuing, LDAP connections, Scrollable cursors) are currently available via Oracle Client libraries

You can configure the driver mode using the environment variable `ORA_PYTHON_DRIVER_TYPE`. Use the **thin** mode as it vastly simplifies installation.

| Driver Mode            | Oracle Client libraries required? | Configuration |
|------------------------|-----------------------------------| ------------- |
| Thin                   | No                                | `ORA_PYTHON_DRIVER_TYPE=thin`|
| Thick                  | Yes                               | `ORA_PYTHON_DRIVER_TYPE=thick` |

The default value of `ORA_PYTHON_DRIVER_TYPE` is `thin`

```bash
  export ORA_PYTHON_DRIVER_TYPE=thin # default
  ```

[4] dbt support > dbt Enterprise accounts
https://docs.getdbt.com/docs/dbt-support
Types of questions you should ask your Account team:
- How should we think about setting up our dbt projects, environments, and jobs based on our company structure and needs?
- I want to expand my account! How do I add more people and train them?
- Here is our data road map for the next year - can we talk through how dbt fits into it and what features we may not be utilizing that can help us achieve our goals?
- It is time for our contract renewal, what options do I have?

[5] Connect Oracle to dbt Core > Configure wallet for Oracle Autonomous Database (ADB-S) in Cloud
https://docs.getdbt.com/docs/local/connect-data-platform/oracle-setup
dbt can connect to Oracle Autonomous Database (ADB-S) in Oracle Cloud using either TLS (Transport Layer Security) or mutual TLS (mTLS). TLS and mTLS provide enhanced security for authentication and encryption.
A database username and password is still required for dbt connections which can be configured as explained in the next section [Connecting to Oracle Database](#connecting-to-oracle-database).

With TLS, dbt can connect to Oracle ADB without using a wallet. Both Thin and Thick modes of the python-oracledb driver support TLS.

In Thick mode, dbt can connect through TLS only when using Oracle Client library versions 19.14 (or later) or 21.5 (or later).

Refer to Oracle documentation to [connect to an ADB instance using TLS authentication](https://docs.oracle.com/en/cloud/paas/autonomous-database/adbsa/connecting-nodejs-tls.html#GUID-B3809B88-D2FB-4E08-8F9B-65A550F93A07) and the blog post [Easy wallet-less connections to Oracle Autonomous Databases in Python](https://blogs.oracle.com/opal/post/easy-way-to-connect-python-applications-to-oracle-autonomous-databases) to enable TLS for your Oracle ADB instance.

[6] Lambda run launcher
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
In this example, we'll explore how to run Dagster jobs on [AWS Lambda functions](https://aws.amazon.com/pm/lambda/) instead of spinning up new ECS tasks or containers. This approach is useful for lightweight, configuration-driven jobs that benefit from Lambda's instant startup time.

| Factor           | Lambda                            | ECS/Kubernetes                   |
| ---------------- | --------------------------------- | -------------------------------- |
| **Startup time** | Sub-second                        | 30-60 seconds                    |
| **Max runtime**  | 15 minutes                        | Unlimited                        |
| **Dependencies** | Pre-packaged in Lambda            | Full Python environment          |
| **Concurrency**  | Thousands of parallel invocations | Limited by cluster capacity      |
| **Best for**     | API calls, webhooks, quick tasks  | Heavy compute, long-running jobs |

[7] Lambda run launcher > Solution 2: Multi-agent architecture > ECS agent jobs
https://docs.dagster.io/examples/best-practices/lambda-run-launcher
ECS (or Kubernetes) is better suited for jobs that need:

- **Python dependencies**: pandas, scikit-learn, pytorch, spark
- **Long runtimes**: Jobs exceeding Lambda's 15-minute limit
- **Large memory**: Processing datasets larger than Lambda's 10GB limit
- **Custom environments**: Specific Python versions or system packages

These jobs trade slower startup time for full Python environment flexibility.

[8] Quickstart for dbt and Snowflake > Introduction > Related content
https://docs.getdbt.com/guides/snowflake-qs
- Learn more with [dbt Learn courses](https://learn.getdbt.com)
- [How we configure Snowflake](https://blog.getdbt.com/how-we-configure-snowflake/)
- [CI jobs](/docs/deploy/continuous-integration)
- [Deploy jobs](/docs/deploy/deploy-jobs)
- [Job notifications](/docs/deploy/job-notifications)
- [Source freshness](/docs/deploy/source-freshness)

[9] dbt support > dbt platform support > Support plans and resources
https://docs.getdbt.com/docs/dbt-support
Types of dbt cloud-based platform related questions our Support team can assist you with, regardless of your  plan:
How do I...
    - set up a  project?
    - set up a private package in dbt?
    - configure custom branches on git repos?
    - link dbt to a new GitHub account?
Help! I can't...
    - log in.
    - access logs.
    - update user groups.
I need help understanding...
    - why this run failed.
    - why I am getting this error message in ?
    - why my CI jobs are not kicking off as expected.

<!--
- **Enterprise plans** 
  - Have [priority access](#severity-level-for-enterprise-support)
  - Options for custom support coverage hours
  - Receive implementation assistance
  - Dedicated account management
  - Security review by dbt Labs depending on price point
- **Developer and Starter plans**
  - 24x5 support
  - No service level agreement included. If you are interested in adding one, [contact Sales](https://www.getdbt.com/pricing/) to ask about our Enterprise plan.
-->

[10] Customizing CI/CD with custom pipelines > Run a dbt job on merge > 4. Update your project to include the new API call
https://docs.getdbt.com/guides/custom-cicd-pipelines
```yaml
name: Run dbt Job

trigger: [ main ] # runs on pushes to main

variables:
  DBT_URL:                 https://cloud.getdbt.com # no trailing backslash, adjust this accordingly for single-tenant deployments
  DBT_JOB_CAUSE:           'Azure Pipeline CI Job' # provide a descriptive job cause here for easier debugging down the road
  DBT_ACCOUNT_ID:          00000 # enter your account id
  DBT_PROJECT_ID:          00000 # enter your project id
  DBT_PR_JOB_ID:           00000 # enter your job id

steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '3.7'
    displayName: 'Use Python 3.7'

  - script: |
      python -m pip install requests
    displayName: 'Install python dependencies'

  - script: |
      python -u ./python/run_and_monitor_dbt_job.py
    displayName: 'Run dbt job '
    env:
      DBT_API_KEY: $(DBT_API_KEY) # Set these values as secrets in the Azure pipelines Web UI
```
````

**Answer to label**

```text
To configure dbt-oracle to handle long-running Python jobs, you need to set the `async_flag` to `True` [2]. This will allow dbt-oracle to schedule a Python job, poll the job's status, and wait for it to complete without blocking the main process [1]. Additionally, you can set a timeout for the job using the `timeout` parameter [2].
```

LABEL: false
NOTE: 

---

## Item 43 of 63

**Question**

> How do I read a CSV file with shift_jis encoding in DuckDB?

**Passages shown to the model**

````text
[1] Encodings Extension > Usage
https://duckdb.org/docs/stable/core_extensions/encodings
Refer to the `encoding` while reading from files.

To read a `.csv` file with `shift_jis` encoding:

```sql
FROM read_csv('my_shift_jis.csv', encoding = 'shift_jis');
```

To read a `.csv` file with `windows-1251-2000` encoding:

```sql
FROM read_csv('my_windows_1251_2000.csv', encoding = 'windows-1251-2000');
```

To read a `.csv` file with `windows-1252-2000` encoding:

```sql
FROM read_csv('my_windows_1252_2000.csv', encoding = 'windows-1252-2000');
```

To read a `.csv` file with `EUC_CN` encoding:

```sql
FROM read_csv('my_euc_cn.csv', encoding = 'EUC_CN');
```

[2] CSV Import > Parameters
https://duckdb.org/docs/stable/data/csv/overview
| `escape` | String used to escape the `quote` character within quoted values. | `VARCHAR` | `"` |
| `encoding` | Encoding used by the CSV file. Options are `utf-8`, `utf-16`, `latin-1`. Not available in the `COPY` statement (which always uses `utf-8`). | `VARCHAR` | `utf-8` |
| `filename` | Add path of the containing file to each row, as a string column named `filename`. Relative or absolute paths are returned depending on the path or glob pattern provided to `read_csv`, not just filenames. Since DuckDB v1.3.0, the `filename` column is added automatically as a virtual column and this option is only kept for compatibility reasons. | `BOOL` | `false` |
| `files_to_sniff` | Number of files used by the [CSV sniffer]({% link docs/current/data/csv/auto_detection.md %}) to detect the schema when reading multiple files. Set to `-1` to sniff all files. | `BIGINT` | `10` |
| `force_not_null` | Do not match values in the specified columns against the `NULL` string. In the default case where the `NULL` string is empty, this means that empty values are read as zero-length strings instead of `NULL`s. | `VARCHAR[]` | `[]` |

[3] Data Ingestion > CSV Files
https://duckdb.org/docs/stable/clients/python/data_ingestion
CSV files can be read using the `read_csv` function, called either from within Python or directly from within SQL. By default, the `read_csv` function attempts to auto-detect the CSV settings by sampling from the provided file.

Read from a file using fully auto-detected settings:

```python
duckdb.read_csv("example.csv")
```

Read multiple CSV files from a folder:

```python
duckdb.read_csv("folder/*.csv")
```

Specify options on how the CSV is formatted internally:

```python
duckdb.read_csv("example.csv", header = False, sep = ",")
```

Override types of the first two columns:

```python
duckdb.read_csv("example.csv", dtype = ["int", "varchar"])
```

Directly read a CSV file from within SQL:

```python
duckdb.sql("SELECT * FROM 'example.csv'")
```

Call `read_csv` from within SQL:

```python
duckdb.sql("SELECT * FROM read_csv('example.csv')")
```

See the [CSV Import]({% link docs/current/data/csv/overview.md %}) page for more information.

[4] Securing DuckDB > Settings to Limit DuckDB's Capabilities > Restricting File Access
https://duckdb.org/docs/stable/operations_manual/securing_duckdb/overview
DuckDB can list directories and read arbitrary files via its CSV parser’s [`read_csv` function]({% link docs/current/data/csv/overview.md %}) or read text via the [`read_text` function]({% link docs/current/sql/functions/text.md %}#read_textsource).
This makes it possible to read from the local file system, for example:

```sql
SELECT *
FROM read_csv('/etc/passwd', sep = ':');
```

[5] Relational API > Relation Creation > `read_csv` > Example
https://duckdb.org/docs/stable/clients/python/relational_api
```python
import csv
import duckdb

duckdb_conn = duckdb.connect()

with open('code_example.csv', 'w', newline='') as csvfile:
    fieldnames = ['id', 'text']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow({'id': '1', 'text': 'a'})

rel = duckdb_conn.read_csv("code_example.csv")

rel.show()
```

[6] Reading Faulty CSV Files > Structural Errors
https://duckdb.org/docs/stable/data/csv/reading_faulty_csv_files
* `INVALID ENCODING`: DuckDB supports UTF-8 strings, UTF-16 and Latin-1 encodings. Lines containing other characters will produce an error. For example, the line `pedro\xff\xff, 01-01-1992` would be problematic.

[7] Relational API > Relation Creation > `read_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
read_csv(self: _duckdb.DuckDBPyConnection, path_or_buffer: object, **kwargs) -> _duckdb.DuckDBPyRelation
```

[8] Core Extensions > List of Core Extensions
https://duckdb.org/docs/stable/core_extensions/overview
| [encodings]({% link docs/current/core_extensions/encodings.md %})         | Read CSVs in 1000+ encodings                    | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [excel]({% link docs/current/core_extensions/excel.md %})                 | Excel (`.xlsx`) read/write                      | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [fts]({% link docs/current/core_extensions/full_text_search.md %})        | Full-text search                                | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [httpfs]({% link docs/current/core_extensions/httpfs/overview.md %})      | HTTP(S) and S3 - file read/write operations     | DuckDB&nbsp;team | {% include tooltip.html label="Primary" id="support_tier_primary_extension" %}     | http, https, s3         |

[9] Python API > Data Input
https://duckdb.org/docs/stable/clients/python/overview
DuckDB can ingest data from a wide variety of formats – both on-disk and in-memory. See the [data ingestion page]({% link docs/current/clients/python/data_ingestion.md %}) for more information.

```python
import duckdb

duckdb.read_csv("example.csv")                # read a CSV file into a Relation
duckdb.read_parquet("example.parquet")        # read a Parquet file into a Relation
duckdb.read_json("example.json")              # read a JSON file into a Relation

duckdb.sql("SELECT * FROM 'example.csv'")     # directly query a CSV file
duckdb.sql("SELECT * FROM 'example.parquet'") # directly query a Parquet file
duckdb.sql("SELECT * FROM 'example.json'")    # directly query a JSON file
```

[10] CSV Import > CSV Loading
https://duckdb.org/docs/stable/data/csv/overview
CSV loading, i.e., importing CSV files to the database, is a very common, and yet surprisingly tricky, task. While CSVs seem simple on the surface, there are a lot of inconsistencies found within CSV files that can make loading them a challenge. CSV files come in many different varieties, are often corrupt, and do not have a schema. The CSV reader needs to cope with all of these different situations.

The DuckDB CSV reader can automatically infer which configuration flags to use by analyzing the CSV file using the [CSV sniffer]({% post_url 2023-10-27-csv-sniffer %}). This will work correctly in most situations, and should be the first option attempted. In rare situations where the CSV reader cannot figure out the correct configuration it is possible to manually configure the CSV reader to correctly parse the CSV file. See the [auto detection page]({% link docs/current/data/csv/auto_detection.md %}) for more information.
````

**Answer to label**

```text
To read a `.csv` file with `shift_jis` encoding in DuckDB, use the `encoding` parameter in the `read_csv` function. The SQL command would look like this: `FROM read_csv('my_shift_jis.csv', encoding = 'shift_jis');` [1].
```

LABEL: true
NOTE: 

---

## Item 44 of 63

**Question**

> How can I specify a configuration schema for an op in Dagster?

**Passages shown to the model**

```text
[1] Ops > Defining an op > Op configuration
https://docs.dagster.io/guides/build/ops
Ops in Dagster can specify a config schema which makes them configurable and parameterizable at execution time. The configuration system is explained in detail in the [Config schema documentation](/guides/operate/configuration/run-configuration).

Op functions can specify an annotated `config` parameter for the op's configuration. The config class, which subclasses  (which wraps [`pydantic.BaseModel`](https://docs.pydantic.dev/usage/models/#basic-model-usage)) specifies the configuration schema for the op. Op configuration can be used to specify op behavior at runtime, making ops more flexible and reusable.

For example, we can define an op where the API endpoint it queries is defined through its configuration:

[2] Run configuration
https://docs.dagster.io/guides/operate/configuration/run-configuration
When you launch a job that materializes, executes, or instantiates a configurable entity, such as an asset, op, or resource, you can provide _run configuration_ for that entity. Within the function that defines the entity, you can access the passed-in configuration through the `config` parameter. Typically, the provided run configuration values correspond to a _configuration schema_ attached to the asset, op, or resource definition. Dagster validates the run configuration against the schema and proceeds only if validation is successful.

A common use of configuration is for a [schedule](/guides/automate/schedules) or [sensor](/guides/automate/sensors) to provide configuration to the job run it is launching. For example, a daily schedule might provide the day it's running on to one of the assets as a config value, and that asset might use that config value to decide what day's data to read.

The code examples in this guide conform to the project structure generated by the [`create-dagster project` CLI command](/api/clis/create-dagster#create-dagster-project). For more information, see [Creating Dagster projects](/guides/build/projects/creating-projects).

[3] dagster-duckdb integration reference > DuckDB I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may want to have different assets stored in different DuckDB schemas. The DuckDB I/O manager allows you to specify the schema in several ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, as we did in [Step 1: Configure the DuckDB I/O manager](/integrations/libraries/motherduck/using-duckdb-with-dagster#step-1-configure-the-duckdb-io-manager) of the [Using Dagster with DuckDB tutorial](/integrations/libraries/motherduck/using-duckdb-with-dagster).

If you want to store assets in different schemas, you can specify the schema as metadata:

You can also specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[4] dagster-snowflake integration reference > Using the Snowflake I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/snowflake/reference
If you want to have different assets stored in different Snowflake schemas, the Snowflake I/O manager allows you to specify the schema in a few ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, like we did in [Step 1](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers#step-1-configure-the-snowflake-io-manager) of the [Snowflake I/O manager tutorial](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers).

To store assets in different schemas, specify the schema as metadata:

You can also specify the schema as part of the asset's asset key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[5] dagster-deltalake integration reference > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/deltalake/reference
You may want to have different assets stored in different Delta Lake schemas. The Delta Lake I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager, as we did in [Step 1](/integrations/libraries/deltalake/using-deltalake-with-dagster#step-1-configure-the-delta-lake-io-manager) of the [Using Dagster with Delta Lake tutorial](/integrations/libraries/deltalake/using-deltalake-with-dagster).

If you want to store assets in different schemas, you can specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The two options for specifying schema are mutually exclusive. If you provide `schema` configuration to the I/O manager, you cannot also provide it via the asset key and vice versa. If no `schema` is provided, either from configuration or asset keys, the default schema `public` will be used.

[6] Usage > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/iceberg/usage
You may want to have different assets stored in different Iceberg schemas. The Iceberg I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager.

If you want to store assets in different schemas, you can specify the schema as part of the asset key:

In this example, the `iris_dataset` asset will be stored in the `iris` schema, and the `daffodil_dataset` asset will be found in the `daffodil` schema.

Specifying a schema
The two options for specifying schema are mutually exclusive. If you provide
`schema` configuration to the I/O manager, you cannot also provide
it via the asset key, and vice versa. If no `schema` is provided,
either from configuration or asset keys, the default `public` schema
will be used.

[7] Executing jobs > Executing job subsets > Op selection syntax
https://docs.dagster.io/guides/build/jobs/job-execution
To specify op selection, Dagster supports a simple query syntax.

It works as follows:

- A query includes a list of clauses.
- A clause can be an op name, in which case that op is selected.
- A clause can be an op name preceded by `*`, in which case that op and all of its ancestors (upstream dependencies) are selected.
- A clause can be an op name followed by `*`, in which case that op and all of its descendants (downstream dependencies) are selected.
- A clause can be an op name followed by any number of `+`s, in which case that op and descendants up to that many hops away are selected.
- A clause can be an op name preceded by any number of `+`s, in which case that op and ancestors up to that many hops away are selected.

Let's take a look at some examples:

[8] Defining a custom I/O manager > Writing a per-input I/O manager
https://docs.dagster.io/guides/build/io-managers/defining-a-custom-io-manager
In some cases you may find that you need to load an input in a way other than the `load_input` function of the corresponding output's I/O manager. For example, let's say Team A has an op that returns an output as a Pandas DataFrame and specifies an I/O manager that knows how to store and load Pandas DataFrames. Your team is interested in using this output for a new op, but you are required to use PySpark to analyze the data. Unfortunately, you don't have permission to modify Team A's I/O manager to support this case. Instead, you can specify an input manager on your op that will override some of the behavior of Team A's I/O manager.

Since the method for loading an input is directly affected by the way the corresponding output was stored, we recommend defining your input managers as subclasses of existing I/O managers and just updating the `load_input` method. In this example, we load an input as a NumPy array rather than a Pandas DataFrame by writing the following:

[9] Ops
https://docs.dagster.io/guides/build/ops
- **Configuration**: Operations in a data pipeline are often parameterized by both upstream data (e.g. a stream of database records) and configuration parameters independent of upstream data (e.g. a "chunk size" of incoming records to operate on). Define configuration parameters by providing an associated [config schema](/guides/operate/configuration/run-configuration) to the op.

- **Event streams**: Ops emit a stream of [events](/guides/build/ops/op-events) during execution. Certain events are emitted by default - such as indicating the start of an op's execution - but op authors are additionally given access to an event API.

This can be used to report data asset creation or modification (), the result of a data quality check (), or other arbitrary information. Event streams can be visualized in [the Dagster UI](/guides/operate/webserver#dagster-ui-reference). This rich log of execution facilitates debugging, inspection, and real-time monitoring of running jobs.

[10] Dagster OSS deployment architecture > Deployment configuration
https://docs.dagster.io/deployment/oss/oss-deployment-architecture
| [Dagster instance](/deployment/oss/oss-instance-configuration) | `dagster.yaml`   | The Dagster instance is responsible for managing all deployment-wide components, such as the database. You can specify the configuration for instance-level components in `dagster.yaml`.                                                                                                                                                                   |
| [Workspace](/guides/build/projects/workspaces/workspace-yaml)  | `workspace.yaml` | Workspace files define how to access and load your code. You can define workspace configuration using `workspace.yaml`.                                                                                                                                                                                                                                     |
```

**Answer to label**

```text
Operations in a data pipeline are often parameterized by both upstream data and configuration parameters independent of upstream data. Define configuration parameters by providing an associated config schema to the op [9].
```

LABEL: true
NOTE: 

---

## Item 45 of 63

**Question**

> How do I include a single quote in a string literal in duckdb?

**Passages shown to the model**

````text
[1] Literal Types > String Literals > Escape String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
To escape a single quote (apostrophe) character in a string literal, use `''`. For example, `SELECT '''' AS s` returns `'`.

To enable some common escape sequences, such as `\n` for the newline character, prefix a string literal with `e` (or `E`).

```sql
SELECT e'Hello\nworld' AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

The following backslash escape sequences are supported:

| Escape sequence | Name | ASCII code |
|:--|:--|--:|
| `\b` | backspace | 8 |
| `\f` | form feed | 12 |
| `\n` | newline | 10 |
| `\r` | carriage return |  13 |
| `\t` | tab | 9 |

[2] About cross-database macros > Cross-database macros > SQL expressions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
A SQL expression may take forms like the following:
- function
- column name
- date literal
- string literal
- &lt;other data type&gt; literal (number, etc)
- `NULL`

Example:
Suppose there is an `orders` table with a column named `order_date`. The following shows 3 different types of expressions:

```sql
select
    date_trunc(month, order_date) as expression_function,
    order_date as expression_column_name,
    '2016-03-09' as expression_date_literal,
    'Pennsylvania' as expression_string_literal,
    3 as expression_number_literal,
    NULL as expression_null,
from orders
```

Note that the string literal example includes single quotes. (Note: the string literal character may vary per database. For this example, we suppose a single quote.) To refer to a SQL string literal in Jinja, surrounding double quotes are required.

So within Jinja, the string values would be:
- `"date_trunc(month, order_date)"`
- `"order_date"`
- `"'2016-03-09'"`
- `"'Pennsylvania'"`
- `"NULL"`

[3] About cross-database macros > Cross-database macros > String literal functions
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
### escape_single_quotes
__Args__:

* `value`: Jinja string literal value

This macro adds escape characters for any single quotes within the provided string literal. Note: if given a column, it will only operate on the column _name_, not the values within the column.

To escape quotes for column values, consider a macro like [replace](#replace) or a regular expression replace.

**Usage**:

```sql
{{ dbt.escape_single_quotes("they're") }}
{{ dbt.escape_single_quotes("ain't ain't a word") }}
```

**Sample Output (PostgreSQL)**:

```sql
they''re
ain''t ain''t a word
```

### string_literal
__Args__:

* `value`: Jinja string value

This macro converts a Jinja string into a SQL string literal.

To cast column values to a string, consider a macro like [safe_cast](#safe_cast) or an ordinary cast.

**Usage**:

```sql
select {{ dbt.string_literal("Pennsylvania") }}
```

**Sample Output (PostgreSQL)**:

```sql
select 'Pennsylvania'
```

[4] Instance configuration > Configuration reference
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| Auto-materialize       | `auto_materialize`       | Controls how assets are auto-materialized.                                                                                                      |
| Backfills              | `backfills`              | Controls how backfills are processed.                                                                                                           |

Environment variables in YAML configuration are supported by using an `env:` key instead of a literal string value. Sample configurations in this reference include examples using environment variables.

[5] Execution Format > Vector Format > Constant Vectors
https://duckdb.org/docs/stable/internals/vector
Constant vectors are physically stored as a single constant value.

Constant vectors are useful when data elements are repeated – for example, when representing the result of a constant expression in a function call, the constant vector allows us to only store the value once.

```sql
SELECT lst || 'duckdb'
FROM range(1000) tbl(lst);
```

Since `duckdb` is a string literal, the value of the literal is the same for every row. In a flat vector, we would have to duplicate the literal 'duckdb' once for every row. The constant vector allows us to only store the literal once.

Constant vectors are also emitted by the storage when decompressing from constant compression.

[6] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
DuckDB supports dollar-quoted string literals, which are surrounded by double-dollar symbols (`$$`):

```sql
SELECT $$Hello
world$$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

```text
┌──────────────┐
│     msg      │
│   varchar    │
├──────────────┤
│ Hello\nworld │
└──────────────┘
```

```sql
SELECT $$The price is $9.95$$ AS msg;
```

|        msg         |
|--------------------|
| The price is $9.95 |

Even more, you can insert alphanumeric tags in the double-dollar symbols to allow for the use of regular double-dollar symbols *within* the string literal:

```sql
SELECT $tag$ this string can contain newlines,
'single quotes',
"double quotes",
and $$dollar quotes$$ $tag$ AS msg;
```

<!-- This output intentionally uses the duckbox formatter -->

[7] Literal Types > String Literals > Dollar-Quoted String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
```text
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                              msg                                               │
│                                            varchar                                             │
├────────────────────────────────────────────────────────────────────────────────────────────────┤
│  this string can contain newlines,\n'single quotes',\n"double quotes",\nand $$dollar quotes$$  │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

[Implicit concatenation](#implicit-string-literal-concatenation) only works for single-quoted string literals, not with dollar-quoted ones.

[8] Expression API > Constant Expression
https://duckdb.org/docs/stable/clients/python/expression
This expression contains a single value.

```python
import duckdb
import pandas as pd

df = pd.DataFrame({
    'a': [1, 2, 3, 4],
    'b': [True, None, False, True],
    'c': [42, 21, 13, 14]
})

const = duckdb.ConstantExpression('hello')
duckdb.df(df).select(const).show()
```

```text
┌─────────┐
│ 'hello' │
│ varchar │
├─────────┤
│ hello   │
│ hello   │
│ hello   │
│ hello   │
└─────────┘
```

[9] About cross-database macros > Cross-database macros > All functions (alphabetical)
https://docs.getdbt.com/reference/dbt-jinja-functions/cross-database-macros
[**String functions**](#string-functions)
- [concat](#concat)
- [hash](#hash)
- [length](#length)
- [position](#position)
- [replace](#replace)
- [right](#right)
- [split_part](#split_part)

[**String literal functions**](#string-literal-functions)
- [escape_single_quotes](#escape_single_quotes)
- [string_literal](#string_literal)

[**Aggregate and window functions**](#aggregate-and-window-functions)
- [any_value](#any_value)
- [bool_or](#bool_or)
- [listagg](#listagg)

[**Cast functions**](#cast-functions)
- [cast](#cast)
- [cast_bool_to_text](#cast_bool_to_text)
- [safe_cast](#safe_cast)

[**Comparison functions**](#comparison-functions)
- [equals](#equals)

[**Date and time functions**](#date-and-time-functions)
- [date](#date)
- [dateadd](#dateadd)
- [datediff](#datediff)
- [date_trunc](#date_trunc)
- [last_day](#last_day)

[10] Literal Types > String Literals
https://duckdb.org/docs/stable/sql/data_types/literal_types
String literals are delimited using single quotes (`'`, apostrophe) and result in `STRING_LITERAL` values.
Note that double quotes (`"`) cannot be used as string delimiter character: instead, double quotes are used to delimit [quoted identifiers]({% link docs/current/sql/dialect/keywords_and_identifiers.md %}#identifiers).
````

**Answer to label**

```text
To include a single quote in a string literal in DuckDB, use `''`. For example, `SELECT '''' AS s` returns `''`.
```

LABEL: false
NOTE: 

---

## Item 46 of 63

**Question**

> How do I set the profiling output to a specific file in DuckDB?

**Passages shown to the model**

````text
[1] Pragmas > Profiling > Profiling Output
https://duckdb.org/docs/stable/configuration/pragmas
By default, DuckDB prints profiling information to the standard output.
However, if you prefer to write the profiling information to a file, you can use `PRAGMA` `profiling_output` to specify a filepath.

> Warning The file contents will be overwritten for every newly issued query.
> Hence, the file will only contain the profiling information of the last run query:

```sql
SET profiling_output = '/path/to/file.json';
SET profile_output = '/path/to/file.json';
```

[2] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
| [`profiling_output`]({% link docs/current/configuration/pragmas.md %}#profiling_output)                                                                                            | Set a profiling output file                     | Console                                                  | A filepath                                                                                                                                                         |
| [`profiling_mode`]({% link docs/current/configuration/pragmas.md %}#profiling_mode)                                                                                                | Toggle additional optimizer and planner metrics | `standard`                                               | `standard`, `detailed`, `all`                                                                                                                                       |

[3] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/rust/profiling
Profiling must be enabled on a connection before metrics are collected. Enable it with the [`enable_profiling` and `profiling_mode` PRAGMAs]({% link docs/current/dev/profiling.md %}), run a query, then read the result with `get_profiling_info()`:

```rust
use duckdb::Connection;

let conn = Connection::open_in_memory()?;

// Do not print profiling output to stdout after each query (the default when profiling is enabled).
conn.execute("PRAGMA enable_profiling = 'no_output'", [])?;
// Collect a comprehensive set of metrics for each operator; 'detailed' is also available.
conn.execute("PRAGMA profiling_mode = 'standard'", [])?;

conn.execute("SELECT 42", [])?;

let info = conn.get_profiling_info().expect("profiling should be enabled");
println!("rows returned: {}", info.metrics["ROWS_RETURNED"]);
```

[4] Profiling > Query Graphs
https://duckdb.org/docs/stable/dev/profiling
It is also possible to render the profiling output as a query graph.
The query graph visually represents the query plan, showing the operators and their relationships.
The query plan must be output in the `json` format and stored in a file.
After writing a profiling output to its designated file, the Python script can render it as a query graph.
The script requires the `duckdb` Python module to be installed.
It generates an HTML file and opens it in your web browser.

```batch
python -m duckdb.query_graph /path/to/file.json
```

[5] Metrics > Examples
https://duckdb.org/docs/stable/dev/metrics
The following examples demonstrate how to enable custom profiling and set the output format to `json`.
In the first example, we enable profiling and set the output to a file.
We only enable `EXTRA_INFO`, `OPERATOR_CARDINALITY`, and `OPERATOR_TIMING`.

```sql
CREATE TABLE students (name VARCHAR, sid INTEGER);
CREATE TABLE exams (eid INTEGER, subject VARCHAR, sid INTEGER);
INSERT INTO students VALUES ('Mark', 1), ('Joe', 2), ('Matthew', 3);
INSERT INTO exams VALUES (10, 'Physics', 1), (20, 'Chemistry', 2), (30, 'Literature', 3);

PRAGMA enable_profiling = 'json';
PRAGMA profiling_output = '/path/to/file.json';

PRAGMA configure_profiling = '{"CPU_TIME": "false", "EXTRA_INFO": "true", "OPERATOR_CARDINALITY": "true", "OPERATOR_TIMING": "true"}';

SELECT name
FROM students
JOIN exams USING (sid)
WHERE name LIKE 'Ma%';
```

The file's content after executing the query:

[6] Configuration > Configuration Reference > Local Configuration Options
https://duckdb.org/docs/stable/configuration/overview
| `profile_output`, `profiling_output` | The file to which profile output should be saved, or empty to print to the terminal                    | `VARCHAR` |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

[7] Profiling > Pragmas
https://duckdb.org/docs/stable/dev/profiling
DuckDB supports several pragmas for turning profiling on and off and controlling the level of detail in the profiling output.

The following pragmas are available and can be set using either `PRAGMA` or `SET`.
They can also be reset using `RESET`, followed by the setting name.
For more information, see the [“Profiling”]({% link docs/current/configuration/pragmas.md %}#profiling) section of the pragmas page.

[8] Profile and Monitor > Profiling
https://duckdb.org/docs/stable/clients/java/profiling
Cast a connection to `DuckDBConnection` and call `getProfilingInformation(ProfilerPrintFormat)` to retrieve profiling output for the most recent query on that connection, after enabling profiling with `PRAGMA enable_profiling`. The `ProfilerPrintFormat` enum selects the output format: `DEFAULT`, `TEXT`, `QUERY_TREE`, `QUERY_TREE_OPTIMIZER`, `NO_OUTPUT`, `JSON`, `HTML`, `GRAPHVIZ`, `YAML`, and `MERMAID`.

```java
try (DuckDBConnection conn = (DuckDBConnection) DriverManager.getConnection("jdbc:duckdb:");
     Statement stmt = conn.createStatement()) {
    stmt.execute("PRAGMA enable_profiling = 'json'");
    stmt.executeQuery("SELECT count(*) FROM range(1000)").close();
    String profile = conn.getProfilingInformation(ProfilerPrintFormat.JSON);
    System.out.println(profile);
}
```

[9] Pragmas > Profiling > Profiling Format
https://duckdb.org/docs/stable/configuration/pragmas
Database drivers and other applications can also access profiling information through API calls, in which case users can disable any other output.
Even though the parameter reads `no_output`, it is essential to note that this **only** affects printing to the configurable output.
When accessing profiling information through API calls, it is still crucial to enable profiling:

```sql
SET enable_profiling = 'no_output';
```

[10] Pragmas > Profiling > Profiling Mode
https://duckdb.org/docs/stable/configuration/pragmas
By default, a limited amount of profiling information is provided (`standard`).

```sql
SET profiling_mode = 'standard';
```

For more details, use the detailed profiling mode by setting `profiling_mode` to `detailed`.
The output of this mode includes profiling of the planner and optimizer stages.

```sql
SET profiling_mode = 'detailed';
```

To access all available metrics, set the `profiling_mode` to `all`.

```sql
SET profiling_mode = 'all';
```
````

**Answer to label**

```text
You can set the profiling output to a specific file using the `PRAGMA profiling_output` or `SET profiling_output` command, followed by the filepath, like this: `PRAGMA profiling_output = '/path/to/file.json';` or `SET profiling_output = '/path/to/file.json'; [1][6]
```

LABEL: true
NOTE: 

---

## Item 47 of 63

**Question**

> How are Dagster runs correlated to snapshots in PyIceberg?

**Passages shown to the model**

````text
[1] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
| Snapshot properties      | ✅        | https://py.iceberg.apache.org/api/#snapshot-properties                                                | Useful for correlating Dagster runs to snapshots by adding tags to snapshot. Not configurable by end-user.                                                                                                                                                                                                                                                                                                                                                                                                                                      |

[2] Features > Supported catalog backends
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports most catalog backends that are available through `pyiceberg`. See overview and configuration options [here](https://py.iceberg.apache.org/configuration/#catalogs).

[3] dbt patterns and best practices > Preventing concurrent dbt snapshots > Option 3: Manage multiple snapshot groups with Dagster components
https://docs.dagster.io/integrations/libraries/dbt/dbt-patterns
For large projects with many snapshots, you can create multiple snapshot groups while still preventing concurrency issues within each group. Create separate [Dagster components](/guides/build/components/creating-new-components/creating-and-registering-a-component) for different business domains:

```bash
# Create component for sales snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_sales

# Create component for inventory snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_inventory
```

Sales snapshots component:

Inventory snapshots component:

Configure separate [pool limits for each domain](/guides/operate/managing-concurrency/concurrency-pools#limit-the-number-of-assets-or-ops-actively-executing-across-all-runs). This approach allows snapshots from different business domains to run in parallel while preventing concurrent execution within each domain, reducing the risk of corruption while maintaining reasonable performance.

[4] Features > Configuration
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports setting configuration values using a `.pyiceberg.yaml` configuration file and environment variables. For more information, see the [PyIceberg documentation](https://py.iceberg.apache.org/configuration/#setting-configuration-values).

You may also pass your catalog configuration through use of the `IcebergCatalogConfig` object, e.g:

[5] Usage > Configuring table behavior using table properties
https://docs.dagster.io/integrations/libraries/iceberg/usage
PyIceberg tables support table properties to configure table behavior. You can find a [full list of properties in the PyIceberg documentation](https://py.iceberg.apache.org/configuration).

Use asset metadata to set table properties:

[6] Legacy snapshot configurations > Legacy snapshot configuration > Configuration reference
https://docs.getdbt.com/reference/resource-configs/snapshots-jinja-legacy
Configure your snapshot to tell dbt how to detect record changes. Snapshots are `select` statements, defined within a snapshot block in a `.sql` file (typically in your `snapshots` directory or any other directory).

The following table outlines the configurations available for snapshots:

[7] Subqueries > Correlated Subqueries
https://duckdb.org/docs/stable/sql/expressions/subqueries
All the subqueries presented here so far have been **uncorrelated** subqueries, where the subqueries themselves are entirely self-contained and can be run without the parent query. There exists a second type of subqueries called **correlated** subqueries. For correlated subqueries, the subquery uses values from the parent subquery.

Conceptually, the subqueries are run once for every single row in the parent query. Perhaps a simple way of envisioning this is that the correlated subquery is a **function** that is applied to every row in the source dataset.

For example, suppose that we want to find the minimum grade for every course. We could do that as follows:

```sql
SELECT *
FROM grades grades_parent
WHERE grade =
    (SELECT min(grade)
     FROM grades
     WHERE grades.course = grades_parent.course);
```

| grade | course |
|------:|--------|
| 7     | Math   |
| 8     | CS     |

The subquery uses a column from the parent query (`grades_parent.course`). Conceptually, we can see the subquery as a function where the correlated column is a parameter to that function:

```sql
SELECT min(grade)
FROM grades
WHERE course = ?;
```

[8] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
The table below shows which PyIceberg features are currently available.

| Feature                  | Supported | Link                                                                                                  | Comment                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

[9] Code location snapshot size limits
https://docs.dagster.io/deployment/dagster-plus/management/snapshot-size-limits
When a code location is deployed, Dagster+ stores a serialized **snapshot** of its
definitions — a repository snapshot describing all of your assets, jobs, schedules,
sensors, and resources, plus a separate snapshot for each job — including the
built-in job Dagster uses to materialize your assets when a run doesn't target a
specific named job. These snapshots are what the Dagster+ UI and agents read to
display and run your definitions.

Each individual snapshot can be at most **130 MB** uncompressed.

[10] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).
````

**Answer to label**

```text
Dagster runs can be correlated to snapshots in PyIceberg by adding tags to snapshot properties. This allows for useful correlation between Dagster runs and snapshots. [1]
```

LABEL: true
NOTE: 

---

## Item 48 of 63

**Question**

> How do I configure a job to start only after another job has finished?

**Passages shown to the model**

````text
[1] Deploy jobs > Create and schedule jobs {#create-and-schedule-jobs} > Scheduled jobs and `state:modified`
https://docs.getdbt.com/docs/deploy/deploy-jobs
### Trigger on job completion  
To _chain_ deploy jobs together:
1. In the **Triggers** section, enable the **Run when another job finishes** option.
2. Select the project that has the deploy job you want to run after completion.
3. Specify the upstream (parent) job that, when completed, will trigger your job.
   - You can also use the [Create Job API](/dbt-cloud/api-v2#/operations/Create%20Job) to do this.
4. In the **Completes on** option, select the job run status(es) that will [enqueue](/docs/deploy/job-scheduler#scheduler-queue) the deploy job.

5. You can set up a configuration where an upstream job triggers multiple downstream (child) jobs and jobs in other projects. You must have proper [permissions](/docs/platform/manage-access/enterprise-permissions#project-role-permissions) to the project and job to configure the trigger.

If another job triggers your job to run, you can find a link to the upstream job in the [run details section](/docs/deploy/run-visibility#job-run-details).

[2] Productionize your dbt Databricks project > Create and schedule a production job
https://docs.getdbt.com/guides/productionize-your-dbt-databricks-project
- If you want your  job scheduled by another orchestrator, like Databricks Workflows, see the [Advanced Considerations](#advanced-considerations) section below.

This is just one example of an all-or-nothing command list designed to minimize wasted computing. The [job command list](/docs/deploy/job-commands) and [selectors](/reference/node-selection/syntax) provide a lot of flexibility on how your DAG will execute. You may want to design yours to continue running certain models if others fail. You may want to set up multiple jobs to refresh models at different frequencies. See our [Job Creation Best Practices discourse](https://discourse.getdbt.com/t/job-creation-best-practices-in-dbt-cloud-feat-my-moms-lasagna/2980) for more job design suggestions.

After your job is set up and runs successfully, configure your **[project artifacts](/docs/deploy/artifacts)** to make this job inform your production docs site and data sources dashboard that can be reached from the UI.

This will be our main production job to refresh data that will be used by end users. Another job everyone should include in their dbt project is a continuous integration job.

[3] Airflow and dbt > Introduction
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
Many organizations already use [Airflow](https://airflow.apache.org/) to orchestrate their data workflows.  works great with Airflow, letting you execute your dbt code in  while keeping orchestration duties with Airflow. This ensures your project's metadata (important for tools like ) is available and up-to-date, while still enabling you to use Airflow for general tasks such as:

- Scheduling other processes outside of dbt runs
- Ensuring that a [dbt job](/docs/deploy/job-scheduler) kicks off before or after another process outside of 
- Triggering a dbt job only after another has completed

In this guide, you'll learn how to:

1. Create a working local Airflow environment
2. Invoke a  job with Airflow
3. Reuse tested and trusted Airflow code for your specific use cases

You’ll also gain a better understanding of how this will:

- Reduce the cognitive load when building and maintaining pipelines
- Avoid dependency hell (think: `pip install` conflicts)
- Define clearer handoff of workflows between data engineers and analytics engineers

[4] Continuous deployment in dbt > Trigger jobs with automation or APIs
https://docs.getdbt.com/docs/deploy/continuous-deployment
[Merge jobs](/docs/deploy/merge-jobs) and [deploy jobs](/docs/deploy/deploy-jobs) start from your [ provider](/docs/platform/git/configure-git) or from other triggers you configure inside . Merge jobs that react to merges use the webhook flow summarized in [How merge jobs work](#how-merge-jobs-work) below and detailed under [Set up job trigger on Git merge](/docs/deploy/merge-jobs#set-up-merge-jobs).

To start the same merge or deployment job from your own tooling, use the [Administrative API](/docs/dbt-apis/admin-api) and [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run). Configure and validate the job in  first, note the account and job identifiers from the deployment URL or job settings, authenticate with [service tokens](/docs/dbt-apis/service-tokens) or [personal access tokens](/docs/dbt-apis/user-tokens), assemble the HTTPS request headers and JSON body from [Trigger Job Run](/dbt-cloud/api-v2#/operations/Trigger%20Job%20Run), then monitor the resulting run alongside any webhook-triggered executions in job history.

[5] About state-aware orchestration > About state-aware orchestration > Optimizing builds with state-aware orchestration > Handling concurrent jobs
https://docs.getdbt.com/docs/deploy/state-aware-about
- If both jobs reach the same model at exactly the same time, one job waits until the other finishes. This is to prevent collisions in the data warehouse when two jobs try to build the same model at the same time.
- After the first job finishes building the model, the second job still checks whether a rebuild is needed. If there are new data or code changes to incorporate, the second job builds the model again. If there are no changes and building the model would produce the same result, the second job reuses the model.

To prevent a job from being built too frequently even when the code or data state has changed, you can reduce build frequency by using the `build_after` config. For information on how to use `build_after`, refer to [Model freshness](/reference/resource-configs/freshness) and [Advanced configurations](/docs/deploy/state-aware-setup#advanced-configurations).

[6] Connect Decodable to dbt Core > Supported features
https://docs.getdbt.com/docs/local/connect-data-platform/decodable-setup
| Seeds | Yes | Running the `dbt seed` command performs the following steps for each specified seed:     Create a REST connection and an associated stream with the same name as the seed.   Activate the connection.   Send the data stored in the seed’s `.csv` file to the connection as events.  Deactivate the connection.   After the `dbt seed` command has finished running, you can access the seed's data on the newly created stream.  |
| Tests | Yes | The `dbt test` command behaves differently depending on the `materialize_tests` option set for the specified target.   If `materialize_tests = false`, then tests are only run after the preview job has completed and returned results. How long a preview job takes as well as what records are returned are defined by the `timeout` and `preview_start` configurations respectively.   If `materialize_tests = true`, then dbt persists the specified tests as pipeline/stream pairs in Decodable. Use this configuration to allow for continuous testing of your models. You can run a preview on the created stream with the Decodable CLI or web interface to monitor the results.  |

[7] Continuous integration jobs in dbt > Troubleshooting
https://docs.getdbt.com/docs/deploy/ci-jobs
This usually means the comparison manifest does not line up with your branch’s commits. Another job overwrote `manifest.json` with different settings, Production (or another deferred environment) advanced after someone else merged while your pull request stayed open, or the manifest is stale right after a merge. Built-in deferral targets an environment, not a hand-picked job ID.

To resolve this, merge or rebase the latest base branch into your pull request so your branch includes recent merges. To refresh the comparison manifest without waiting on a long deploy, use a [merge job](/docs/deploy/merge-jobs) in the same environment your CI job defers to. For example, one that runs `dbt parse --no-partial-parse` (or [`dbt compile`](/reference/commands/compile)) immediately after merges.

won't trigger a CI job run if the latest commit in a pull or merge request has already triggered a run for that job. However, some providers (like GitHub) will enforce the result of the existing run on multiple pull/merge requests.

Scenarios where  does not trigger a CI job with Azure DevOps:

[8] Job scheduler > Deactivation of jobs
https://docs.getdbt.com/docs/deploy/job-scheduler
To reduce unnecessary resource consumption and reduce contention for run slots in your account,  will deactivate a [deploy job](/docs/deploy/deploy-jobs) or a [CI job](/docs/deploy/ci-jobs) if it reaches 100 consecutive failing runs. A banner containing this message is displayed when a job is deactivated: "Job has been deactivated due to repeated run failures. To reactivate, verify the job is configured properly and run manually or reenable any trigger". When this happens, scheduled and triggered-to-run jobs will no longer be enqueued.

Jobs can also be deactivated when a  account is inactive. Account owners receive a warning after 90 days without account activity. If there is no activity for another 7 days,  deactivates jobs in the account. A banner containing this message is displayed when a job is deactivated because the account is inactive: "Job has been deactivated because the account is inactive. To reactivate, either log out and log back in to dbt, then wait up to 30 minutes for the system to reactivate the job, or manually edit and save the job."

[9] Setting up state-aware orchestration > Setting up state-aware orchestration > Example
https://docs.getdbt.com/docs/deploy/state-aware-setup
Let's use an example to illustrate how to customize our project so a model and its parent model are rebuilt only if they haven't been refreshed in the past 4 hours &mdash; even if a job runs more frequently than that.

A Jaffle shop has recently expanded globally and wanted to make savings. To reduce spend, they found out about 's state-aware orchestration and want to rebuild models only when needed. Maggie &mdash; the analytics engineer &mdash; wants to configure her dbt `jaffle_shop` project to only rebuild certain models if they haven't been refreshed in the last 4 hours, even if a job runs more often than that.

To do this, she uses the model `freshness` config. This config helps state-aware orchestration decide _when_ a model should be rebuilt.

Note that for every `freshness` config, you're required to set values for both `count` and `period`. This applies to all `freshness` types: `freshness.warn_after`, `freshness.error_after`, and `freshness.build_after`.

Refer to the following examples for using the `freshness` config in the model file, in the project YAML file, and in the config block of the `model.sql` file:

[10] Airflow and dbt > Create a dbt job
https://docs.getdbt.com/guides/airflow-and-dbt-cloud
[Create a job in your  account](/docs/deploy/deploy-jobs#create-and-schedule-jobs), paying special attention to the information in the bullets below.

- Configure the job with the full commands that you want to include when this job kicks off. This sample code has Airflow triggering the  job and all of its commands, instead of explicitly identifying individual models to run from inside of Airflow.
- Ensure that the schedule is turned **off** since we’ll be using Airflow to kick things off.
- Once you hit `save` on the job, make sure you copy the URL and save it for referencing later. The url will look similar to this:

```html
https://YOUR_ACCESS_URL/#/accounts/{account_id}/projects/{project_id}/jobs/{job_id}/
```
````

**Answer to label**

```text
To configure a job to start only after another job has finished, enable the Run when another job finishes option in the Triggers section of the job, select the project that has the deploy job you want to run after completion, specify the upstream (parent) job that, when completed, will trigger your job, and configure the Completes on option to enqueue the deploy job.
```

LABEL: true
NOTE: 

---

## Item 49 of 63

**Question**

> How do I create a prepared statement in DuckDB with a boolean parameter?

**Passages shown to the model**

````text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_boolean` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_boolean(
  duckdb_prepared_statement prepared_statement,
  idx_t param_idx,
  bool val
);

[2] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
```c
duckdb_prepared_statement stmt;
duckdb_result result;
if (duckdb_prepare(con, "INSERT INTO integers VALUES ($1, $2)", &stmt) == DuckDBError) {
    // handle error
}

duckdb_bind_int32(stmt, 1, 42); // the parameter index starts counting at 1!
duckdb_bind_int32(stmt, 2, 43);
// NULL as second parameter means no result set is requested
duckdb_execute_prepared(stmt, NULL);
duckdb_destroy_prepare(&stmt);

// we can also query result sets using prepared statements
if (duckdb_prepare(con, "SELECT * FROM integers WHERE i = ?", &stmt) == DuckDBError) {
    // handle error
}
duckdb_bind_int32(stmt, 1, 42);
duckdb_execute_prepared(stmt, &result);

// do something with result

// clean up
duckdb_destroy_result(&result);
duckdb_destroy_prepare(&stmt);
```

After calling `duckdb_prepare`, the prepared statement parameters can be inspected using `duckdb_nparams` and `duckdb_param_type`. In case the prepare fails, the error can be obtained through `duckdb_prepare_error`.

[3] DuckDB_% Metadata Functions > `duckdb_prepared_statements`
https://duckdb.org/docs/stable/sql/meta/duckdb_table_functions
The `duckdb_prepared_statements()` function provides metadata about the [prepared statements]({% link docs/current/sql/query_syntax/prepared_statements.md %}) that exist in the current DuckDB session.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the prepared statement. | `VARCHAR` |
| `statement` | The SQL statement. | `VARCHAR` |
| `parameter_types` | The expected parameter types for the statement's parameters. Currently returns `UNKNOWN` for all parameters. | `VARCHAR[]` |
| `result_types` | The types of the columns in the table returned by the prepared statement. | `VARCHAR[]` |

[4] Complete API > API Reference Overview > Bind Values to Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_value(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_value val);
duckdb_state duckdb_bind_parameter_index(duckdb_prepared_statement prepared_statement, idx_t *param_idx_out, const char *name);
duckdb_state duckdb_bind_boolean(duckdb_prepared_statement prepared_statement, idx_t param_idx, bool val);
duckdb_state duckdb_bind_int8(duckdb_prepared_statement prepared_statement, idx_t param_idx, int8_t val);
duckdb_state duckdb_bind_int16(duckdb_prepared_statement prepared_statement, idx_t param_idx, int16_t val);
duckdb_state duckdb_bind_int32(duckdb_prepared_statement prepared_statement, idx_t param_idx, int32_t val);
duckdb_state duckdb_bind_int64(duckdb_prepared_statement prepared_statement, idx_t param_idx, int64_t val);
duckdb_state duckdb_bind_hugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_hugeint val);
duckdb_state duckdb_bind_uhugeint(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_uhugeint val);
duckdb_state duckdb_bind_decimal(duckdb_prepared_statement prepared_statement, idx_t param_idx, duckdb_decimal val);

[5] Complete API > API Reference Overview > Expression Interface > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/api
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[6] Prepared Statements > API Reference Overview > `duckdb_parameter_name` > Syntax
https://duckdb.org/docs/stable/clients/c/prepared
const char *duckdb_parameter_name(
  duckdb_prepared_statement prepared_statement,
  idx_t index
);

[7] Complete API > API Reference Overview > Prepared Statements
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[8] Prepared Statements > API Reference Overview
https://duckdb.org/docs/stable/clients/c/prepared
duckdb_state duckdb_prepare(duckdb_connection connection, const char *query, duckdb_prepared_statement *out_prepared_statement);
void duckdb_destroy_prepare(duckdb_prepared_statement *prepared_statement);
const char *duckdb_prepare_error(duckdb_prepared_statement prepared_statement);
idx_t duckdb_nparams(duckdb_prepared_statement prepared_statement);
const char *duckdb_parameter_name(duckdb_prepared_statement prepared_statement, idx_t index);
duckdb_type duckdb_param_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_logical_type duckdb_param_logical_type(duckdb_prepared_statement prepared_statement, idx_t param_idx);
duckdb_state duckdb_clear_bindings(duckdb_prepared_statement prepared_statement);
duckdb_statement_type duckdb_prepared_statement_type(duckdb_prepared_statement statement);
idx_t duckdb_prepared_statement_column_count(duckdb_prepared_statement prepared_statement);
const char *duckdb_prepared_statement_column_name(duckdb_prepared_statement prepared_statement, idx_t col_idx);
duckdb_logical_type duckdb_prepared_statement_column_logical_type(duckdb_prepared_statement prepared_statement, idx_t col_idx);

[9] Prepared Statements > Example
https://duckdb.org/docs/stable/clients/c/prepared
It is not required that the `duckdb_bind` family of functions matches the prepared statement parameter type exactly. The values will be auto-cast to the required value as required. For example, calling `duckdb_bind_int8` on a parameter type of `DUCKDB_TYPE_INTEGER` will work as expected.

> Warning Do **not** use prepared statements to insert large amounts of data into DuckDB. Instead it is recommended to use the [Appender]({% link docs/current/clients/c/appender.md %}).

[10] Complete API > API Reference Overview > Expression Interface > `duckdb_bind_parameter_index` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_state duckdb_bind_parameter_index(
  duckdb_prepared_statement prepared_statement,
  idx_t *param_idx_out,
  const char *name
);
````

**Answer to label**

```text
To create a prepared statement with a boolean parameter in DuckDB, you would use the `duckdb_prepare` function, as shown in the example [2]. For instance, `duckdb_prepare(con, "INSERT INTO integers VALUES ($1, $2)", &stmt)` prepares a statement with two parameters, where the first one is of boolean type.
```

LABEL: false
NOTE: 

---

## Item 50 of 63

**Question**

> How can I compute the hash of a query in a test file?

**Passages shown to the model**

````text
[1] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Besides direct result verification, the sqllogic test suite also has the option of using MD5 hashes for value comparisons. A test using hashes for result verification looks like this:

```sql
query I
SELECT g, string_agg(x,',') FROM strings GROUP BY g
----
200 values hashing to b8126ea73f21372cdb3f2dc483106a12
```

This approach is useful for reducing the size of tests when results have many output rows. However, it should be used sparingly, as hash values make the tests more difficult to debug if they do break.

After it is ensured that the system outputs the correct result, hashes of the queries in a test file can be computed by adding `mode output_hash` to the test file. For example:

```sql
mode output_hash

query II
SELECT 42, 84 UNION ALL SELECT 10, 20;
----
42	84
10	20
```

The expected output hashes for every query in the test file will then be printed to the terminal, as follows:

[2] sqllogictest Introduction
https://duckdb.org/docs/stable/dev/sqllogictest/intro
For testing plain SQL, we use an extended version of the SQL logic test suite, adopted from [SQLite](https://www.sqlite.org/sqllogictest/doc/trunk/about.wiki). Every test is a single self-contained file located in the `test/sql` directory.
To run tests located outside of the default `test` directory, specify `--test-dir ` and make sure provided test file paths are relative to that root directory.

The test describes a series of SQL statements, together with either the expected result, a `statement ok` indicator, or a `statement error` indicator. An example of a test file is shown below:

```sql
# name: test/sql/projection/test_simple_projection.test
# group [projection]

# enable query verification
statement ok
PRAGMA enable_verification

# create table
statement ok
CREATE TABLE a (i INTEGER, j INTEGER);

# insertion: 1 affected row
statement ok
INSERT INTO a VALUES (42, 84);

query II
SELECT * FROM a;
----
42	84
```

[3] Python API > Connection Options > Persistent Storage
https://duckdb.org/docs/stable/clients/python/overview
The `duckdb.connect(dbname)` creates a connection to a **persistent** database.
Any data written to that connection will be persisted, and can be reloaded by reconnecting to the same file, both from Python and from other DuckDB clients.

```python
import duckdb

# create a connection to a file called 'file.db'
con = duckdb.connect("file.db")
# create a table and load data into it
con.sql("CREATE TABLE test (i INTEGER)")
con.sql("INSERT INTO test VALUES (42)")
# query the table
con.table("test").show()
# explicitly close the connection
con.close()
# Note: connections also closed implicitly when they go out of scope
```

You can also use a context manager to ensure that the connection is closed:

```python
import duckdb

with duckdb.connect("file.db") as con:
    con.sql("CREATE TABLE test (i INTEGER)")
    con.sql("INSERT INTO test VALUES (42)")
    con.table("test").show()
    # the context manager closes the connection automatically
```

[4] Result Verification > Hashes and Outputting Values
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
```text
================================================================================
SQL Query
SELECT 42, 84 UNION ALL SELECT 10, 20;
================================================================================
4 values hashing to 498c69da8f30c24da3bd5b322a2fd455
================================================================================
```

In a similar manner, `mode output_result` can be used to force the program to print the result to the terminal for every query run in the test file.

[5] Test object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-test
When querying for a `test`, the following fields are available:

[6] Use cases and examples for the Discovery API
https://docs.getdbt.com/docs/dbt-apis/discovery-use-cases-and-examples
| Use case | Outcome | Example questions |
| --- | --- | --- |
| [Performance](#performance) | Identify inefficiencies in pipeline execution to reduce infrastructure costs and improve timeliness. | What’s the latest status of each model? Do I need to run this model?How long did my DAG take to run? |
| [Quality](#quality) | Monitor data source freshness and test results to resolve issues and drive trust in data. | How fresh are my data sources?Which tests and models failed?What’s my project’s test coverage?  |
| [Discovery](#discovery) | Find and understand relevant datasets and semantic nodes with rich context and metadata. | What do these tables and columns mean?What's the full data lineage at a model level?Which metrics can I query?  |
| [Governance](#governance) | Audit data development and facilitate collaboration within and between teams. | Who is responsible for this model?How do I contact the model’s owner?Who can use this model?|
| [Development](#development) | Understand dataset changes and usage and gauge impacts to inform project definition. | How is this metric used in BI tools?Which nodes depend on this data source?How has a model changed? What impact? |

[7] Blob Functions > `md5(blob)`
https://duckdb.org/docs/stable/sql/functions/blob
| **Description** | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| **Example** | `md5('\xAA\xBB'::BLOB)` |
| **Result** | `58cea1f6b2b06520613e09af90dc1c47` |

[8] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-environment-applied-tests
When querying for `tests`, you can use the following fields:

[9] Blob Functions
https://duckdb.org/docs/stable/sql/functions/blob
| [`md5(blob)`](#md5blob) | Returns the MD5 hash of the `blob` as a `VARCHAR`. |
| [`md5_number(blob)`](#md5_numberblob) | Returns the MD5 hash of the `blob` as a `HUGEINT`. |
| [`octet_length(blob)`](#octet_lengthblob) | Number of bytes in `blob`. |
| [`read_blob(source)`](#read_blobsource) | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `BLOB`. See the [`read_blob` guide]({% link docs/current/guides/file_formats/read_file.md %}#read_blob) for more details. |
| [`repeat(blob, count)`](#repeatblob-count) | Repeats the `blob` `count` number of times. |
| [`sha1(blob)`](#sha1blob) | Returns a `VARCHAR` with the SHA-1 hash of the `blob`. |
| [`sha256(blob)`](#sha256blob) | Returns a `VARCHAR` with the SHA-256 hash of the `blob`. |
| [`to_base64(blob)`](#to_base64blob) | Converts a `blob` to a base64 encoded string. |
| [`to_hex(blob)`](#hexblob) | Alias for `hex`. |
| [`unbin(value)`](#unbinvalue) | Converts a `value` from binary representation to a blob. |
| [`unhex(value)`](#unhexvalue) | Converts a `value` from hexadecimal representation to a blob. |

<!-- markdownlint-enable MD056 -->

[10] Tests object schema > Fields
https://docs.getdbt.com/docs/dbt-apis/schema-discovery-job-tests
When querying for `tests`, the following fields are available:
````

**Answer to label**

```text
To compute the hash of a query in a test file, you can add `mode output_hash` to the test file. This will print the expected output hashes for every query in the test file to the terminal [4].
```

LABEL: true
NOTE: 

---

## Item 51 of 63

**Question**

> How do I configure the LookerComponent to build a PDT in Dagster?

**Passages shown to the model**

````text
[1] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
You can configure the `LookerComponent` to create executable assets for Looker Persistent Derived Tables (PDTs). This allows Dagster to orchestrate the materialization of these tables.

To enable this, add the `pdt_builds` key to your configuration. You must specify the `model_name` and `view_name` for each PDT you wish to build.

You can also specify a `resource_key` if your Looker resource has a custom name (defaults to "looker").

[2] Dagster & Looker (Component)
https://docs.dagster.io/integrations/libraries/looker
The [dagster-looker](/integrations/libraries/looker) library provides a `LookerComponent` which can be used to easily represent Looker dashboards, explores, and Persistent Derived Tables (PDTs) as assets in Dagster.

`LookerComponent` is a [state-backed component](/guides/build/components/state-backed-components), which fetches and caches Looker instance metadata. For information on managing component state, see [Configuring state-backed components](/guides/build/components/state-backed-components/configuring-state-backed-components).

[3] Dagster & Looker (Component) > Step 5: Configure PDT builds
https://docs.dagster.io/integrations/libraries/looker
```yaml
type: dagster_looker.LookerComponent
attributes:
  looker_resource:
    base_url: "{{ env.LOOKER_BASE_URL }}"
    client_id: "{{ env.LOOKER_CLIENT_ID }}"
    client_secret: "{{ env.LOOKER_CLIENT_SECRET }}"
  resource_key: "looker"
  pdt_builds:
    - model_name: my_model
      view_name: my_pdt_view
      force_rebuild: "true"
    - model_name: sales_model
      view_name: monthly_report_pdt
      workspace: dev

## 6. Customize Looker asset metadata

You can customize the metadata and grouping of Looker assets using the `translation` key:

<CodeExample
  path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/9-customized-component.yaml"
  title="my_project/defs/looker_ingest/defs.yaml"
  language="yaml"
/>

<WideContent maxSize={1100}>
  <CliInvocationExample path="docs_snippets/docs_snippets/guides/components/integrations/looker-component/10-list-defs.txt" />
</WideContent>

### Customize specific data types

You may also specify distinct translation behavior for specific data types. For example, you can add a tag to all dashboards:

<CodeExample

[4] Description > Usage > Incremental models
https://docs.getdbt.com/reference/resource-configs/full_refresh
* [How do I rebuild an incremental model?](/docs/build/incremental-models#how-do-i-rebuild-an-incremental-model)
* [What if the columns of my incremental model change?](/docs/build/incremental-models#what-if-the-columns-of-my-incremental-model-change)

[5] Using Snowflake with with Dagster I/O managers > Step 2: Create tables in Snowflake > Store a Dagster asset as a table in Snowflake
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
You may already have tables in Snowflake that you want to make available to other Dagster assets. You can define [external assets](/guides/build/assets/external-assets) for these tables. By defining an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for a pre-existing table - perhaps created by an external data ingestion tool - that contains data about iris harvests. To make the data available to other Dagster assets, we need to tell the Snowflake I/O manager how to find the data.

Since we supply the database and the schema in the I/O manager configuration in [Step 1: Configure the Snowflake I/O manager](#step-1-configure-the-snowflake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `FLOWERS.IRIS.IRIS_HARVEST_DATA` table as a Pandas DataFrame and provide it to the downstream asset.

[6] Using Snowflake with Dagster resources
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using Dagster's . A [**resource**](/guides/build/external-resources) allows you to directly run SQL queries against tables within an asset's compute function.

By the end of the tutorial, you will:

- Configure a Snowflake resource
- Use the Snowflake resource to execute a SQL query that creates a table
- Load Snowflake tables in downstream assets
- Add the assets and Snowflake resource to a `Definitions` object

**Prefer to use an I/O manager?** Unlike resources, an [I/O manager](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster. Refer to the [Snowlake I/O manager guide](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers) for more info.

[7] Dagster & Looker (Pythonic) > Materialize Looker PDTs from Dagster
https://docs.dagster.io/integrations/libraries/looker/looker-pythonic
You can use Dagster to orchestrate the materialization of Looker PDTs. To model PDTs as assets, build their asset definitions by passing a list of  to  function.

[8] Using Delta Lake with Dagster > Step 2: Create Delta Lake tables > Make an existing table available in Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
If you already have tables in your Delta Lake, you may want to make them available to other Dagster assets. You can accomplish this by defining [external assets](/guides/build/assets/external-assets) for these tables. By creating an external asset for the existing table, you tell Dagster how to find the table so it can be fetched for downstream assets.

In this example, we create a  for an existing table containing iris harvest data. To make the data available to other Dagster assets, we need to tell the Delta Lake I/O manager how to find the data.

Because we already supplied the database and schema in the I/O manager configuration in [Step 1](#step-1-configure-the-delta-lake-io-manager), we only need to provide the table name. We do this with the `key` parameter in `AssetSpec`. When the I/O manager needs to load the `iris_harvest_data` in a downstream asset, it will select the data in the `iris/iris_harvest_data` folder as a Pandas DataFrame and provide it to the downstream asset.

[9] Using Snowflake with with Dagster I/O managers
https://docs.dagster.io/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers
This tutorial focuses on how to store and load Dagster's [asset definitions](/guides/build/assets/defining-assets) in Snowflake by using a Snowflake I/O manager. An [**I/O manager**](/guides/build/io-managers) transfers the responsibility of storing and loading DataFrames as Snowflake tables to Dagster.

By the end of the tutorial, you will:

- Configure a Snowflake I/O manager
- Create a table in Snowflake using a Dagster asset
- Make a Snowflake table available in Dagster
- Load Snowflake tables in downstream assets

This guide focuses on storing and loading Pandas DataFrames in Snowflake, but Dagster also supports using PySpark DataFrames with Snowflake. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the Snowflake I/O manager with PySpark DataFrames in the [Snowflake reference](/integrations/libraries/snowflake/reference).

**Prefer to use resources instead?** Unlike an I/O manager, resources allow you to run SQL queries directly against tables within an asset's compute function. For details, see [Using Snowlake with Dagster resources](/integrations/libraries/snowflake/using-snowflake-with-dagster).

[10] Using Delta Lake with Dagster
https://docs.dagster.io/integrations/libraries/deltalake/using-deltalake-with-dagster
This tutorial focuses on how to store and load Dagster [asset definitions](/guides/build/assets/defining-assets) in a Delta Lake.

By the end of the tutorial, you will:

- Configure a Delta Lake I/O manager
- Create a table in Delta Lake using a Dagster asset
- Make a Delta Lake table available in Dagster
- Load Delta tables in downstream assets

While this guide focuses on storing and loading Pandas DataFrames in Delta Lakes, Dagster also supports using PyArrow Tables and Polars DataFrames. Learn more about setting up and using the Delta Lake I/O manager with PyArrow Tables and Polars DataFrames in the [Delta Lake reference](/integrations/libraries/deltalake/reference).
````

**Answer to label**

```text
To configure the LookerComponent to build a PDT in Dagster, add the `pdt_builds` key to your configuration. You must specify the `model_name` and `view_name` for each PDT you wish to build. [2][3]
```

LABEL: true
NOTE: 

---

## Item 52 of 63

**Question**

> How do I read a CSV file with shift_jis encoding in DuckDB?

**Passages shown to the model**

````text
[1] Encodings Extension > Usage
https://duckdb.org/docs/stable/core_extensions/encodings
Refer to the `encoding` while reading from files.

To read a `.csv` file with `shift_jis` encoding:

```sql
FROM read_csv('my_shift_jis.csv', encoding = 'shift_jis');
```

To read a `.csv` file with `windows-1251-2000` encoding:

```sql
FROM read_csv('my_windows_1251_2000.csv', encoding = 'windows-1251-2000');
```

To read a `.csv` file with `windows-1252-2000` encoding:

```sql
FROM read_csv('my_windows_1252_2000.csv', encoding = 'windows-1252-2000');
```

To read a `.csv` file with `EUC_CN` encoding:

```sql
FROM read_csv('my_euc_cn.csv', encoding = 'EUC_CN');
```

[2] CSV Import > Parameters
https://duckdb.org/docs/stable/data/csv/overview
| `escape` | String used to escape the `quote` character within quoted values. | `VARCHAR` | `"` |
| `encoding` | Encoding used by the CSV file. Options are `utf-8`, `utf-16`, `latin-1`. Not available in the `COPY` statement (which always uses `utf-8`). | `VARCHAR` | `utf-8` |
| `filename` | Add path of the containing file to each row, as a string column named `filename`. Relative or absolute paths are returned depending on the path or glob pattern provided to `read_csv`, not just filenames. Since DuckDB v1.3.0, the `filename` column is added automatically as a virtual column and this option is only kept for compatibility reasons. | `BOOL` | `false` |
| `files_to_sniff` | Number of files used by the [CSV sniffer]({% link docs/current/data/csv/auto_detection.md %}) to detect the schema when reading multiple files. Set to `-1` to sniff all files. | `BIGINT` | `10` |
| `force_not_null` | Do not match values in the specified columns against the `NULL` string. In the default case where the `NULL` string is empty, this means that empty values are read as zero-length strings instead of `NULL`s. | `VARCHAR[]` | `[]` |

[3] Data Ingestion > CSV Files
https://duckdb.org/docs/stable/clients/python/data_ingestion
CSV files can be read using the `read_csv` function, called either from within Python or directly from within SQL. By default, the `read_csv` function attempts to auto-detect the CSV settings by sampling from the provided file.

Read from a file using fully auto-detected settings:

```python
duckdb.read_csv("example.csv")
```

Read multiple CSV files from a folder:

```python
duckdb.read_csv("folder/*.csv")
```

Specify options on how the CSV is formatted internally:

```python
duckdb.read_csv("example.csv", header = False, sep = ",")
```

Override types of the first two columns:

```python
duckdb.read_csv("example.csv", dtype = ["int", "varchar"])
```

Directly read a CSV file from within SQL:

```python
duckdb.sql("SELECT * FROM 'example.csv'")
```

Call `read_csv` from within SQL:

```python
duckdb.sql("SELECT * FROM read_csv('example.csv')")
```

See the [CSV Import]({% link docs/current/data/csv/overview.md %}) page for more information.

[4] Securing DuckDB > Settings to Limit DuckDB's Capabilities > Restricting File Access
https://duckdb.org/docs/stable/operations_manual/securing_duckdb/overview
DuckDB can list directories and read arbitrary files via its CSV parser’s [`read_csv` function]({% link docs/current/data/csv/overview.md %}) or read text via the [`read_text` function]({% link docs/current/sql/functions/text.md %}#read_textsource).
This makes it possible to read from the local file system, for example:

```sql
SELECT *
FROM read_csv('/etc/passwd', sep = ':');
```

[5] Relational API > Relation Creation > `read_csv` > Example
https://duckdb.org/docs/stable/clients/python/relational_api
```python
import csv
import duckdb

duckdb_conn = duckdb.connect()

with open('code_example.csv', 'w', newline='') as csvfile:
    fieldnames = ['id', 'text']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow({'id': '1', 'text': 'a'})

rel = duckdb_conn.read_csv("code_example.csv")

rel.show()
```

[6] Reading Faulty CSV Files > Structural Errors
https://duckdb.org/docs/stable/data/csv/reading_faulty_csv_files
* `INVALID ENCODING`: DuckDB supports UTF-8 strings, UTF-16 and Latin-1 encodings. Lines containing other characters will produce an error. For example, the line `pedro\xff\xff, 01-01-1992` would be problematic.

[7] Relational API > Relation Creation > `read_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
read_csv(self: _duckdb.DuckDBPyConnection, path_or_buffer: object, **kwargs) -> _duckdb.DuckDBPyRelation
```

[8] Core Extensions > List of Core Extensions
https://duckdb.org/docs/stable/core_extensions/overview
| [encodings]({% link docs/current/core_extensions/encodings.md %})         | Read CSVs in 1000+ encodings                    | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [excel]({% link docs/current/core_extensions/excel.md %})                 | Excel (`.xlsx`) read/write                      | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [fts]({% link docs/current/core_extensions/full_text_search.md %})        | Full-text search                                | DuckDB&nbsp;team | {% include tooltip.html label="Secondary" id="support_tier_secondary_extension" %} |                         |
| [httpfs]({% link docs/current/core_extensions/httpfs/overview.md %})      | HTTP(S) and S3 - file read/write operations     | DuckDB&nbsp;team | {% include tooltip.html label="Primary" id="support_tier_primary_extension" %}     | http, https, s3         |

[9] Python API > Data Input
https://duckdb.org/docs/stable/clients/python/overview
DuckDB can ingest data from a wide variety of formats – both on-disk and in-memory. See the [data ingestion page]({% link docs/current/clients/python/data_ingestion.md %}) for more information.

```python
import duckdb

duckdb.read_csv("example.csv")                # read a CSV file into a Relation
duckdb.read_parquet("example.parquet")        # read a Parquet file into a Relation
duckdb.read_json("example.json")              # read a JSON file into a Relation

duckdb.sql("SELECT * FROM 'example.csv'")     # directly query a CSV file
duckdb.sql("SELECT * FROM 'example.parquet'") # directly query a Parquet file
duckdb.sql("SELECT * FROM 'example.json'")    # directly query a JSON file
```

[10] CSV Import > CSV Loading
https://duckdb.org/docs/stable/data/csv/overview
CSV loading, i.e., importing CSV files to the database, is a very common, and yet surprisingly tricky, task. While CSVs seem simple on the surface, there are a lot of inconsistencies found within CSV files that can make loading them a challenge. CSV files come in many different varieties, are often corrupt, and do not have a schema. The CSV reader needs to cope with all of these different situations.

The DuckDB CSV reader can automatically infer which configuration flags to use by analyzing the CSV file using the [CSV sniffer]({% post_url 2023-10-27-csv-sniffer %}). This will work correctly in most situations, and should be the first option attempted. In rare situations where the CSV reader cannot figure out the correct configuration it is possible to manually configure the CSV reader to correctly parse the CSV file. See the [auto detection page]({% link docs/current/data/csv/auto_detection.md %}) for more information.
````

**Answer to label**

```text
To read a `.csv` file with `shift_jis` encoding, use the `read_csv` function with the `encoding` parameter set to `'shift_jis'`: `duckdb.read_csv('my_shift_jis.csv', encoding = 'shift_jis')' [1].
```

LABEL: false
NOTE: 

---

## Item 53 of 63

**Question**

> How do I export a database to a directory using CSV format in DuckDB?

**Passages shown to the model**

````text
[1] EXPORT and IMPORT DATABASE Statements > Examples
https://duckdb.org/docs/stable/sql/statements/export
Export the database to the target directory 'target_directory' as CSV files:

```sql
EXPORT DATABASE 'target_directory';
```

Export to directory 'target_directory', using the given options for the CSV serialization:

```sql
EXPORT DATABASE 'target_directory' (FORMAT csv, DELIMITER '|');
```

Export to directory 'target_directory', tables serialized as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

Export to directory 'target_directory', tables serialized as Parquet, compressed with Zstd, with a row_group_size of 100,000:

```sql
EXPORT DATABASE 'target_directory' (
    FORMAT parquet,
    COMPRESSION zstd,
    ROW_GROUP_SIZE 100_000
);
```

Reload the database again:

```sql
IMPORT DATABASE 'source_directory';
```

Alternatively, use a `PRAGMA`:

```sql
PRAGMA import_database('source_directory');
```

For details regarding the writing of Parquet files, see the [Parquet Files page in the Data Import section]({% link docs/current/data/parquet/overview.md %}#writing-to-parquet-files) and the [`COPY` Statement page]({% link docs/current/sql/statements/copy.md %}).

[2] Reading and Writing Parquet Files > Writing to Parquet Files
https://duckdb.org/docs/stable/data/parquet/overview
```sql
COPY
    lineitem
    TO 'lineitem-with-custom-dictionary-size.parquet'
    (FORMAT parquet, STRING_DICTIONARY_PAGE_SIZE_LIMIT 100_000);
```

DuckDB's `EXPORT` command can be used to export an entire database to a series of Parquet files. See the [“`EXPORT` statement” page]({% link docs/current/sql/statements/export.md %}) for more details:

Export the table contents of the entire database as Parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[3] Relational API > Output > `to_csv` > Signature
https://duckdb.org/docs/stable/clients/python/relational_api
```python
to_csv(self: _duckdb.DuckDBPyRelation, file_name: str, *, sep: object = None, na_rep: object = None, header: object = None, quotechar: object = None, escapechar: object = None, date_format: object = None, timestamp_format: object = None, quoting: object = None, encoding: object = None, compression: object = None, overwrite: object = None, per_thread_output: object = None, use_tmp_file: object = None, partition_by: object = None, write_partition_columns: object = None) -> None
```

[4] Dot Commands > `.output`: Writing Results to a File
https://duckdb.org/docs/stable/clients/cli/dot_commands
A common output format is CSV, or comma separated values. DuckDB supports [SQL syntax to export data as CSV or Parquet]({% link docs/current/sql/statements/copy.md %}#copy-to), but the CLI-specific commands may be used to write a CSV instead if desired.

```sql
.mode csv
.once my_output_file.csv
SELECT 1 AS col_1, 2 AS col_2
UNION ALL
SELECT 10 AS col1, 20 AS col_2;
```

The file `my_output_file.csv` will then contain:

```csv
col_1,col_2
1,2
10,20
```

By passing special options (flags) to the `.once` command, query results can also be sent to a temporary file and automatically opened in the user's default program. Use either the `-e` flag for a text file (opened in the default text editor), or the `-x` flag for a CSV file (opened in the default spreadsheet editor). This is useful for more detailed inspection of query results, especially if there is a relatively large result set. The `.excel` command is equivalent to `.once -x`.

```sql
.once -e
SELECT 'quack' AS hello;
```

The results then open in the default text file editor of the system, for example:

[5] CSV Import > Writing CSV Files
https://duckdb.org/docs/stable/data/csv/overview
DuckDB can write CSV files using the [`COPY ... TO` statement]({% link docs/current/sql/statements/copy.md %}#copy--to).

[6] Data Import > Recommended Import Methods
https://duckdb.org/docs/stable/guides/performance/import
When importing data from other systems to DuckDB, there are several considerations to take into account.
We recommend importing using the following order:

1. For systems which are supported by a DuckDB scanner extension, it's preferable to use the scanner. DuckDB currently offers scanners for [MySQL]({% link docs/current/guides/database_integration/mysql.md %}), [PostgreSQL]({% link docs/current/guides/database_integration/postgres.md %}) and [SQLite]({% link docs/current/guides/database_integration/sqlite.md %}), as well as a generic [ODBC scanner]({% link docs/current/core_extensions/odbc/overview.md %}).
2. If there is a bulk export feature in the data source system, export the data to Parquet or CSV format, then load it using DuckDB's [Parquet]({% link docs/current/guides/file_formats/parquet_import.md %}) or [CSV loader]({% link docs/current/guides/file_formats/csv_import.md %}).
3. If the approaches above are not applicable, consider using the DuckDB [appender]({% link docs/current/data/appender.md %}), currently available in the C, C++, Go, Java, and Rust APIs.

[7] Reading and Writing Parquet Files > Examples
https://duckdb.org/docs/stable/data/parquet/overview
Export the table contents of the entire database as parquet:

```sql
EXPORT DATABASE 'target_directory' (FORMAT parquet);
```

[8] Importing Duckbox Tables > Loading Duckbox Tables to DuckDB
https://duckdb.org/docs/stable/guides/snippets/importing_duckbox_tables
First, we save the table above as `duckbox.csv`.
Then, we clean it using `sed`:

```bash
echo -n > duckbox-cleaned.csv
sed -n "2s/^│ *//;s/ *│$//;s/ *│ */│/p;2q" duckbox.csv >> duckbox-cleaned.csv
sed "1,4d;\$d;s/^│ *//;s/ *│$//;s/ *│ */│/g" duckbox.csv >> duckbox-cleaned.csv
```

The `duckbox-cleaned.csv` file looks as follows:

```text
a│b
hello│42
world│84
```

We can then simply load this to DuckDB via:

```sql
FROM read_csv('duckbox-cleaned.csv', delim = '│');
```

And export it to a CSV:

```sql
COPY (FROM read_csv('duckbox-cleaned.csv', delim = '│')) TO 'out.csv';
```

```text
a,b
hello,42
world,84
```

[9] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[10] Guides > Data Import and Export > CSV Files
https://duckdb.org/docs/stable/guides/overview
* [How to load a CSV file into a table]({% link docs/current/guides/file_formats/csv_import.md %})
* [How to export a table to a CSV file]({% link docs/current/guides/file_formats/csv_export.md %})
````

**Answer to label**

```text
Export the database to the target directory 'target_directory' as CSV files: EXPORT DATABASE 'target_directory' (FORMAT csv, DELIMITER '|'); [1][2]
```

LABEL: true
NOTE: 

---

## Item 54 of 63

**Question**

> How can I get query results to show big numbers with a short label like '3.14 billion'?

**Passages shown to the model**

````text
[1] Output Formats > `duckbox` Mode
https://duckdb.org/docs/stable/clients/cli/output_formats
By default, DuckDB renders query results in `duckbox` mode, which is a feature-rich ASCII-art style output format.

The duckbox mode supports the `large_number_rendering` option, which allows human-readable rendering of large numbers. It has three levels:

- `off` – All numbers are printed using regular formatting.
- `footer` (default) – Large numbers are augmented with the human-readable format. Only applies to single-row results.
- `all` - All large numbers are replaced with the human-readable format.

See the following examples:

```sql
.large_number_rendering off
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
└───────────────────┘
```

```sql
.large_number_rendering footer
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
│  (3.14 billion)   │
└───────────────────┘
```

```sql
.large_number_rendering all
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌──────────────┐
│      x       │
│    double    │
├──────────────┤
│ 3.14 billion │
└──────────────┘
```

[2] BigQuery configurations > Labels and tags > Specifying labels
https://docs.getdbt.com/reference/resource-configs/bigquery-configs
dbt supports the specification of BigQuery labels for the tables and views that it creates. These labels can be specified using the `labels` model config.

The `labels` config can be provided in a model config, or in the `dbt_project.yml` file, as shown below.

BigQuery key-value pair entries for labels larger than 63 characters are truncated.

**Configuring labels in a model file**

```sql
{{
  config(
    materialized = "table",
    labels = {'contains_pii': 'yes', 'contains_pie': 'no'}
  )
}}

select * from {{ ref('another_model') }}
```

**Configuring labels in dbt_project.yml**

```yaml

models:
  my_project:
    snowplow:
      +labels:
        domain: clickstream
    finance:
      +labels:
        domain: finance
```

[3] 2024 dbt platform release notes > January 2024
https://docs.getdbt.com/docs/dbt-versions/2024-release-notes
- **Fix:** Support for numeric types with precision greater than 38 (like `BIGDECIMAL`) in BigQuery is now available. Previously, it was unsupported so would return an error.
- **Fix:** In some instances, large numeric dimensions were being interpreted by Tableau in scientific notation, making them hard to use. These should now be displayed as numbers as expected.
- **Fix:** We now preserve dimension values accurately instead of being inadvertently converted into strings. 
- **Fix:** Resolved issues with naming collisions in queries involving multiple derived metrics using the same metric input. Previously, this  could cause a naming collision. Input metrics are now deduplicated, ensuring each is referenced only once.
- **Fix:** Resolved warnings related to using two duplicate input measures in a derived metric. Previously, this would trigger a warning. Input measures are now deduplicated, enhancing query processing and clarity.
- **Fix:** Resolved an error where referencing an entity in a filter using the object syntax would fail. For example, `{{Entity('entity_name')}}` would fail to resolve.

[4] Loading JSON > Loading with the `COPY` Statement Using `FORMAT json`
https://duckdb.org/docs/stable/data/json/loading_json
When the `json` extension is installed, `FORMAT json` is supported for `COPY FROM`, `IMPORT DATABASE`, as well as `COPY TO` and `EXPORT DATABASE`. See the [`COPY` statement]({% link docs/current/sql/statements/copy.md %}) and the [`IMPORT` / `EXPORT` clauses]({% link docs/current/sql/statements/export.md %}).

By default, `COPY` expects newline-delimited JSON. If you prefer copying data to/from a JSON array, you can specify `ARRAY true`, e.g.,

```sql
COPY (SELECT * FROM range(5) r(i))
TO 'numbers.json' (ARRAY true);
```

will create the following file:

```json
[
	{"i":0},
	{"i":1},
	{"i":2},
	{"i":3},
	{"i":4}
]
```

This can be read back to DuckDB as follows:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (ARRAY true);
```

The format can be detected automatically like so:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (AUTO_DETECT true);
```

We can also create a table from the auto-detected schema:

```sql
CREATE TABLE numbers AS
    FROM 'numbers.json';
```

[5] Quickstart for the dbt Semantic Layer > Define metrics and add a second semantic model > Define metrics
https://docs.getdbt.com/guides/sl-qs
measure:
        name: order_total
  - name: "order_count"
    description: "number of orders"
    type: simple
    label: "order_count"
    type_params:
      measure:
        name: order_count
  - name: large_orders
    description: "Count of orders with order total over 20."
    type: simple
    label: "Large Orders"
    type_params:
      measure:
        name: order_count
    filter: |
      {{ Metric('order_total', group_by=['order_id']) }} >=  20
  # Ratio type metric
  - name: "avg_order_value"
    label: "avg_order_value"
    description: "average value of each order"
    type: ratio
    type_params:
      numerator: 
        name: order_total
      denominator: 
        name: order_count
  # Cumulative type metrics
  - name: "cumulative_order_amount_mtd"
    label: "cumulative_order_amount_mtd"
    description: "The month to date value of all orders"
    type: cumulative
    type_params:
      measure:
        name: order_total
      cumulative_type_params:
        grain_to_date: month
  # Derived metric
  - name: "pct_of_orders_that_are_large"
    label: "pct_of_orders_that_are_large"
    description: "percent of orders that are large"
    type: derived

[6] JDBC > JDBC API > Examples > Query grouped by time
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
The following example query uses the [shorthand method](#faqs) to fetch revenue and new customers grouped by time:

```bash
select * from {{
	semantic_layer.query(metrics=['food_order_amount','order_gross_profit'], 
	group_by=['metric_time'])
	}}
```

[7] BigQuery > Connect BigQuery to > Prerequisites
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
- Install [Git](https://git-scm.com/install/)
- Install [Google Cloud SDK](https://docs.cloud.google.com/sdk/docs/install-sdk)
- Use Python versions 3.13.x or older. Python 3.14 is [not supported](/faqs/Core/install-python-compatibility#python-compatibility-matrix) as yet
- Access to a GCP account BigQuery project
- Access to a Git platform repository (like GitHub, AzureDevOps, GitLab, and so on)

[8] JDBC > JDBC API > Examples > Query with a limit
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
Use the following example to query using a `limit` or `order_by` clause:

```bash
select * from {{
semantic_layer.query(metrics=['food_order_amount', 'order_gross_profit'],
  group_by=[Dimension('metric_time')],
  limit=10)
  }}
```

[9] JDBC > JDBC API > Querying the API for metadata
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
In the case when you don't want to return the full result set from a metadata call, you can paginate the results for both `semantic_layer.metrics()` and `semantic_layer.dimensions()` calls using the `page_size` and `page_number` parameters.

- `page_size`: This is an optional variable which sets the number of records per page. If left as None, there is no page limit.
- `page_number`: This is an optional variable which specifies the page number to retrieve. Defaults to `1` (first page) if not specified.

Examples:

```sql
-- Retrieves the 5th page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10, page_number=5) }}

-- Retrieves the 1st page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10) }}

-- Retrieves all metrics without pagination
select * from {{ semantic_layer.metrics() }}
```

You can use the same pagination parameters for `semantic_layer.dimensions(...)`.

You can use this example query to list all available saved queries in your dbt project.

**Command**

```bash
select * from semantic_layer.saved_queries()
```

**Output**

```bash
| NAME | DESCRIPTION | LABEL | METRICS | GROUP_BY | WHERE_FILTER |
```

[10] Result Verification > Query Labels
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Another feature that can be used for result verification are `query labels`. These can be used to verify that different queries provide the same result. This is useful for comparing queries that are logically equivalent, but formulated differently. Query labels are provided after the connection label or sorting specifier.

Queries that have a query label do not need to have a result provided. Instead, the results of each of the queries with the same label are compared to each other. For example, the following script verifies that the queries `SELECT 42+1` and `SELECT 44-1` provide the same result:

```sql
query I nosort r43
SELECT 42+1;
----

query I nosort r43
SELECT 44-1;
----
```
````

**Answer to label**

```text
To get query results to show big numbers with a short label like '3.14 billion', use the `large_number_rendering` option in DuckDB, specifically set it to `all` mode, like this: `SELECT pi() * 1_000_000_000 AS x; large_number_rendering all;` [1]
```

LABEL: false
NOTE: 

---

## Item 55 of 63

**Question**

> How do I set the maximum seconds to wait before a connection attempt fails?

**Passages shown to the model**

````text
[1] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_retry_deadline_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
After a query job times out, or encounters a transient error, dbt will wait one second before retrying the same query. In cases where queries are repeatedly timing out, this can add up to a long wait. You can set the `job_retry_deadline_seconds` configuration to set the total number of seconds you're willing to wait ("deadline") while retrying the same query. If dbt hits the deadline, it will give up and return an error.

Combining the four configurations above, we can maximize our chances of mitigating intermittent query errors. In the example below, we will wait up to 30 seconds for initial job creation. Then, we'll wait up to 10 minutes (600 seconds) for the query to return results. If the query times out, or encounters a transient error, we will retry it up to 5 times. The whole process cannot take longer than 20 minutes (1200 seconds). At that point, dbt will raise an error.

```yaml
my-profile:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth
      project: abc-123
      dataset: my_dataset
      job_creation_timeout_seconds: 30
      job_execution_timeout_seconds: 600
      job_retries: 5
      job_retry_deadline_seconds: 1200

```

[2] Connect Teradata to dbt Core > dbt dependent packages version compatibility > Connecting to Teradata > Description of Teradata Profile Fields
https://docs.getdbt.com/docs/local/connect-data-platform/teradata-setup
`retries`               |   `0`       | integer        | Allows an adapter to automatically try again when the attempt to open a new connection on the database has a transient, infrequent error. This option can be set using the retries configuration. Default value is 0. The default wait period between connection attempts is one second. retry_timeout (seconds) option allows us to adjust this waiting period.
`runstartup`            |  "false"    | quoted boolean | Controls whether the user's STARTUP SQL request is executed after logon. For more information, refer to User STARTUP SQL Request. Equivalent to the Teradata JDBC Driver RUNSTARTUP connection parameter. If retries is set to 3, the adapter will try to establish a new connection three times if an error occurs.
`sessions`              |             | quoted integer | Specifies the number of data transfer connections for FastLoad or FastExport. The default (recommended) lets the database choose the appropriate number of connections. Equivalent to the Teradata JDBC Driver SESSIONS connection parameter.

[3] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
For a general overview of this process, see the official docs for [Creating Short-lived Service Account Credentials](https://cloud.google.com/iam/docs/create-short-lived-credentials-direct).

Job retry deadline seconds is the maximum amount of time BigQuery will spend retrying a job before it gives up.

Job creation timeout seconds is the maximum time BigQuery will wait to start the job. If the job doesn’t start within that time, it times out.

[4] Full deployment settings > Settings > Run monitoring (run_monitoring)
https://docs.dagster.io/deployment/dagster-plus/deploying-code/full-deployments/full-deployment-settings-reference
The `run_monitoring` settings allow you to define how long Dagster+ should wait for runs to start before making them as failed, or to terminate before marking them as canceled.

```yaml
run_monitoring:
  start_timeout_seconds: 1200
  cancel_timeout_seconds: 1200
  max_runtime_seconds: 7200
  free_slots_after_run_end_seconds: 300
```

[5] Instance configuration > Configuration reference > gRPC servers > Code server environment variables
https://docs.dagster.io/deployment/oss/oss-instance-configuration
| `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS` | How long spawned API server processes will wait without receiving a heartbeat from clients before shutting down. This is separate from `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`, which controls how long the proxy server itself waits for heartbeats from its caller. Increase this value if your code server environment becomes too busy to respond in time. | `30`               |
| `DAGSTER_PROXY_SERVER_HEARTBEAT_TIMEOUT`   | How long the proxy server will wait for heartbeat signals from the caller before timing out. This is separate from `DAGSTER_GRPC_PROXY_HEARTBEAT_TTL_SECONDS`, which controls how long spawned API server processes wait for heartbeats from clients.                                                                                                           | `30`               |

[6] Connect Microsoft SQL Server to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/mssql-setup
| `trust_cert`           | Set this to `true` to trust the server certificate. See [above](#connection-encryption).                                                           |                    | `false`       |
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[7] PostgreSQL Extension Functions > postgres_configure_pool > Returns
https://duckdb.org/docs/stable/core_extensions/postgres/functions
A table with the following columns:

* `catalog_name` (`VARCHAR`): the name (alias) of the attached Postgres database
* `acquire_mode` (`VARCHAR`): how to acquire connections from the pool: `'force'` (always connect, ignore pool limit), `'wait'` (block until available), `'try'` (fail immediately if unavailable)
* `available_connections` (`UBIGINT`): the number of idle connection that are currently available in the pool
* `max_connections` (`UBIGINT`): maximum number of connections that are allowed to be cached in the pool.
* `wait_timeout_millis` (`UBIGINT`): maximum number of milliseconds to wait when acquiring a connection from a pool where all available connections are already taken; only applicable to the `wait` acquire-mode
* `cache_hits` (`UBIGINT`): number of times a cached connection was successfully returned from the pool
* `cache_misses` (`UBIGINT`): number of times a new connection was created by the pool

[8] BigQuery > Connect BigQuery to > Optional configurations > Timeouts and Retries > job_execution_timeout_seconds
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
No timeout is set by default. For historical reasons, some query types use a default of 300 seconds when the `job_execution_timeout_seconds` configuration is not set. When you do set the `job_execution_timeout_seconds`, if any dbt query takes more than the configured number of seconds to finish, the `dbt-bigquery` adapter will run into an exception:

```
 Operation did not complete within the designated timeout.
```

Note

The `job_execution_timeout_seconds` represents the number of seconds to wait for the [underlying HTTP transport](https://cloud.google.com/python/docs/reference/bigquery/latest/google.cloud.bigquery.job.QueryJob#google_cloud_bigquery_job_QueryJob_result). It _doesn't_ represent the maximum allowable time for a BigQuery job itself. 
Normally, BigQuery keeps running the job even if this timeout is reached; however, `dbt-bigquery` will send a request to BigQuery to cancel it.

[9] Connect Microsoft Fabric Data Warehouse to dbt Core > Authentication methods & profile configuration > Reference of all connection options
https://docs.getdbt.com/docs/local/connect-data-platform/fabric-setup
| `retries`              | The number of times to retry a failed connection.                                                                                                  |                    | `1`           |
| `schema_authorization` | Optionally set this to the principal who should own the schemas created by dbt. [Details above](#schema-authorization).                            |                    |               |
| `login_timeout`        | The amount of seconds to wait until a response from the server is received when establishing a connection. `0` means that the timeout is disabled. |                    | `0`           |
| `query_timeout`        | The amount of seconds to wait until a response from the server is received when executing a query. `0` means that the timeout is disabled.         |                    | `0`           |

Valid values for `authentication`:

[10] Connect BigQuery > Connect BigQuery > Configuration > Optional configurations
https://docs.getdbt.com/docs/platform/connect-data-platform/connect-bigquery
| [Impersonate service account](#impersonate-service-account)    | Allows users authenticated locally to access BigQuery resources under a specified service account   | String  | `service-account@project.iam.gserviceaccount.com` |
| [Job retry deadline seconds](#job-retry-deadline-seconds)     | Sets the total number of seconds BigQuery will attempt to retry a job if it fails    | Integer | `600`                       |
| [Job creation timeout seconds](#job-creation-timeout-seconds)   | Specifies the maximum timeout for the job creation step       | Integer | `120`                       |
| [Google cloud storage-bucket](#google-cloud-storage-bucket)    | Location for storing objects in Google Cloud Storage   | String  | `my-bucket`                 |
| [Dataproc region](#dataproc-region)                | Specifies the cloud region for running data processing jobs    | String  | `US`, `EU`, `asia-northeast1` |
| [Dataproc cluster name](#dataproc-cluster-name)          | Assigns a unique identifier to a group of virtual machines in Dataproc          | String  | `my-cluster`                |
````

**Answer to label**

```text
The maximum seconds to wait before a connection attempt fails can be set using the `retry_timeout` configuration. This option allows you to adjust the waiting period between connection attempts. The default value is 1 second.
```

LABEL: false
NOTE: 

---

## Item 56 of 63

**Question**

> How can I get query results to show big numbers with a short label like '3.14 billion'?

**Passages shown to the model**

````text
[1] Output Formats > `duckbox` Mode
https://duckdb.org/docs/stable/clients/cli/output_formats
By default, DuckDB renders query results in `duckbox` mode, which is a feature-rich ASCII-art style output format.

The duckbox mode supports the `large_number_rendering` option, which allows human-readable rendering of large numbers. It has three levels:

- `off` – All numbers are printed using regular formatting.
- `footer` (default) – Large numbers are augmented with the human-readable format. Only applies to single-row results.
- `all` - All large numbers are replaced with the human-readable format.

See the following examples:

```sql
.large_number_rendering off
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
└───────────────────┘
```

```sql
.large_number_rendering footer
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
│  (3.14 billion)   │
└───────────────────┘
```

```sql
.large_number_rendering all
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌──────────────┐
│      x       │
│    double    │
├──────────────┤
│ 3.14 billion │
└──────────────┘
```

[2] BigQuery configurations > Labels and tags > Specifying labels
https://docs.getdbt.com/reference/resource-configs/bigquery-configs
dbt supports the specification of BigQuery labels for the tables and views that it creates. These labels can be specified using the `labels` model config.

The `labels` config can be provided in a model config, or in the `dbt_project.yml` file, as shown below.

BigQuery key-value pair entries for labels larger than 63 characters are truncated.

**Configuring labels in a model file**

```sql
{{
  config(
    materialized = "table",
    labels = {'contains_pii': 'yes', 'contains_pie': 'no'}
  )
}}

select * from {{ ref('another_model') }}
```

**Configuring labels in dbt_project.yml**

```yaml

models:
  my_project:
    snowplow:
      +labels:
        domain: clickstream
    finance:
      +labels:
        domain: finance
```

[3] 2024 dbt platform release notes > January 2024
https://docs.getdbt.com/docs/dbt-versions/2024-release-notes
- **Fix:** Support for numeric types with precision greater than 38 (like `BIGDECIMAL`) in BigQuery is now available. Previously, it was unsupported so would return an error.
- **Fix:** In some instances, large numeric dimensions were being interpreted by Tableau in scientific notation, making them hard to use. These should now be displayed as numbers as expected.
- **Fix:** We now preserve dimension values accurately instead of being inadvertently converted into strings. 
- **Fix:** Resolved issues with naming collisions in queries involving multiple derived metrics using the same metric input. Previously, this  could cause a naming collision. Input metrics are now deduplicated, ensuring each is referenced only once.
- **Fix:** Resolved warnings related to using two duplicate input measures in a derived metric. Previously, this would trigger a warning. Input measures are now deduplicated, enhancing query processing and clarity.
- **Fix:** Resolved an error where referencing an entity in a filter using the object syntax would fail. For example, `{{Entity('entity_name')}}` would fail to resolve.

[4] Loading JSON > Loading with the `COPY` Statement Using `FORMAT json`
https://duckdb.org/docs/stable/data/json/loading_json
When the `json` extension is installed, `FORMAT json` is supported for `COPY FROM`, `IMPORT DATABASE`, as well as `COPY TO` and `EXPORT DATABASE`. See the [`COPY` statement]({% link docs/current/sql/statements/copy.md %}) and the [`IMPORT` / `EXPORT` clauses]({% link docs/current/sql/statements/export.md %}).

By default, `COPY` expects newline-delimited JSON. If you prefer copying data to/from a JSON array, you can specify `ARRAY true`, e.g.,

```sql
COPY (SELECT * FROM range(5) r(i))
TO 'numbers.json' (ARRAY true);
```

will create the following file:

```json
[
	{"i":0},
	{"i":1},
	{"i":2},
	{"i":3},
	{"i":4}
]
```

This can be read back to DuckDB as follows:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (ARRAY true);
```

The format can be detected automatically like so:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (AUTO_DETECT true);
```

We can also create a table from the auto-detected schema:

```sql
CREATE TABLE numbers AS
    FROM 'numbers.json';
```

[5] Quickstart for the dbt Semantic Layer > Define metrics and add a second semantic model > Define metrics
https://docs.getdbt.com/guides/sl-qs
measure:
        name: order_total
  - name: "order_count"
    description: "number of orders"
    type: simple
    label: "order_count"
    type_params:
      measure:
        name: order_count
  - name: large_orders
    description: "Count of orders with order total over 20."
    type: simple
    label: "Large Orders"
    type_params:
      measure:
        name: order_count
    filter: |
      {{ Metric('order_total', group_by=['order_id']) }} >=  20
  # Ratio type metric
  - name: "avg_order_value"
    label: "avg_order_value"
    description: "average value of each order"
    type: ratio
    type_params:
      numerator: 
        name: order_total
      denominator: 
        name: order_count
  # Cumulative type metrics
  - name: "cumulative_order_amount_mtd"
    label: "cumulative_order_amount_mtd"
    description: "The month to date value of all orders"
    type: cumulative
    type_params:
      measure:
        name: order_total
      cumulative_type_params:
        grain_to_date: month
  # Derived metric
  - name: "pct_of_orders_that_are_large"
    label: "pct_of_orders_that_are_large"
    description: "percent of orders that are large"
    type: derived

[6] JDBC > JDBC API > Examples > Query grouped by time
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
The following example query uses the [shorthand method](#faqs) to fetch revenue and new customers grouped by time:

```bash
select * from {{
	semantic_layer.query(metrics=['food_order_amount','order_gross_profit'], 
	group_by=['metric_time'])
	}}
```

[7] BigQuery > Connect BigQuery to > Prerequisites
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
- Install [Git](https://git-scm.com/install/)
- Install [Google Cloud SDK](https://docs.cloud.google.com/sdk/docs/install-sdk)
- Use Python versions 3.13.x or older. Python 3.14 is [not supported](/faqs/Core/install-python-compatibility#python-compatibility-matrix) as yet
- Access to a GCP account BigQuery project
- Access to a Git platform repository (like GitHub, AzureDevOps, GitLab, and so on)

[8] JDBC > JDBC API > Examples > Query with a limit
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
Use the following example to query using a `limit` or `order_by` clause:

```bash
select * from {{
semantic_layer.query(metrics=['food_order_amount', 'order_gross_profit'],
  group_by=[Dimension('metric_time')],
  limit=10)
  }}
```

[9] JDBC > JDBC API > Querying the API for metadata
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
In the case when you don't want to return the full result set from a metadata call, you can paginate the results for both `semantic_layer.metrics()` and `semantic_layer.dimensions()` calls using the `page_size` and `page_number` parameters.

- `page_size`: This is an optional variable which sets the number of records per page. If left as None, there is no page limit.
- `page_number`: This is an optional variable which specifies the page number to retrieve. Defaults to `1` (first page) if not specified.

Examples:

```sql
-- Retrieves the 5th page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10, page_number=5) }}

-- Retrieves the 1st page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10) }}

-- Retrieves all metrics without pagination
select * from {{ semantic_layer.metrics() }}
```

You can use the same pagination parameters for `semantic_layer.dimensions(...)`.

You can use this example query to list all available saved queries in your dbt project.

**Command**

```bash
select * from semantic_layer.saved_queries()
```

**Output**

```bash
| NAME | DESCRIPTION | LABEL | METRICS | GROUP_BY | WHERE_FILTER |
```

[10] Result Verification > Query Labels
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Another feature that can be used for result verification are `query labels`. These can be used to verify that different queries provide the same result. This is useful for comparing queries that are logically equivalent, but formulated differently. Query labels are provided after the connection label or sorting specifier.

Queries that have a query label do not need to have a result provided. Instead, the results of each of the queries with the same label are compared to each other. For example, the following script verifies that the queries `SELECT 42+1` and `SELECT 44-1` provide the same result:

```sql
query I nosort r43
SELECT 42+1;
----

query I nosort r43
SELECT 44-1;
----
```
````

**Answer to label**

```text
To get query results to show big numbers with a short label like '3.14 billion', you can use the `large_number_rendering` option in DuckDB. Set it to `footer` or `all` to enable human-readable rendering of large numbers. [1]
```

LABEL: true
NOTE: 

---

## Item 57 of 63

**Question**

> How can I specify a configuration schema for an op in Dagster?

**Passages shown to the model**

```text
[1] Ops > Defining an op > Op configuration
https://docs.dagster.io/guides/build/ops
Ops in Dagster can specify a config schema which makes them configurable and parameterizable at execution time. The configuration system is explained in detail in the [Config schema documentation](/guides/operate/configuration/run-configuration).

Op functions can specify an annotated `config` parameter for the op's configuration. The config class, which subclasses  (which wraps [`pydantic.BaseModel`](https://docs.pydantic.dev/usage/models/#basic-model-usage)) specifies the configuration schema for the op. Op configuration can be used to specify op behavior at runtime, making ops more flexible and reusable.

For example, we can define an op where the API endpoint it queries is defined through its configuration:

[2] Run configuration
https://docs.dagster.io/guides/operate/configuration/run-configuration
When you launch a job that materializes, executes, or instantiates a configurable entity, such as an asset, op, or resource, you can provide _run configuration_ for that entity. Within the function that defines the entity, you can access the passed-in configuration through the `config` parameter. Typically, the provided run configuration values correspond to a _configuration schema_ attached to the asset, op, or resource definition. Dagster validates the run configuration against the schema and proceeds only if validation is successful.

A common use of configuration is for a [schedule](/guides/automate/schedules) or [sensor](/guides/automate/sensors) to provide configuration to the job run it is launching. For example, a daily schedule might provide the day it's running on to one of the assets as a config value, and that asset might use that config value to decide what day's data to read.

The code examples in this guide conform to the project structure generated by the [`create-dagster project` CLI command](/api/clis/create-dagster#create-dagster-project). For more information, see [Creating Dagster projects](/guides/build/projects/creating-projects).

[3] dagster-duckdb integration reference > DuckDB I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may want to have different assets stored in different DuckDB schemas. The DuckDB I/O manager allows you to specify the schema in several ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, as we did in [Step 1: Configure the DuckDB I/O manager](/integrations/libraries/motherduck/using-duckdb-with-dagster#step-1-configure-the-duckdb-io-manager) of the [Using Dagster with DuckDB tutorial](/integrations/libraries/motherduck/using-duckdb-with-dagster).

If you want to store assets in different schemas, you can specify the schema as metadata:

You can also specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[4] dagster-snowflake integration reference > Using the Snowflake I/O manager > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/snowflake/reference
If you want to have different assets stored in different Snowflake schemas, the Snowflake I/O manager allows you to specify the schema in a few ways.

You can specify the default schema where data will be stored as configuration to the I/O manager, like we did in [Step 1](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers#step-1-configure-the-snowflake-io-manager) of the [Snowflake I/O manager tutorial](/integrations/libraries/snowflake/using-snowflake-with-dagster-io-managers).

To store assets in different schemas, specify the schema as metadata:

You can also specify the schema as part of the asset's asset key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The schema is determined in this order:

If the schema is set via metadata, that schema will be used
  Otherwise, the schema set as configuration on the I/O manager will be used

Otherwise, if there is a key_prefix, that schema will be used

If none of the above are provided, the default schema will be PUBLIC

[5] dagster-deltalake integration reference > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/deltalake/reference
You may want to have different assets stored in different Delta Lake schemas. The Delta Lake I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager, as we did in [Step 1](/integrations/libraries/deltalake/using-deltalake-with-dagster#step-1-configure-the-delta-lake-io-manager) of the [Using Dagster with Delta Lake tutorial](/integrations/libraries/deltalake/using-deltalake-with-dagster).

If you want to store assets in different schemas, you can specify the schema as part of the asset's key:

In this example, the `iris_dataset` asset will be stored in the `IRIS` schema, and the `daffodil_dataset` asset will be found in the `DAFFODIL` schema.

The two options for specifying schema are mutually exclusive. If you provide `schema` configuration to the I/O manager, you cannot also provide it via the asset key and vice versa. If no `schema` is provided, either from configuration or asset keys, the default schema `public` will be used.

[6] Usage > Storing tables in multiple schemas
https://docs.dagster.io/integrations/libraries/iceberg/usage
You may want to have different assets stored in different Iceberg schemas. The Iceberg I/O manager allows you to specify the schema in several ways.

If you want all of your assets to be stored in the same schema, you can specify the schema as configuration to the I/O manager.

If you want to store assets in different schemas, you can specify the schema as part of the asset key:

In this example, the `iris_dataset` asset will be stored in the `iris` schema, and the `daffodil_dataset` asset will be found in the `daffodil` schema.

Specifying a schema
The two options for specifying schema are mutually exclusive. If you provide
`schema` configuration to the I/O manager, you cannot also provide
it via the asset key, and vice versa. If no `schema` is provided,
either from configuration or asset keys, the default `public` schema
will be used.

[7] Executing jobs > Executing job subsets > Op selection syntax
https://docs.dagster.io/guides/build/jobs/job-execution
To specify op selection, Dagster supports a simple query syntax.

It works as follows:

- A query includes a list of clauses.
- A clause can be an op name, in which case that op is selected.
- A clause can be an op name preceded by `*`, in which case that op and all of its ancestors (upstream dependencies) are selected.
- A clause can be an op name followed by `*`, in which case that op and all of its descendants (downstream dependencies) are selected.
- A clause can be an op name followed by any number of `+`s, in which case that op and descendants up to that many hops away are selected.
- A clause can be an op name preceded by any number of `+`s, in which case that op and ancestors up to that many hops away are selected.

Let's take a look at some examples:

[8] Defining a custom I/O manager > Writing a per-input I/O manager
https://docs.dagster.io/guides/build/io-managers/defining-a-custom-io-manager
In some cases you may find that you need to load an input in a way other than the `load_input` function of the corresponding output's I/O manager. For example, let's say Team A has an op that returns an output as a Pandas DataFrame and specifies an I/O manager that knows how to store and load Pandas DataFrames. Your team is interested in using this output for a new op, but you are required to use PySpark to analyze the data. Unfortunately, you don't have permission to modify Team A's I/O manager to support this case. Instead, you can specify an input manager on your op that will override some of the behavior of Team A's I/O manager.

Since the method for loading an input is directly affected by the way the corresponding output was stored, we recommend defining your input managers as subclasses of existing I/O managers and just updating the `load_input` method. In this example, we load an input as a NumPy array rather than a Pandas DataFrame by writing the following:

[9] Ops
https://docs.dagster.io/guides/build/ops
- **Configuration**: Operations in a data pipeline are often parameterized by both upstream data (e.g. a stream of database records) and configuration parameters independent of upstream data (e.g. a "chunk size" of incoming records to operate on). Define configuration parameters by providing an associated [config schema](/guides/operate/configuration/run-configuration) to the op.

- **Event streams**: Ops emit a stream of [events](/guides/build/ops/op-events) during execution. Certain events are emitted by default - such as indicating the start of an op's execution - but op authors are additionally given access to an event API.

This can be used to report data asset creation or modification (), the result of a data quality check (), or other arbitrary information. Event streams can be visualized in [the Dagster UI](/guides/operate/webserver#dagster-ui-reference). This rich log of execution facilitates debugging, inspection, and real-time monitoring of running jobs.

[10] Dagster OSS deployment architecture > Deployment configuration
https://docs.dagster.io/deployment/oss/oss-deployment-architecture
| [Dagster instance](/deployment/oss/oss-instance-configuration) | `dagster.yaml`   | The Dagster instance is responsible for managing all deployment-wide components, such as the database. You can specify the configuration for instance-level components in `dagster.yaml`.                                                                                                                                                                   |
| [Workspace](/guides/build/projects/workspaces/workspace-yaml)  | `workspace.yaml` | Workspace files define how to access and load your code. You can define workspace configuration using `workspace.yaml`.                                                                                                                                                                                                                                     |
```

**Answer to label**

```text
Ops in Dagster can specify a config schema which makes them configurable and parameterizable at execution time. The configuration system is explained in detail in the [Config schema documentation](/guides/operate/configuration/run-configuration).
```

LABEL: true
NOTE: 

---

## Item 58 of 63

**Question**

> How can I store an image in DuckDB?

**Passages shown to the model**

````text
[1] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[2] dagster-duckdb integration reference > DuckDB I/O manager > Using the DuckDB I/O manager with other I/O managers
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may have assets that you don't want to store in DuckDB. You can provide an I/O manager to each asset using the `io_manager_key` parameter in the  decorator:

In this example:

- The `iris_dataset` asset uses the I/O manager bound to the key `warehouse_io_manager` and `iris_plots` uses the I/O manager bound to the key `blob_io_manager`
- In the  object, we supply the I/O managers for those keys
- When the assets are materialized, the `iris_dataset` will be stored in DuckDB, and `iris_plots` will be saved in Amazon S3

[3] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager > Step 2: Create tables in DuckDB \{#option-2-step-2} > Store a Dagster asset as a table in DuckDB
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
To store data in DuckDB using the DuckDB I/O manager, you can simply return a Pandas DataFrame from your asset. Dagster will handle storing and loading your assets in DuckDB.

In this example, you're defining an asset that fetches the Iris dataset as a Pandas DataFrame, renames the columns, then returns the DataFrame. The type signature of the function tells the I/O manager what data type it is working with, so it is important to include the return type `pd.DataFrame`.

When Dagster materializes the `iris_dataset` asset using the configuration from [Step 1: Configure the DuckDB I/O manager](#step-1-configure-the-duckdb-io-manager), the DuckDB I/O manager will create the table `IRIS.IRIS_DATASET` if it does not exist and replace the contents of the table with the value returned from the `iris_dataset` asset.

**Make an existing table available in Dagster**

[4] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
You may want to use an I/O manager to handle storing DataFrames as tables in DuckDB and loading DuckDB tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in DuckDB, but Dagster also supports using PySpark and Polars DataFrames with DuckDB. The concepts from this guide apply to working with PySpark and Polars DataFrames, and you can learn more about setting up and using the DuckDB I/O manager with PySpark and Polars DataFrames in the [reference guide](/integrations/libraries/motherduck/reference).

[5] I/O managers > Using I/O managers in assets \{#io-in-assets}
https://docs.dagster.io/guides/build/io-managers
Consider the following example, which contains assets that construct a DuckDB connection object, read data from an upstream table, apply some in-memory transform, and write the result to a new table in DuckDB:

Using an I/O manager would remove the code that reads and writes data from the assets themselves, instead delegating it to the I/O manager. The assets would be left only with the code that applies transformations or retrieves the initial CSV file.

To load upstream assets using an I/O manager, specify the asset as an input parameter to the asset function. In this example, the `DuckDBPandasIOManager` I/O manager will read the DuckDB table with the same name as the upstream asset (`raw_sales_data`) and pass the data to `clean_sales_data` as a Pandas DataFrame.

To store data using an I/O manager, return the data in the asset function. The returned data must be a valid type. This example uses Pandas DataFrames, which the `DuckDBPandasIOManager` will write to a DuckDB table with the same name as the asset.

Refer to the individual I/O manager documentation for details on valid types and how they store data.

[6] dagster-duckdb integration reference > DuckDB I/O manager > Storing partitioned assets
https://docs.dagster.io/integrations/libraries/motherduck/reference
The DuckDB I/O manager supports storing and loading partitioned data. To correctly store and load data from the DuckDB table, the DuckDB I/O manager needs to know which column contains the data defining the partition bounds. The DuckDB I/O manager uses this information to construct the correct queries to select or replace the data.

In the following sections, we describe how the I/O manager constructs these queries for different types of partitions.

To store static partitioned assets in DuckDB, specify `partition_expr` metadata on the asset to tell the DuckDB I/O manager which column contains the partition data:

Dagster uses the `partition_expr` metadata to craft the `SELECT` statement when loading the partition in the downstream asset. When loading a static partition (or multiple static partitions), the following statement is used:

```sql
SELECT *
 WHERE [partition_expr] in ([selected partitions])
```

When the `partition_expr` value is injected into this statement, the resulting SQL query must follow DuckDB's SQL syntax. Refer to the [DuckDB documentation](https://duckdb.org/docs/sql/query_syntax/select) for more information.

[7] Copying an In-Memory Database to a File
https://duckdb.org/docs/stable/guides/snippets/copy_in-memory_database_to_file
Imagine the following situation – you started DuckDB in in-memory mode but would like to persist the state of your database to disk.
To achieve this, **attach to a new disk-based database** and use the [`COPY FROM DATABASE ... TO` command]({% link docs/current/sql/statements/copy.md %}#copy-from-database--to):

```sql
ATTACH 'my_database.db';
COPY FROM DATABASE memory TO my_database;
DETACH my_database;
```

> Ensure that the disk-based database file does not exist before attaching to it.

[8] Using Google BigQuery with Dagster > Option 2: Using the BigQuery I/O manager
https://docs.dagster.io/integrations/libraries/gcp/bigquery/using-bigquery-with-dagster
While using an I/O manager is not required, you may want to use an I/O manager to handle storing DataFrames as tables in BigQuery and loading BigQuery tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in BigQuery, but Dagster also supports using PySpark DataFrames with BigQuery. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the BigQuery I/O manager with PySpark DataFrames in the [reference guide](/integrations/libraries/gcp/bigquery/reference).

[9] Connect > Persistence > In-Memory Database
https://duckdb.org/docs/stable/connect/overview
DuckDB can operate in in-memory mode. In most clients, this can be activated by passing the special value `:memory:` as the database file or omitting the database file argument. In in-memory mode, no data is persisted to disk, therefore, all data is lost when the process finishes.

[10] Unconnected inputs in op jobs > Working with input managers > Providing an input manager for unconnected inputs
https://docs.dagster.io/guides/build/jobs/unconnected-inputs
When you have an op at the beginning of a job that operates on data from an external source, you might wish to separate that I/O from your op's business logic, in the same way you would with an I/O manager if the op were loading from an upstream output.

Use the following tabs to learn about how to achieve this in Dagster.

In this example, we wrote a function to load the input and decorated it with :

In this example, we defined a class that implements the  interface:

To use `Table1InputManager` to store outputs or override the `load_input` method of an I/O manager used elsewhere in the job, another option is to implement an instance of :

In any of the examples in Option 1 or Option 2, setting the `input_manager_key` on an `In` controls how that input is loaded.
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: true
NOTE: 

---

## Item 59 of 63

**Question**

> How can I store an image in DuckDB?

**Passages shown to the model**

````text
[1] Using MotherDuck and DuckDB with Dagster
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
- Understand how to interact with a DuckDB database using the DuckDB resource.
- Understand how to use the DuckDB I/O manager to store and load DataFrames as DuckDB tables.
- Understand how to define dependencies between assets corresponding to tables in a DuckDB database.

[2] dagster-duckdb integration reference > DuckDB I/O manager > Using the DuckDB I/O manager with other I/O managers
https://docs.dagster.io/integrations/libraries/motherduck/reference
You may have assets that you don't want to store in DuckDB. You can provide an I/O manager to each asset using the `io_manager_key` parameter in the  decorator:

In this example:

- The `iris_dataset` asset uses the I/O manager bound to the key `warehouse_io_manager` and `iris_plots` uses the I/O manager bound to the key `blob_io_manager`
- In the  object, we supply the I/O managers for those keys
- When the assets are materialized, the `iris_dataset` will be stored in DuckDB, and `iris_plots` will be saved in Amazon S3

[3] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager > Step 2: Create tables in DuckDB \{#option-2-step-2} > Store a Dagster asset as a table in DuckDB
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
To store data in DuckDB using the DuckDB I/O manager, you can simply return a Pandas DataFrame from your asset. Dagster will handle storing and loading your assets in DuckDB.

In this example, you're defining an asset that fetches the Iris dataset as a Pandas DataFrame, renames the columns, then returns the DataFrame. The type signature of the function tells the I/O manager what data type it is working with, so it is important to include the return type `pd.DataFrame`.

When Dagster materializes the `iris_dataset` asset using the configuration from [Step 1: Configure the DuckDB I/O manager](#step-1-configure-the-duckdb-io-manager), the DuckDB I/O manager will create the table `IRIS.IRIS_DATASET` if it does not exist and replace the contents of the table with the value returned from the `iris_dataset` asset.

**Make an existing table available in Dagster**

[4] Using MotherDuck and DuckDB with Dagster > Option 2: Using the DuckDB I/O manager
https://docs.dagster.io/integrations/libraries/motherduck/using-duckdb-with-dagster
You may want to use an I/O manager to handle storing DataFrames as tables in DuckDB and loading DuckDB tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in DuckDB, but Dagster also supports using PySpark and Polars DataFrames with DuckDB. The concepts from this guide apply to working with PySpark and Polars DataFrames, and you can learn more about setting up and using the DuckDB I/O manager with PySpark and Polars DataFrames in the [reference guide](/integrations/libraries/motherduck/reference).

[5] I/O managers > Using I/O managers in assets \{#io-in-assets}
https://docs.dagster.io/guides/build/io-managers
Consider the following example, which contains assets that construct a DuckDB connection object, read data from an upstream table, apply some in-memory transform, and write the result to a new table in DuckDB:

Using an I/O manager would remove the code that reads and writes data from the assets themselves, instead delegating it to the I/O manager. The assets would be left only with the code that applies transformations or retrieves the initial CSV file.

To load upstream assets using an I/O manager, specify the asset as an input parameter to the asset function. In this example, the `DuckDBPandasIOManager` I/O manager will read the DuckDB table with the same name as the upstream asset (`raw_sales_data`) and pass the data to `clean_sales_data` as a Pandas DataFrame.

To store data using an I/O manager, return the data in the asset function. The returned data must be a valid type. This example uses Pandas DataFrames, which the `DuckDBPandasIOManager` will write to a DuckDB table with the same name as the asset.

Refer to the individual I/O manager documentation for details on valid types and how they store data.

[6] dagster-duckdb integration reference > DuckDB I/O manager > Storing partitioned assets
https://docs.dagster.io/integrations/libraries/motherduck/reference
The DuckDB I/O manager supports storing and loading partitioned data. To correctly store and load data from the DuckDB table, the DuckDB I/O manager needs to know which column contains the data defining the partition bounds. The DuckDB I/O manager uses this information to construct the correct queries to select or replace the data.

In the following sections, we describe how the I/O manager constructs these queries for different types of partitions.

To store static partitioned assets in DuckDB, specify `partition_expr` metadata on the asset to tell the DuckDB I/O manager which column contains the partition data:

Dagster uses the `partition_expr` metadata to craft the `SELECT` statement when loading the partition in the downstream asset. When loading a static partition (or multiple static partitions), the following statement is used:

```sql
SELECT *
 WHERE [partition_expr] in ([selected partitions])
```

When the `partition_expr` value is injected into this statement, the resulting SQL query must follow DuckDB's SQL syntax. Refer to the [DuckDB documentation](https://duckdb.org/docs/sql/query_syntax/select) for more information.

[7] Copying an In-Memory Database to a File
https://duckdb.org/docs/stable/guides/snippets/copy_in-memory_database_to_file
Imagine the following situation – you started DuckDB in in-memory mode but would like to persist the state of your database to disk.
To achieve this, **attach to a new disk-based database** and use the [`COPY FROM DATABASE ... TO` command]({% link docs/current/sql/statements/copy.md %}#copy-from-database--to):

```sql
ATTACH 'my_database.db';
COPY FROM DATABASE memory TO my_database;
DETACH my_database;
```

> Ensure that the disk-based database file does not exist before attaching to it.

[8] Using Google BigQuery with Dagster > Option 2: Using the BigQuery I/O manager
https://docs.dagster.io/integrations/libraries/gcp/bigquery/using-bigquery-with-dagster
While using an I/O manager is not required, you may want to use an I/O manager to handle storing DataFrames as tables in BigQuery and loading BigQuery tables as DataFrames in downstream assets. You may want to use an I/O manager if:

- You want your data to be loaded in memory so that you can interact with it using Python.
- You'd like to have Dagster manage how you store the data and load it as an input in downstream assets.

This section of the guide focuses on storing and loading Pandas DataFrames in BigQuery, but Dagster also supports using PySpark DataFrames with BigQuery. The concepts from this guide apply to working with PySpark DataFrames, and you can learn more about setting up and using the BigQuery I/O manager with PySpark DataFrames in the [reference guide](/integrations/libraries/gcp/bigquery/reference).

[9] Connect > Persistence > In-Memory Database
https://duckdb.org/docs/stable/connect/overview
DuckDB can operate in in-memory mode. In most clients, this can be activated by passing the special value `:memory:` as the database file or omitting the database file argument. In in-memory mode, no data is persisted to disk, therefore, all data is lost when the process finishes.

[10] Unconnected inputs in op jobs > Working with input managers > Providing an input manager for unconnected inputs
https://docs.dagster.io/guides/build/jobs/unconnected-inputs
When you have an op at the beginning of a job that operates on data from an external source, you might wish to separate that I/O from your op's business logic, in the same way you would with an I/O manager if the op were loading from an upstream output.

Use the following tabs to learn about how to achieve this in Dagster.

In this example, we wrote a function to load the input and decorated it with :

In this example, we defined a class that implements the  interface:

To use `Table1InputManager` to store outputs or override the `load_input` method of an I/O manager used elsewhere in the job, another option is to implement an instance of :

In any of the examples in Option 1 or Option 2, setting the `input_manager_key` on an `In` controls how that input is loaded.
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: true
NOTE: 

---

## Item 60 of 63

**Question**

> How do I get the numeric value of an enum value in DuckDB?

**Passages shown to the model**

```text
[1] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[2] Values > API Reference Overview > `duckdb_get_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
uint64_t duckdb_get_enum_value(
  duckdb_value value
);

[3] Enum Functions
https://duckdb.org/docs/stable/sql/functions/enum
| Name | Description |
|:--|:-------|
| [`enum_code(enum_value)`](#enum_codeenum_value) | Returns the (0-based) numeric value backing the given enum value. |
| [`enum_first(enum)`](#enum_firstenum) | Returns the first value of the input enum type. |
| [`enum_last(enum)`](#enum_lastenum) | Returns the last value of the input enum type. |
| [`enum_range(enum)`](#enum_rangeenum) | Returns all values of the input enum type as an array. |
| [`enum_range_boundary(enum, enum)`](#enum_range_boundaryenum-enum) | Returns the range between the two given enum values as an array. |

[4] Complete API > API Reference Overview > Expression Interface > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/api
* `value`: A duckdb_value containing an enum

[5] Values > API Reference Overview > `duckdb_get_enum_value` > Parameters
https://duckdb.org/docs/stable/clients/c/value
* `value`: A duckdb_value containing an enum

[6] Enum Functions > `enum_code(enum_value)`
https://duckdb.org/docs/stable/sql/functions/enum
| **Description** | Returns the (0-based) numeric value backing the given enum value. |
| **Example** | `enum_code('happy'::mood)` |
| **Result** | `2` |

[7] Complete API > API Reference Overview > Expression Interface > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[8] Values > API Reference Overview > `duckdb_create_enum_value` > Syntax
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_enum_value(
  duckdb_logical_type type,
  uint64_t value
);

[9] Complete API > API Reference Overview > Value Interface
https://duckdb.org/docs/stable/clients/c/api
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);

[10] Values > API Reference Overview
https://duckdb.org/docs/stable/clients/c/value
duckdb_value duckdb_create_map_value(duckdb_logical_type map_type, duckdb_value *keys, duckdb_value *values, idx_t entry_count);
duckdb_value duckdb_create_union_value(duckdb_logical_type union_type, idx_t tag_index, duckdb_value value);
idx_t duckdb_get_map_size(duckdb_value value);
duckdb_value duckdb_get_map_key(duckdb_value value, idx_t index);
duckdb_value duckdb_get_map_value(duckdb_value value, idx_t index);
bool duckdb_is_null_value(duckdb_value value);
duckdb_value duckdb_create_null_value();
idx_t duckdb_get_list_size(duckdb_value value);
duckdb_value duckdb_get_list_child(duckdb_value value, idx_t index);
duckdb_value duckdb_create_enum_value(duckdb_logical_type type, uint64_t value);
uint64_t duckdb_get_enum_value(duckdb_value value);
duckdb_value duckdb_get_struct_child(duckdb_value value, idx_t index);
char *duckdb_value_to_string(duckdb_value value);
```

**Answer to label**

```text
To get the numeric value of an enum value in DuckDB, you can use the `enum_code` function. This function takes an enum value as an argument and returns its (0-based) numeric value. For example, `enum_code('happy'::mood)` would return `2` [6].
```

LABEL: true
NOTE: 

---

## Item 61 of 63

**Question**

> How are Dagster runs correlated to snapshots in PyIceberg?

**Passages shown to the model**

````text
[1] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
| Snapshot properties      | ✅        | https://py.iceberg.apache.org/api/#snapshot-properties                                                | Useful for correlating Dagster runs to snapshots by adding tags to snapshot. Not configurable by end-user.                                                                                                                                                                                                                                                                                                                                                                                                                                      |

[2] Features > Supported catalog backends
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports most catalog backends that are available through `pyiceberg`. See overview and configuration options [here](https://py.iceberg.apache.org/configuration/#catalogs).

[3] dbt patterns and best practices > Preventing concurrent dbt snapshots > Option 3: Manage multiple snapshot groups with Dagster components
https://docs.dagster.io/integrations/libraries/dbt/dbt-patterns
For large projects with many snapshots, you can create multiple snapshot groups while still preventing concurrency issues within each group. Create separate [Dagster components](/guides/build/components/creating-new-components/creating-and-registering-a-component) for different business domains:

```bash
# Create component for sales snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_sales

# Create component for inventory snapshots
dg scaffold defs dagster_dbt.DbtProjectComponent dbt_snapshots_inventory
```

Sales snapshots component:

Inventory snapshots component:

Configure separate [pool limits for each domain](/guides/operate/managing-concurrency/concurrency-pools#limit-the-number-of-assets-or-ops-actively-executing-across-all-runs). This approach allows snapshots from different business domains to run in parallel while preventing concurrent execution within each domain, reducing the risk of corruption while maintaining reasonable performance.

[4] Features > Configuration
https://docs.dagster.io/integrations/libraries/iceberg/features
`dagster-iceberg` supports setting configuration values using a `.pyiceberg.yaml` configuration file and environment variables. For more information, see the [PyIceberg documentation](https://py.iceberg.apache.org/configuration/#setting-configuration-values).

You may also pass your catalog configuration through use of the `IcebergCatalogConfig` object, e.g:

[5] Usage > Configuring table behavior using table properties
https://docs.dagster.io/integrations/libraries/iceberg/usage
PyIceberg tables support table properties to configure table behavior. You can find a [full list of properties in the PyIceberg documentation](https://py.iceberg.apache.org/configuration).

Use asset metadata to set table properties:

[6] Legacy snapshot configurations > Legacy snapshot configuration > Configuration reference
https://docs.getdbt.com/reference/resource-configs/snapshots-jinja-legacy
Configure your snapshot to tell dbt how to detect record changes. Snapshots are `select` statements, defined within a snapshot block in a `.sql` file (typically in your `snapshots` directory or any other directory).

The following table outlines the configurations available for snapshots:

[7] Subqueries > Correlated Subqueries
https://duckdb.org/docs/stable/sql/expressions/subqueries
All the subqueries presented here so far have been **uncorrelated** subqueries, where the subqueries themselves are entirely self-contained and can be run without the parent query. There exists a second type of subqueries called **correlated** subqueries. For correlated subqueries, the subquery uses values from the parent subquery.

Conceptually, the subqueries are run once for every single row in the parent query. Perhaps a simple way of envisioning this is that the correlated subquery is a **function** that is applied to every row in the source dataset.

For example, suppose that we want to find the minimum grade for every course. We could do that as follows:

```sql
SELECT *
FROM grades grades_parent
WHERE grade =
    (SELECT min(grade)
     FROM grades
     WHERE grades.course = grades_parent.course);
```

| grade | course |
|------:|--------|
| 7     | Math   |
| 8     | CS     |

The subquery uses a column from the parent query (`grades_parent.course`). Conceptually, we can see the subquery as a function where the correlated column is a parameter to that function:

```sql
SELECT min(grade)
FROM grades
WHERE course = ?;
```

[8] Features > PyIceberg features
https://docs.dagster.io/integrations/libraries/iceberg/features
The table below shows which PyIceberg features are currently available.

| Feature                  | Supported | Link                                                                                                  | Comment                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

[9] Code location snapshot size limits
https://docs.dagster.io/deployment/dagster-plus/management/snapshot-size-limits
When a code location is deployed, Dagster+ stores a serialized **snapshot** of its
definitions — a repository snapshot describing all of your assets, jobs, schedules,
sensors, and resources, plus a separate snapshot for each job — including the
built-in job Dagster uses to materialize your assets when a run doesn't target a
specific named job. These snapshots are what the Dagster+ UI and agents read to
display and run your definitions.

Each individual snapshot can be at most **130 MB** uncompressed.

[10] Advanced concurrency configuration > Limit concurrent runs in branch deployments (Dagster+ only) \{#branch-deployment-concurrency}
https://docs.dagster.io/guides/operate/managing-concurrency/advanced
In Dagster+, [branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments) share a set of organization-scoped concurrency settings that apply to every branch deployment in the organization:

- `max_concurrent_branch_deployment_runs`: caps the total number of concurrent runs across **all** branch deployments (default `50`).
- `max_concurrent_runs_per_branch_deployment`: caps the number of concurrent runs within an **individual** branch deployment (default no limit).
- `branch_deployment_tag_concurrency_limits`: caps the number of concurrent runs with matching run tags across **all** branch deployments.

These settings are useful for preventing branch deployments from consuming too many resources, especially when multiple developers are working simultaneously.

For details on each setting and how to edit them in the Dagster+ UI or with the `dg` CLI, see [Configuring concurrency for branch deployments](/deployment/dagster-plus/deploying-code/branch-deployments/branch-deployment-concurrency).
````

**Answer to label**

```text
For correlating Dagster runs to snapshots by adding tags to snapshot, PyIceberg features are useful [1][2].
```

LABEL: true
NOTE: 

---

## Item 62 of 63

**Question**

> How can I get query results to show big numbers with a short label like '3.14 billion'?

**Passages shown to the model**

````text
[1] Output Formats > `duckbox` Mode
https://duckdb.org/docs/stable/clients/cli/output_formats
By default, DuckDB renders query results in `duckbox` mode, which is a feature-rich ASCII-art style output format.

The duckbox mode supports the `large_number_rendering` option, which allows human-readable rendering of large numbers. It has three levels:

- `off` – All numbers are printed using regular formatting.
- `footer` (default) – Large numbers are augmented with the human-readable format. Only applies to single-row results.
- `all` - All large numbers are replaced with the human-readable format.

See the following examples:

```sql
.large_number_rendering off
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
└───────────────────┘
```

```sql
.large_number_rendering footer
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌───────────────────┐
│         x         │
│      double       │
├───────────────────┤
│ 3141592653.589793 │
│  (3.14 billion)   │
└───────────────────┘
```

```sql
.large_number_rendering all
SELECT pi() * 1_000_000_000 AS x;
```

```text
┌──────────────┐
│      x       │
│    double    │
├──────────────┤
│ 3.14 billion │
└──────────────┘
```

[2] BigQuery configurations > Labels and tags > Specifying labels
https://docs.getdbt.com/reference/resource-configs/bigquery-configs
dbt supports the specification of BigQuery labels for the tables and views that it creates. These labels can be specified using the `labels` model config.

The `labels` config can be provided in a model config, or in the `dbt_project.yml` file, as shown below.

BigQuery key-value pair entries for labels larger than 63 characters are truncated.

**Configuring labels in a model file**

```sql
{{
  config(
    materialized = "table",
    labels = {'contains_pii': 'yes', 'contains_pie': 'no'}
  )
}}

select * from {{ ref('another_model') }}
```

**Configuring labels in dbt_project.yml**

```yaml

models:
  my_project:
    snowplow:
      +labels:
        domain: clickstream
    finance:
      +labels:
        domain: finance
```

[3] 2024 dbt platform release notes > January 2024
https://docs.getdbt.com/docs/dbt-versions/2024-release-notes
- **Fix:** Support for numeric types with precision greater than 38 (like `BIGDECIMAL`) in BigQuery is now available. Previously, it was unsupported so would return an error.
- **Fix:** In some instances, large numeric dimensions were being interpreted by Tableau in scientific notation, making them hard to use. These should now be displayed as numbers as expected.
- **Fix:** We now preserve dimension values accurately instead of being inadvertently converted into strings. 
- **Fix:** Resolved issues with naming collisions in queries involving multiple derived metrics using the same metric input. Previously, this  could cause a naming collision. Input metrics are now deduplicated, ensuring each is referenced only once.
- **Fix:** Resolved warnings related to using two duplicate input measures in a derived metric. Previously, this would trigger a warning. Input measures are now deduplicated, enhancing query processing and clarity.
- **Fix:** Resolved an error where referencing an entity in a filter using the object syntax would fail. For example, `{{Entity('entity_name')}}` would fail to resolve.

[4] Loading JSON > Loading with the `COPY` Statement Using `FORMAT json`
https://duckdb.org/docs/stable/data/json/loading_json
When the `json` extension is installed, `FORMAT json` is supported for `COPY FROM`, `IMPORT DATABASE`, as well as `COPY TO` and `EXPORT DATABASE`. See the [`COPY` statement]({% link docs/current/sql/statements/copy.md %}) and the [`IMPORT` / `EXPORT` clauses]({% link docs/current/sql/statements/export.md %}).

By default, `COPY` expects newline-delimited JSON. If you prefer copying data to/from a JSON array, you can specify `ARRAY true`, e.g.,

```sql
COPY (SELECT * FROM range(5) r(i))
TO 'numbers.json' (ARRAY true);
```

will create the following file:

```json
[
	{"i":0},
	{"i":1},
	{"i":2},
	{"i":3},
	{"i":4}
]
```

This can be read back to DuckDB as follows:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (ARRAY true);
```

The format can be detected automatically like so:

```sql
CREATE TABLE numbers (i BIGINT);
COPY numbers FROM 'numbers.json' (AUTO_DETECT true);
```

We can also create a table from the auto-detected schema:

```sql
CREATE TABLE numbers AS
    FROM 'numbers.json';
```

[5] Quickstart for the dbt Semantic Layer > Define metrics and add a second semantic model > Define metrics
https://docs.getdbt.com/guides/sl-qs
measure:
        name: order_total
  - name: "order_count"
    description: "number of orders"
    type: simple
    label: "order_count"
    type_params:
      measure:
        name: order_count
  - name: large_orders
    description: "Count of orders with order total over 20."
    type: simple
    label: "Large Orders"
    type_params:
      measure:
        name: order_count
    filter: |
      {{ Metric('order_total', group_by=['order_id']) }} >=  20
  # Ratio type metric
  - name: "avg_order_value"
    label: "avg_order_value"
    description: "average value of each order"
    type: ratio
    type_params:
      numerator: 
        name: order_total
      denominator: 
        name: order_count
  # Cumulative type metrics
  - name: "cumulative_order_amount_mtd"
    label: "cumulative_order_amount_mtd"
    description: "The month to date value of all orders"
    type: cumulative
    type_params:
      measure:
        name: order_total
      cumulative_type_params:
        grain_to_date: month
  # Derived metric
  - name: "pct_of_orders_that_are_large"
    label: "pct_of_orders_that_are_large"
    description: "percent of orders that are large"
    type: derived

[6] JDBC > JDBC API > Examples > Query grouped by time
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
The following example query uses the [shorthand method](#faqs) to fetch revenue and new customers grouped by time:

```bash
select * from {{
	semantic_layer.query(metrics=['food_order_amount','order_gross_profit'], 
	group_by=['metric_time'])
	}}
```

[7] BigQuery > Connect BigQuery to > Prerequisites
https://docs.getdbt.com/docs/local/connect-data-platform/bigquery-setup
- Install [Git](https://git-scm.com/install/)
- Install [Google Cloud SDK](https://docs.cloud.google.com/sdk/docs/install-sdk)
- Use Python versions 3.13.x or older. Python 3.14 is [not supported](/faqs/Core/install-python-compatibility#python-compatibility-matrix) as yet
- Access to a GCP account BigQuery project
- Access to a Git platform repository (like GitHub, AzureDevOps, GitLab, and so on)

[8] JDBC > JDBC API > Examples > Query with a limit
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
Use the following example to query using a `limit` or `order_by` clause:

```bash
select * from {{
semantic_layer.query(metrics=['food_order_amount', 'order_gross_profit'],
  group_by=[Dimension('metric_time')],
  limit=10)
  }}
```

[9] JDBC > JDBC API > Querying the API for metadata
https://docs.getdbt.com/docs/dbt-apis/sl-jdbc
In the case when you don't want to return the full result set from a metadata call, you can paginate the results for both `semantic_layer.metrics()` and `semantic_layer.dimensions()` calls using the `page_size` and `page_number` parameters.

- `page_size`: This is an optional variable which sets the number of records per page. If left as None, there is no page limit.
- `page_number`: This is an optional variable which specifies the page number to retrieve. Defaults to `1` (first page) if not specified.

Examples:

```sql
-- Retrieves the 5th page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10, page_number=5) }}

-- Retrieves the 1st page with a page size of 10 metrics
select * from {{ semantic_layer.metrics(page_size=10) }}

-- Retrieves all metrics without pagination
select * from {{ semantic_layer.metrics() }}
```

You can use the same pagination parameters for `semantic_layer.dimensions(...)`.

You can use this example query to list all available saved queries in your dbt project.

**Command**

```bash
select * from semantic_layer.saved_queries()
```

**Output**

```bash
| NAME | DESCRIPTION | LABEL | METRICS | GROUP_BY | WHERE_FILTER |
```

[10] Result Verification > Query Labels
https://duckdb.org/docs/stable/dev/sqllogictest/result_verification
Another feature that can be used for result verification are `query labels`. These can be used to verify that different queries provide the same result. This is useful for comparing queries that are logically equivalent, but formulated differently. Query labels are provided after the connection label or sorting specifier.

Queries that have a query label do not need to have a result provided. Instead, the results of each of the queries with the same label are compared to each other. For example, the following script verifies that the queries `SELECT 42+1` and `SELECT 44-1` provide the same result:

```sql
query I nosort r43
SELECT 42+1;
----

query I nosort r43
SELECT 44-1;
----
```
````

**Answer to label**

```text
To get query results to show big numbers with a short label like '3.14 billion', you can set the `large_number_rendering` option to `footer` or `all`. For example, running `.
.large_number_rendering footer
SELECT pi() * 1_000_000_000 AS x;` will display the result with a footer label indicating the number in a more readable format. Setting it to `all` will replace all large numbers with the human-readable format.
```

LABEL: false
NOTE: 

---

## Item 63 of 63

**Question**

> How do I create an appender in Rust to insert rows into a specific table?

**Passages shown to the model**

````text
[1] Import Data > Appender
https://duckdb.org/docs/stable/clients/rust/data_import
The [Appender]({% link docs/current/data/appender.md %}) is the fastest way to insert rows generated in Rust. Create one from a `Connection` with `appender()`, passing the target table name, then push rows with `append_row()`. Each row is a parameter list built with the `params!` macro:

```rust
use duckdb::{params, Connection, Result};

fn insert_rows(conn: &Connection) -> Result<()> {
    conn.execute_batch("CREATE TABLE foo (a INTEGER, b INTEGER)")?;

    let mut app = conn.appender("foo")?;
    app.append_row(params![1, 2])?;
    app.append_row(params![3, 4])?;
    app.flush()?;
    Ok(())
}
```

To append many rows from an iterator of parameter lists in one call, use `append_rows()`:

```rust
app.append_rows([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])?;
```

Additional constructors target tables outside the default schema: `appender_to_db()` takes a schema name, and `appender_to_catalog_and_db()` takes a catalog and a schema. To append only a subset of columns, use `appender_with_columns()` (and its schema and catalog variants).

[2] Appender > Creating an Appender > Rust
https://duckdb.org/docs/stable/data/appender
Create an appender from a `Connection` with `appender()`, then push rows built with the `params!` macro:

```rust
let mut app = conn.appender("foo")?;
app.append_row(params![1, "hello"])?;
app.flush()?;
```

For more information, see the [Rust Appender API]({% link docs/current/clients/rust/data_import.md %}#appender).

[3] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
A workaround is to split the `UPDATE` into a `DELETE ... RETURNING ...` followed by an `INSERT`,
with some additional logic to (temporarily) store the result of the `DELETE`.
All statements should be run inside a transaction via `BEGIN`, and eventually `COMMIT`.

Here's an example of how that could look like in the command line client.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);

BEGIN;
CREATE TEMP TABLE tmp AS SELECT i FROM my_table;
DELETE FROM my_table;
INSERT INTO my_table SELECT i FROM tmp;
DROP TABLE tmp;
COMMIT;
```

In other clients, you might be able to fetch the result of `DELETE ... RETURNING ...`.
Then, you can use that result in a subsequent `INSERT ...` statement, or potentially make use of DuckDB's `Appender` (if available in the client).

[4] Appender > Creating an Appender
https://duckdb.org/docs/stable/data/appender
Each client creates an Appender from a connection and a target table, adds rows, and then flushes. The examples below insert into a table with an integer and a string column.

[5] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > Examples
https://duckdb.org/docs/stable/sql/statements/insert
An example using `DO UPDATE` is the following:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i | j  |
|--:|---:|
| 1 | 84 |

Rearranging columns and using `BY NAME` is also possible:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
INSERT INTO tbl (j, i)
    VALUES (168, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl
    BY NAME (SELECT 1 AS i, 336 AS j)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
SELECT * FROM tbl;
```

| i |  j  |
|--:|----:|
| 1 | 336 |

[6] Run Queries > Sending Statements
https://duckdb.org/docs/stable/clients/rust/querying
Use `execute()` for a single statement that does not return rows, such as [`INSERT`]({% link docs/current/sql/statements/insert.md %}) or [`UPDATE`]({% link docs/current/sql/statements/update.md %}). It takes the SQL and a list of parameters, and returns the number of affected rows. Pass an empty slice `[]` when there are no parameters:

```rust
conn.execute(
    "CREATE TABLE person (id INTEGER, name TEXT, data BLOB)",
    [],
)?;

let rows_changed = conn.execute(
    "INSERT INTO person (id, name) VALUES (1, 'Steven')",
    [],
)?;
```

To run several statements at once, for example a schema-setup script, use `execute_batch()`:

```rust
conn.execute_batch(
    r"CREATE SEQUENCE seq;
      CREATE TABLE person (
          id   INTEGER PRIMARY KEY DEFAULT NEXTVAL('seq'),
          name TEXT NOT NULL,
          data BLOB
      );",
)?;
```

[7] Indexes > Limitations of ART Indexes > Constraint Checking in `UPDATE` Statements
https://duckdb.org/docs/stable/sql/indexes
`UPDATE` statements on indexed columns and columns that cannot be updated in place are transformed into a `DELETE` of the original row followed by an `INSERT` of the updated row.
This rewrite has performance implications, particularly for wide tables, as entire rows are rewritten instead of only the affected columns.

Additionally, it causes the following constraint-checking limitation of `UPDATE` statements.
The same limitation exists in other DBMSs, like PostgreSQL.

In the example below, note how the number of rows exceeds DuckDB's standard vector size, which is 2048 by default.
The `UPDATE` statement is rewritten into a `DELETE`, followed by an `INSERT`.
This rewrite happens per chunk of data (2048 rows) moving through DuckDB's processing pipeline.
When updating `i = 2047` to `i = 2048`, we do not yet know that 2048 becomes 2049, and so forth.
That is because we have not yet seen that chunk.
Thus, we throw a constraint violation.

```sql
CREATE TABLE my_table (i INTEGER PRIMARY KEY);
INSERT INTO my_table SELECT range FROM range(3_000);
UPDATE my_table SET i = i + 1;
```

```console
Constraint Error:
Duplicate key "i: 2048" violates primary key constraint.
```

[8] Julia Client > Appender API
https://duckdb.org/docs/stable/clients/tertiary_clients/julia
The DuckDB Julia package also supports the [Appender API]({% link docs/current/data/appender.md %}), which is much faster than using prepared statements or individual `INSERT INTO` statements. Appends are made in row-wise format. For every column, an `append()` call should be made, after which the row should be finished by calling `flush()`. After all rows have been appended, `close()` should be used to finalize the Appender and clean up the resulting memory.

```julia
using DuckDB, DataFrames, Dates
db = DuckDB.DB()
# create a table
DBInterface.execute(db,
    "CREATE OR REPLACE TABLE data (id INTEGER PRIMARY KEY, value FLOAT, timestamp TIMESTAMP, date DATE)")
# create data to insert
len = 100
df = DataFrames.DataFrame(
        id = collect(1:len),
        value = rand(len),
        timestamp = Dates.now() + Dates.Second.(1:len),
        date = Dates.today() + Dates.Day.(1:len)
    )
# append data by row
appender = DuckDB.Appender(db, "data")
for i in eachrow(df)
    for j in i
        DuckDB.append(appender, j)
    end
    DuckDB.end_row(appender)
end
# close the appender after all rows
DuckDB.close(appender)
```

[9] Friendly SQL > Clauses
https://duckdb.org/docs/stable/sql/dialect/friendly_sql
* Creating tables and inserting data:
    * [`CREATE OR REPLACE TABLE`]({% link docs/current/sql/statements/create_table.md %}#create-or-replace): avoid `DROP TABLE IF EXISTS` statements in scripts.
    * [`CREATE TABLE ... AS SELECT` (CTAS)]({% link docs/current/sql/statements/create_table.md %}#create-table--as-select-ctas): create a new table from the output of a table without manually defining a schema.
    * [`INSERT INTO ... BY NAME`]({% link docs/current/sql/statements/insert.md %}#insert-into--by-name): this variant of the `INSERT` statement allows using column names instead of positions.
    * [`INSERT OR IGNORE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-ignore-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints.
    * [`INSERT OR REPLACE INTO ...`]({% link docs/current/sql/statements/insert.md %}#insert-or-replace-into): insert the rows that do not result in a conflict due to `UNIQUE` or `PRIMARY KEY` constraints. For those that result in a conflict, replace the columns of the existing row to the new values of the to-be-inserted row.
* Describing tables and computing statistics:

[10] INSERT Statement > `ON CONFLICT` Clause > `DO UPDATE` Clause (Upsert) > `INSERT OR REPLACE INTO`
https://duckdb.org/docs/stable/sql/statements/insert
The `INSERT OR REPLACE INTO ...` statement is a shorter syntax alternative to `INSERT INTO ... DO UPDATE SET c1 = EXCLUDED.c1, c2 = EXCLUDED.c2, ...`.
That is, it updates every column of the **existing** row to the new values of the **to-be-inserted** row.
For example, given the following input table:

```sql
CREATE TABLE tbl (i INTEGER PRIMARY KEY, j INTEGER);
INSERT INTO tbl
    VALUES (1, 42);
```

These statements are equivalent:

```sql
INSERT OR REPLACE INTO tbl
    VALUES (1, 84);
INSERT INTO tbl
    VALUES (1, 84)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl (j, i)
    VALUES (84, 1)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
INSERT INTO tbl BY NAME
    (SELECT 84 AS j, 1 AS i)
    ON CONFLICT DO UPDATE SET j = EXCLUDED.j;
```
````

**Answer to label**

```text
The documentation provided does not answer this question.
```

LABEL: false
NOTE: 
