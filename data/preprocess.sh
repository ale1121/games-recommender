cd "$(dirname "$0")"

printf "\n--- Clean dataset ---\n"
python3 preprocess/clean_dataset.py

printf "\n--- Process tags ---\n"
python3 preprocess/process_tags.py

printf "\n--- Sample dataset ---\n"
python3 preprocess/sample_dataset.py

printf "\n--- Clean up ---\n"
rm -rf cleaned
rm dataset-clean.duckdb
rm dataset-sample.duckdb
