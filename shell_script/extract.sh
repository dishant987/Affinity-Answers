#!/bin/bash

# ---------------- TIMER FUNCTION ----------------
show_timer() {
    start_time=$1
    message=$2
    pid=$3

    while kill -0 "$pid" 2>/dev/null; do
        now=$(date +%s)
        elapsed=$((now - start_time))
        printf "\r$message... %02d sec" "$elapsed"
        sleep 1
    done

    now=$(date +%s)
    elapsed=$((now - start_time))
    printf "\r$message completed in %02d sec\n" "$elapsed"
}

# ---------------- DOWNLOAD ----------------
url="https://portal.amfiindia.com/spages/NAVAll.txt"
tsvOut="nav.tsv"
jsonOut="nav.json"

curl -L -A "Mozilla/5.0" -s "$url" -o nav.txt


# ----------------------------------------------------
#                 TSV CREATION (ONLY 2 FIELDS)
# ----------------------------------------------------
start=$(date +%s)
(
    echo -e "Scheme Name\tNet Asset Value" > "$tsvOut"

    while IFS= read -r line; do
        trim="$(echo "$line" | sed 's/^[ \t]*//;s/[ \t]*$//')"
        trim="${trim//$'\r'/}"

        if [[ -z "$trim" || ! "$trim" =~ ^[0-9] ]]; then
            continue
        fi

        IFS=';' read -r schemeCode isinGrowth isinReinv schemeName nav date <<< "$trim"

        echo -e "${schemeName}\t${nav}" >> "$tsvOut"

    done < nav.txt
) &
pid=$!
show_timer "$start" "Creating TSV file" "$pid"


# ----------------------------------------------------
#                JSON CREATION (ONLY 2 FIELDS)
# ----------------------------------------------------
start=$(date +%s)
(
    echo "[" > "$jsonOut"
    first=true

    while IFS= read -r line; do
        trim="$(echo "$line" | sed 's/^[ \t]*//;s/[ \t]*$//')"
        trim="${trim//$'\r'/}"

        if [[ -z "$trim" || ! "$trim" =~ ^[0-9] ]]; then
            continue
        fi

        IFS=';' read -r schemeCode isinGrowth isinReinv schemeName nav date <<< "$trim"

        if [ "$first" = true ]; then
            first=false
        else
            echo "," >> "$jsonOut"
        fi

        cat <<EOF >> "$jsonOut"
  {
    "SchemeName": "$schemeName",
    "NetAssetValue": "$nav"
  }
EOF

    done < nav.txt

    echo "]" >> "$jsonOut"
) &
pid=$!
show_timer "$start" "Creating JSON file" "$pid"


echo ""
echo "TSV saved as $tsvOut"
echo "JSON saved as $jsonOut"
