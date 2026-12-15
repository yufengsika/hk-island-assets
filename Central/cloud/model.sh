#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
python -Bu cloud/resources.py "$1"
run() {
  echo "::group::Blender $*"
  if ! xvfb-run -a python -Bu "$@" >"$RUNNER_TEMP/log" 2>&1; then tail -68 "$RUNNER_TEMP/log"; exit 1; fi
  tail -6 "$RUNNER_TEMP/log" | cut -c1-380
  echo '::endgroup::'
}
case "$1" in
 marine)
   run marine/build_marine.py
   python marine/verify_game.py
   node marine/validate_glb.cjs marine/Marine{,_web}.glb
   ;;
 traffic)
   run traffic/build_traffic.py
   node traffic/check.mjs
   node marine/validate_glb.cjs traffic/Traffic.glb
   ;;
 hero)
   run hero/build_hero.py
   run hero/build_hero.py --web
   run hero/build_crowd.py
   node marine/validate_glb.cjs hero/*.glb
   ;;
 cab)
   run cab/src/build_taxi.py
   node cab/src/check_taxi.mjs
   node marine/validate_glb.cjs cab/build/Taxi_web.glb
   ;;
 vendors)
   python vendors/check_plan.py
   run vendors/build_vending.py
   node vendors/validate_glb.cjs vendors/*.glb
   ;;
 office)
   run office/build_office.py --out office
   node marine/validate_glb.cjs office/Office_web.glb
   ;;
 *) exit 2;;
esac
mkdir -p delivery
find "$1" -type f \( -name '*.glb' -o -name '*.blend' -o -name '*.json' \) ! -name '*raw*' -exec cp --parents '{}' delivery/ \;
du -ah delivery | tail -28
