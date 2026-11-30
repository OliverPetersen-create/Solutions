from PyQt6.QtGui import QPixmap
import os

assets = []

def loadAssets(path):
	for (dirpath, dirnames, filenames) in os.walk(path):
		if len(filenames) > 0:
			# pix_files = []
			for filename in filenames:
				assets.append(QPixmap(os.path.join(dirpath, filename)))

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
