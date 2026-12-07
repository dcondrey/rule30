#!/bin/bash
cd "$(dirname "$0")"; echo "$1 $2 $(./moc file $3 2097152 | tail -1 | cut -d' ' -f2)"
