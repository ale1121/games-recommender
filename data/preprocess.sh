cd "$(dirname "$0")"

echo "\n--- Clean dataset ---\n"
python3 scripts/clean_dataset.py

echo "\n--- Process tags ---\n"
python3 scripts/process_tags.py

echo "\n--- Sample dataset ---\n"
python3 scripts/sample_dataset.py

echo "\n--- Clean up ---\n"
rm -rf cleaned
rm dataset-clean.duckdb
rm dataset-sample.duckdb
