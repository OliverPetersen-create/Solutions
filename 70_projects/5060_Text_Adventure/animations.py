from assets import Asset
from PyQt6.QtWidgets import QLabel

class Animation(QLabel):
	current_animations = []

	def __init__(self, asset: Asset):
		super(Animation, self).__init__()
		self.asset = asset
		self.pause = False
		self.MAX_TICKS = 0
		self.current_tick = self.MAX_TICKS
		self.current_frame = 0

		if not isinstance(self, Spritesheet):
			Animation.current_animations.append(self)

	def tick(self):
		self.current_tick -= 1
		if self.current_tick < 0:
			self.current_tick = self.MAX_TICKS
			self.progress_animation()

	def __del__(self):
		Animation.current_animations.remove(self)

	def progress_animation(self):
		pass

	@staticmethod
	def startAnimations():
		pass


class Spritesheet(Animation):

	def __init__(self, asset: Asset):
		super(Spritesheet, self).__init__(asset)
		self.hide()
