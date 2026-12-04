import time

from PyQt6.QtCore import pyqtSlot, QRunnable

import map


def startThreads():
	animations = AnimationWorker()
	map.MainWindow.inst.threadpool.start(animations)

class AnimationWorker(QRunnable):

	@pyqtSlot()
	def run(self):
		while True:
			for animation in map.Animation.current_animations:
				if animation.pause:
					continue
				animation.tick()

			time.sleep(0.05)