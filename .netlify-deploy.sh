#!/bin/sh
# Netlify-credits besparen: elke deploy kost 15 credits.
# Netlify bouwt alleen bij de nachtelijke deploy (.github/workflows/nachtdeploy.yml)
# of als het commitbericht [deploy] bevat (voor spoedgevallen).
# Exit 0 = bouwen overslaan (kost niets), exit 1 = wel bouwen.
case "$(git log -1 --pretty=%B 2>/dev/null)" in
  *"[deploy]"*) exit 1 ;;
esac
exit 0
