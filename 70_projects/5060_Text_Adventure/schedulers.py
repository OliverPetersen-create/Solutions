import time

from PyQt6.QtCore import pyqtSlot, QRunnable

import map


def startThreads():
	animations = AnimationWorker()
	logic = LogicWorker()
	map.MainWindow.inst.threadpool.start(animations)
	map.MainWindow.inst.threadpool.start(logic)

class AnimationWorker(QRunnable):

	@pyqtSlot()
	def run(self):
		while True:
			for animation in map.Animation.current_animations:
				if animation.pause:
					continue
				animation.tick()

			time.sleep(0.05)

class LogicWorker(QRunnable):

	@pyqtSlot()
	def run(self):
		while True:
			for logic in map.Logic.current_ticks:
				if logic.pause:
					continue
				logic.tick()

			time.sleep(0.01)