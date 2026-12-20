import time

from Live import Recorder
import sys
from PyQt6 import QtGui, QtCore
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QApplication, QMainWindow
import numpy as np

radius = 30
circle_color = QtGui.QColor(52, 195, 235, 255)
outer_circle_color = QtGui.QColor(100, 161, 227, 50)
background_color = QtGui.QColor(255, 255, 255)
distance_outer_inner = 10 # distance between circle and outer circle
starting_offset_x = radius
starting_offset_y = radius
step_x = radius * 40 # how far each space press moves the circle (x)
step_y = radius * 40 # how far each space press moves the circle (y)
touch_count = 3 # how many times the touch should be recorded

POST = 0.6

class MainWindow(QMainWindow):
    def __init__(self, recorder):
        super().__init__()

        self.click = -1
        self.setWindowTitle("My App")
        self.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()

        self.pos_x = starting_offset_x
        self.pos_y = starting_offset_y

        self.w = 0
        self.h = 0
        self.rec = recorder
        self.samples = []

    def paint_circle(self, event, center_x, center_y, radius, color):
        self.painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.painter.setBrush(background_color)
        self.painter.drawRect(event.rect())

        self.painter.setBrush(color)
        center = QPointF(center_x, center_y)
        self.painter.drawEllipse(center, radius, radius)
        self.painter.drawEllipse(center, radius-distance_outer_inner, radius-distance_outer_inner)

    def move_circle(self, new_centerx, new_centery):
        self.pos_x = new_centerx
        self.pos_y = new_centery
        self.update()

    def paintEvent(self, event):
        self.painter = QPainter(self)
        self.paint_circle(event=event, center_x = self.pos_x, center_y = self.pos_y, radius = radius, color = circle_color)
        self.painter.end()

    def keyPressEvent(self, event):
        if event.key() != QtCore.Qt.Key.Key_Space or event.isAutoRepeat():
            return

        t = time.perf_counter()
        label = (self.pos_x / self.w, self.pos_y / self.h)
        QtCore.QTimer.singleShot(int(POST * 1000) + 100,
                                 lambda: self.save(t + POST, label))

        self.click += 1
        if self.click % touch_count != touch_count - 1:
            return

        next_x = self.pos_x + step_x
        if next_x > self.w - radius:
            next_x = starting_offset_x
            next_y = self.pos_y + step_y
            if next_y > self.h - radius:
                QtCore.QTimer.singleShot(int(POST * 1000) + 200, self.end)
                return
            self.pos_y = next_y
        self.move_circle(next_x, self.pos_y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.w = self.width()
        self.h = self.height()

    def end(self):
        X = np.stack([s[0] for s in self.samples])
        Y = np.array([s[1] for s in self.samples], dtype=np.float32)
        np.savez("taps.npz", X=X, Y=Y)
        QApplication.quit()

    def save(self, t_end, pos):
        win = self.rec.window(t_end)
        if win is not None:
            self.samples.append((win, pos))


if __name__ == "__main__":
    print("START")
    app = QApplication(sys.argv)
    rec = Recorder()
    window = MainWindow(rec)

    try:
        window.show()
        print("window on")
        sys.exit(app.exec())
    finally:
        rec.on_close()
        print("window off")

