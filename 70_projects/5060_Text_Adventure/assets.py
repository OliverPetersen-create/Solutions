from PyQt6.QtGui import *
import os

assets = {}
animation_options = {
	"chest.png": {"frames": 5, "x": 210, "y": 159, "max_ticks": 5},
	"campfire.png": {"frames": 18, "x": 91, "y": 169, "max_ticks": 2}
}

def loadAssets(path):
	assets.clear()

	for (dirpath, dirnames, filenames) in os.walk(path):
		if len(filenames) > 0:
			asset = {}
			path_name = dirpath.split("\\")
			for filename in filenames:
				asset[filename] = Asset(os.path.join(dirpath, filename), path_name[1], path_name[-1], filename)
			if not assets.get(path_name[1], False):
				assets[path_name[1]] = {path_name[-1]: asset}
			else:
				assets[path_name[1]][path_name[-1]] = asset

class Asset:

	def __init__(self, asset, type_, directory, filename, path=None):
		self.type = type_
		self.directory = directory
		self.filename = filename
		self.asset = asset if path is None else path
		self.pixmap = QPixmap(asset)
