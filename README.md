# CSV Sales Risk Workload

This standard-library job transforms sales rows and runs a CPU-intensive,
deterministic scenario analysis for each one. The input CSV must have a header
with `product`, `price`, and `quantity` columns. The output contains `product`,
`revenue`, `estimated_profit`, and `loss_probability`. The latter two fields
are synthetic estimates for demonstration purposes, not financial advice.

```sh
JOB_INPUT_PATH=/path/to/input.csv JOB_OUTPUT_PATH=/path/to/output.csv python transform.py
```

Each row is processed independently using a seed derived from its values. CSVs
can be split at record boundaries into separate files, each with a header, and
processed concurrently in separate processes or containers. Use the same
`JOB_SCENARIOS` setting for every chunk. Combining outputs in input order,
keeping only the first header, reproduces the single-process output. Use a CSV
parser to split files because quoted fields can contain newlines. The script
itself processes one input file in one process.

`JOB_SCENARIOS` controls the number of scenarios per row (default: 64). Set it
to a positive integer to increase or decrease the amount of computation:

```sh
JOB_SCENARIOS=512 JOB_INPUT_PATH=/path/to/input.csv JOB_OUTPUT_PATH=/path/to/output.csv python transform.py
```

Runtime depends primarily on row count, scenario count, and available CPU, not
file size alone. For a particular dataset and machine, time a representative
sample and adjust `JOB_SCENARIOS` approximately in proportion to the desired
runtime. Parallel processes will reduce elapsed time when CPU capacity is
available.

To run in Docker, mount a directory containing the input and an output location
writable by the container's `nobody` user:

```sh
docker build -t csv-sales-workload .
docker run --rm -v /path/to/data:/data -e JOB_INPUT_PATH=/data/input.csv -e JOB_OUTPUT_PATH=/data/output.csv csv-sales-workload
```

Run the tests with `python -m unittest`.
