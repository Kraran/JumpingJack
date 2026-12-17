import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import importlib.util
import json
from pathlib import Path
import unittest
from jumpingjack import world_assets

ROOT=Path(__file__).resolve().parents[1]


class WorldImagePlanTests(unittest.TestCase):
    def test_each_world_plan_lists_the_images_its_lot_reads(self):
        spec=importlib.util.spec_from_file_location('world_image_plan',ROOT/'tools'/'world_image_plan.py')
        tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
        saved=json.loads((ROOT/'assets'/world_assets.IMAGE_PLAN).read_text(encoding='utf-8'))
        self.assertEqual(saved,tool.compute_plans(),'run python tools/world_image_plan.py')


if __name__=='__main__':unittest.main()
