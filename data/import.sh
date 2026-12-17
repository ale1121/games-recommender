ENGINE=docker

if [[ "$1" == "--podman" ]]; then
    ENGINE="podman"
fi

cd "$(dirname "$0")"

printf "\n--- Import dataset to gorse ---\n"
python3 import/gorse_import.py
sleep 3
"$ENGINE" compose restart gorse

printf "\n--- Import dataset to DB ---\n"
python3 import/db_import.py
