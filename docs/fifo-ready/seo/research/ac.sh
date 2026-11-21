while IFS= read -r q; do
  r=$(curl -s -m 8 -G "https://suggestqueries.google.com/complete/search" --data-urlencode "client=firefox" --data-urlencode "hl=en-AU" --data-urlencode "gl=au" --data-urlencode "q=$q")
  echo "## $q"; echo "$r" | python3 -c 'import sys,json
try:
  d=json.load(sys.stdin); [print("-",s) for s in d[1]]
except Exception as e: print("ERR",e)'
done
