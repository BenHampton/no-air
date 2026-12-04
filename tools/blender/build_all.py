"""Rebuild every asset: blender --background --python tools/blender/build_all.py"""
import glob
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, HERE)
import common  # noqa: E402

if os.path.exists(common.MANIFEST):
    os.remove(common.MANIFEST)  # drop entries of deleted assets

for category in common.CATEGORIES:
    for path in sorted(glob.glob(os.path.join(HERE, category, "*.py"))):
        spec = importlib.util.spec_from_file_location("asset_" + os.path.basename(path)[:-3], path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        common.run(path, module.build, module.META)
