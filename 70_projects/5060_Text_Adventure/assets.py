from PyQt6.QtGui import QPixmap
import os

assets = {}

def loadAssets(path):
	for (dirpath, dirnames, filenames) in os.walk(path):
		if len(filenames) > 0:
			asset = {}
			for filename in filenames:
				asset[filename] = Asset(os.path.join(dirpath, filename))
			assets[dirpath.split("\\")[-1]] = asset

class Asset:

	def __init__(self, asset):
		self.asset = asset
		self.pixmap = QPixmap(asset)

#
# class AssetType:
# 	TILE = 0
#
# class Asset:
# 	pass
#
# class Test1(Asset):
#
# 	def __init__(self, asset):
# 		self.type = AssetType.TILE
# 		self.pixmap = asset
#
# 	def getPixmap(self) -> QPixmap:
# 		return self.pixmap
