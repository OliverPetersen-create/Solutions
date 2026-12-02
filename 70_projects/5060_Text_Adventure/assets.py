from PyQt6.QtGui import *
import os

assets = {}

def loadAssets(path):
	assets.clear()
	for (dirpath, dirnames, filenames) in os.walk(path):
		if len(filenames) > 0:
			asset = {}
			path_name = dirpath.split("\\")[-1]
			for filename in filenames:
				asset[filename] = Asset(os.path.join(dirpath, filename), path_name, filename)
			assets[path_name] = asset

class Asset:

	def __init__(self, asset, directory, filename, path=None):
		self.directory = directory
		self.filename = filename
		self.asset = asset if path is None else path
		self.pixmap = QPixmap(asset)
