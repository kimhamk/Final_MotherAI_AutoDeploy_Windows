
#!/bin/bash
echo "Vérification des composants essentiels..."
missing=0
for f in mother_dashboard/app.py mini_universe/universe.py mother_ai/engine.py; do
  if [ ! -f "$f" ]; then
    echo "MANQUANT: $f"
    missing=$((missing+1))
  else
    echo "OK: $f"
  fi
done
echo "Total manquants: $missing"
if [ "$missing" -ne 0 ]; then
  echo "Intégrité compromise."
else
  echo "Tout est présent."
fi
