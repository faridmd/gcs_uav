#!/usr/bin/env python3
import sys
import rospy
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel,
    QVBoxLayout, QHBoxLayout, QFrame, QMessageBox
)
from mavros_msgs.srv import CommandBool, SetMode


class GCSUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple GCS - UAV")

        rospy.init_node('gcs_ui_node', anonymous=True)

        rospy.wait_for_service('/mavros/cmd/arming')
        rospy.wait_for_service('/mavros/set_mode')

        self.arm_client = rospy.ServiceProxy('/mavros/cmd/arming', CommandBool)
        self.mode_client = rospy.ServiceProxy('/mavros/set_mode', SetMode)

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        # ===================== STYLE =====================
        button_style = """
        QPushButton {
            background-color: #2c3e50;
            color: white;
            border-radius: 8px;
            padding: 8px;
        }
        QPushButton:hover {
            background-color: #34495e;
        }
        QPushButton:pressed {
            background-color: #1abc9c;
        }
        """

        # ===================== TOP =====================
        top_layout = QHBoxLayout()

        left_panel = QFrame()
        left_panel.setFrameShape(QFrame.Box)
        left_layout = QVBoxLayout()
        left_layout.addWidget(QLabel("Mission Info (Dummy)"))
        left_panel.setLayout(left_layout)

        center_panel = QFrame()
        center_panel.setFrameShape(QFrame.Box)
        center_layout = QVBoxLayout()

        center_layout.addWidget(QLabel("Vehicle Status"))

        self.status = QLabel("Status: Ready")
        self.mode_label = QLabel("Mode: -")
        self.arm_label = QLabel("Armed: -")

        center_layout.addWidget(self.status)
        center_layout.addWidget(self.mode_label)
        center_layout.addWidget(self.arm_label)

        center_panel.setLayout(center_layout)

        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Box)
        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("Map View (Dummy)"))
        right_panel.setLayout(right_layout)

        top_layout.addWidget(left_panel, 2)
        top_layout.addWidget(center_panel, 1)
        top_layout.addWidget(right_panel, 3)

        # ===================== BUTTON =====================
        bottom_layout = QHBoxLayout()

        self.btn_mode = QPushButton("Set GUIDED Mode")
        self.btn_arm = QPushButton("Arming")

        self.btn_mode.setStyleSheet(button_style)
        self.btn_arm.setStyleSheet(button_style)

        bottom_layout.addWidget(self.btn_mode)
        bottom_layout.addWidget(self.btn_arm)

        main_layout.addLayout(top_layout)
        main_layout.addLayout(bottom_layout)
        self.setLayout(main_layout)

        # CONNECT
        self.btn_mode.clicked.connect(self.confirm_mode)
        self.btn_arm.clicked.connect(self.confirm_arm)

    # ===================== CONFIRMATION =====================
    def confirm_arm(self):
        reply = QMessageBox.question(
            self,
            "Confirm Arming",
            "Yakin mau ARM drone?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.arm()

    def confirm_mode(self):
        reply = QMessageBox.question(
            self,
            "Confirm Mode Change",
            "Ganti ke mode GUIDED?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.set_mode()

    # ===================== ROS FUNCTION =====================
    def arm(self):
        try:
            res = self.arm_client(True)
            if res.success:
                self.status.setText("Armed ✅")
                self.arm_label.setText("Armed: True")
            else:
                self.status.setText("Failed Arming ❌")
        except rospy.ServiceException as e:
            self.status.setText(f"Error: {e}")

    def set_mode(self):
        try:
            res = self.mode_client(custom_mode="GUIDED")
            if res.mode_sent:
                self.status.setText("Mode GUIDED Set ✅")
                self.mode_label.setText("Mode: GUIDED")
            else:
                self.status.setText("Failed Set Mode ❌")
        except rospy.ServiceException as e:
            self.status.setText(f"Error: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GCSUI()
    window.show()
    sys.exit(app.exec_())
