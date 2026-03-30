import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QLabel, QComboBox, QPushButton, QLineEdit, QMessageBox,
    QSlider, QGroupBox, QFormLayout
)
from PyQt5.QtCore import QTimer, Qt
from voyager_plot import VoyagerPlot
from Voyager_data import VOYAGER_EVENTS, get_position_and_velocity, speed_km_s, heliocentric_distance, simulate_future

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🚀 Voyager 1 Advanced Tracker & Simulator")
        self.setMinimumSize(1200, 700)
        self.dark_mode = True

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QHBoxLayout()
        central_widget.setLayout(layout)

        # === Plot Area ===
        self.plot_widget = VoyagerPlot(self)
        layout.addWidget(self.plot_widget, 2)

        # === Right Control Panel ===
        right_panel = QVBoxLayout()

        # View selector
        self.view_selector = QComboBox()
        self.view_selector.addItems(["3D View", "2D View"])
        self.view_selector.currentIndexChanged.connect(self.change_view)

        self.theme_btn = QPushButton("🌙 Dark Mode")
        self.theme_btn.clicked.connect(self.toggle_theme)

        # === Event List ===
        event_group = QGroupBox("Mission Events")
        event_layout = QVBoxLayout()
        self.event_list = QListWidget()
        for e in VOYAGER_EVENTS:
            self.event_list.addItem(f"{e['year']} - {e['event']}")
        self.event_list.itemClicked.connect(self.event_selected)
        event_layout.addWidget(self.event_list)
        event_group.setLayout(event_layout)

        # === Animation Controls ===
        anim_group = QGroupBox("Animation")
        anim_layout = QHBoxLayout()
        self.start_btn = QPushButton("▶ Start")
        self.stop_btn = QPushButton("⏸ Pause")
        self.reset_btn = QPushButton("⏮ Reset")
        self.start_btn.clicked.connect(self.start_animation)
        self.stop_btn.clicked.connect(self.stop_animation)
        self.reset_btn.clicked.connect(self.reset_animation)
        anim_layout.addWidget(self.start_btn)
        anim_layout.addWidget(self.stop_btn)
        anim_layout.addWidget(self.reset_btn)
        anim_group.setLayout(anim_layout)

        # === Search ===
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter Year (e.g., 2035 for future)")
        self.search_btn = QPushButton("🔍 Search Year")
        self.search_btn.clicked.connect(self.search_year)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)

        # === Advanced Stats ===
        self.stats_label = QLabel("Advanced Tracking Stats\nLoading...")
        self.stats_label.setWordWrap(True)

        # === Simulation Controls ===
        sim_group = QGroupBox("🚀 Simulation")
        sim_layout = QFormLayout()

        self.scenario_combo = QComboBox()
        self.scenario_combo.addItems(["Historical", "Nominal Projection", "Perturbed", "High Speed"])
        self.scenario_combo.currentTextChanged.connect(self.apply_scenario)
        sim_layout.addRow("Scenario:", self.scenario_combo)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(50, 200)
        self.speed_slider.setValue(100)
        self.speed_slider.valueChanged.connect(self.update_speed_factor)
        sim_layout.addRow("Speed Factor:", self.speed_slider)

        self.noise_slider = QSlider(Qt.Horizontal)
        self.noise_slider.setRange(0, 10)
        self.noise_slider.setValue(0)
        self.noise_slider.valueChanged.connect(self.update_noise)
        sim_layout.addRow("Perturbation (%):", self.noise_slider)

        self.ahead_slider = QSlider(Qt.Horizontal)
        self.ahead_slider.setRange(5, 25)
        self.ahead_slider.setValue(10)
        self.ahead_slider.valueChanged.connect(self.update_years_ahead)
        sim_layout.addRow("Predict Years:", self.ahead_slider)

        self.sim_predict_btn = QPushButton("Predict Future")
        self.sim_predict_btn.clicked.connect(self.predict_future)
        sim_layout.addRow(self.sim_predict_btn)

        self.sim_reset_btn = QPushButton("Reset Sim")
        self.sim_reset_btn.clicked.connect(self.reset_simulation)
        sim_layout.addRow(self.sim_reset_btn)

        sim_group.setLayout(sim_layout)

        # Add to right panel
        right_panel.addWidget(QLabel("View Mode:"))
        right_panel.addWidget(self.view_selector)
        right_panel.addWidget(self.theme_btn)
        right_panel.addWidget(event_group)
        right_panel.addWidget(anim_group)
        right_panel.addLayout(search_layout)
        right_panel.addWidget(QLabel("📊 Live Stats:"))
        right_panel.addWidget(self.stats_label)
        right_panel.addWidget(sim_group)
        right_panel.addStretch()

        layout.addLayout(right_panel, 1)

        # Timer for animation
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_voyager)
        self.timer.start(200)

        self.apply_theme()

    def apply_scenario(self):
        scenario = self.scenario_combo.currentText()
        if scenario == "Nominal Projection":
            self.speed_slider.setValue(100)
            self.noise_slider.setValue(0)
            self.ahead_slider.setValue(15)
        elif scenario == "Perturbed":
            self.speed_slider.setValue(100)
            self.noise_slider.setValue(5)
            self.ahead_slider.setValue(10)
        elif scenario == "High Speed":
            self.speed_slider.setValue(150)
            self.noise_slider.setValue(2)
            self.ahead_slider.setValue(20)
        self.update_simulation_params()

    def update_speed_factor(self):
        self.update_simulation_params()
    def update_noise(self):
        self.update_simulation_params()
    def update_years_ahead(self):
        self.update_simulation_params()

    def update_simulation_params(self):
        speed_factor = self.speed_slider.value() / 100.0
        noise_std = self.noise_slider.value() / 1000.0  # 0-0.01
        years_ahead = self.ahead_slider.value()
        self.plot_widget.update_simulation(speed_factor, noise_std, years_ahead)

    def predict_future(self):
        self.plot_widget.update_simulation()
        self.stats_label.setText(self.stats_label.text() + "\n✅ Future path simulated!")

    def reset_simulation(self):
        self.speed_slider.setValue(100)
        self.noise_slider.setValue(0)
        self.ahead_slider.setValue(10)
        self.scenario_combo.setCurrentIndex(0)
        self.plot_widget.update_simulation()

    # === Animation ===
    def start_animation(self): 
        self.timer.start(200)
    def stop_animation(self): 
        self.timer.stop()
    def reset_animation(self):
        self.plot_widget.current_year = 1977.0
        self.plot_widget.update_simulation()
        self.animate_voyager()

    def animate_voyager(self):
        try:
            self.plot_widget.animate_voyager()
            stats = self.plot_widget.get_current_stats()
            self.update_stats_display(stats)
        except Exception as e:
            print(f"Animation error: {e}")

    def update_stats_display(self, stats):
        pos_str = f"({stats['position'][0]:.2e}, {stats['position'][1]:.2e}, {stats['position'][2]:.2e}) km"
        vel_norm = np.linalg.norm(stats['velocity_km_year'])
        self.stats_label.setText(
            f"📅 Year: {stats['year']:.1f}\n"
            f"📍 Position: {pos_str}\n"
            f"🚀 Speed: {stats['speed_km_s']:.2f} km/s\n"
            f"🌞 Heliocentric: {stats['heliocentric_dist_au']:.2f} AU\n"
            f"📈 Velocity: {vel_norm:.2e} km/yr\n"
            f"⚙️ Speed Factor: {self.plot_widget.speed_factor:.2f}, Noise: {self.plot_widget.noise_std:.3f}"
        )

    # === Search ===
    def search_year(self):
        year_text = self.search_input.text().strip()
        if not year_text.replace('.','').isdigit():
            QMessageBox.warning(self, "Invalid", "Enter valid year.")
            return
        year = float(year_text)
        pos, vel = get_position_and_velocity(year)
        speed = speed_km_s(vel)
        dist_au = heliocentric_distance(pos)
        self.plot_widget.show_event(year)
        self.stats_label.setText(
            f"🔍 Searched {year}:\n"
            f"Pos: ({pos[0]:.2e}, {pos[1]:.2e}, {pos[2]:.2e}) km\n"
            f"Speed: {speed:.2f} km/s\n"
            f"Dist: {dist_au:.2f} AU"
        )
        QMessageBox.information(self, f"Voyager @ {int(year)}", 
            f"Position: {pos}\nSpeed: {speed:.2f} km/s\nHelio Dist: {dist_au:.2f} AU")

    def event_selected(self, item):
        year = float(item.text().split(" - ")[0])
        self.plot_widget.show_event(year)
        stats = self.plot_widget.get_current_stats()
        self.update_stats_display(stats)

    def change_view(self):
        mode = "3D" if self.view_selector.currentText() == "3D View" else "2D"
        self.plot_widget.set_mode(mode)

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.plot_widget.set_theme(self.dark_mode)
        self.apply_theme()

    def apply_theme(self):
        if self.dark_mode:
            css = """
                QMainWindow, QWidget { background-color: #121212; color: #ffffff; }
                QGroupBox { font-weight: bold; border: 1px solid #333; border-radius: 6px; margin-top: 1ex; }
                QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #ffffff; }
                QListWidget, QLineEdit, QComboBox { background-color: #1e1e1e; color: #ffffff; border: 1px solid #333; border-radius: 6px; padding: 4px; }
                QPushButton { background-color: #2d89ef; color: white; border-radius: 8px; padding: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #1d6edb; }
                QSlider::groove:horizontal { border: 1px solid #333; height: 8px; background: #1e1e1e; margin: 2px 0; border-radius: 4px; }
                QSlider::handle:horizontal { background: #2d89ef; border: 1px solid #2d89ef; width: 18px; margin: -2px 0; border-radius: 9px; }
                QLabel { color: #e0e0e0; }
            """
            self.theme_btn.setText("☀ Light Mode")
        else:
            css = """
                QMainWindow, QWidget { background-color: #f2f2f2; color: #000000; }
                QGroupBox { font-weight: bold; border: 1px solid #aaa; border-radius: 6px; margin-top: 1ex; }
                QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #000000; }
                QListWidget, QLineEdit, QComboBox { background-color: #ffffff; color: #000000; border: 1px solid #aaa; border-radius: 6px; padding: 4px; }
                QPushButton { background-color: #0078d4; color: white; border-radius: 8px; padding: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #005a9e; }
                QSlider::groove:horizontal { border: 1px solid #aaa; height: 8px; background: #ddd; margin: 2px 0; border-radius: 4px; }
                QSlider::handle:horizontal { background: #0078d4; border: 1px solid #0078d4; width: 18px; margin: -2px 0; border-radius: 9px; }
                QLabel { color: #202020; }
            """
            self.theme_btn.setText("🌙 Dark Mode")
        self.setStyleSheet(css)
