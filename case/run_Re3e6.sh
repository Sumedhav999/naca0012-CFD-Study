#!/bin/bash
for A in 0 2 4 6 8 10 12; do
  ./setAoA.sh $A
  foamRun > log.AoA$A 2>&1
  mkdir -p results_Re3e6/AoA$A
  foamPostProcess -solver incompressibleFluid -func yPlus -latestTime > results_Re3e6/AoA$A/log.yPlus 2>&1
  mv log.AoA$A postProcessing results_Re3e6/AoA$A/
  foamListTimes -rm
done
echo "ALL DONE"
