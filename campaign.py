"""Playable campaign bounds and shared level configuration (no rendering)."""
import desert_level
import temple_level
import tower_level
import greece_levels
import bavaria_levels
import new_york_levels
import hollywood_levels

LAST_LEVEL=20
PLAYABLE_LEVELS=range(1,LAST_LEVEL+1)
CONFIGS={2:desert_level,3:temple_level,4:tower_level,**greece_levels.LEVELS,**bavaria_levels.LEVELS,**new_york_levels.LEVELS,**hollywood_levels.LEVELS}
TOWERS={4:tower_level,12:bavaria_levels.LEVELS[12],16:new_york_levels.LEVELS[16]}
TERRACED={8,10,20}
