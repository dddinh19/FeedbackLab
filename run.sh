#!/bin/sh
set -eu
cd "$(dirname "$0")"
PYTHON="${FEEDBACKLAB_PYTHON:-${NEW_DIRECTION_PYTHON:-.venv/bin/python}}"
if [ ! -x "$PYTHON" ]; then
  echo 'Create the Python environment described in README.md first.' >&2
  exit 1
fi
# Accept commands copied from the earlier portfolio.
if [ "${1:-}" = feedback ]; then shift; fi
command="${1:-help}"
if [ "$#" -gt 0 ]; then shift; fi
case "$command" in
  demo)
    if [ "${1:-}" = --quick ]; then
      shift
      set -- --n 3000 --repeats 20 "$@"
    fi
    exec "$PYTHON" -m FeedbackLab.main demo "$@" ;;
  power|estimate) exec "$PYTHON" -m FeedbackLab.main "$command" "$@" ;;
  obd) exec "$PYTHON" -m FeedbackLab.obd_benchmark "$@" ;;
  test) exec "$PYTHON" -m unittest discover -s tests -v "$@" ;;
  -h|--help|help) echo 'Usage: ./run.sh {demo [--quick]|power|estimate|obd|test} [options]' ;;
  *) echo "Unknown command $command. Run ./run.sh --help." >&2; exit 2 ;;
esac
