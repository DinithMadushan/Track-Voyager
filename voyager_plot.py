import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
import matplotlib.image as mpimg
from Voyager_data import VOYAGER_EVENTS, YEARS, COORDS, get_position_and_velocity, simulate_future, heliocentric_distance, speed_km_s

class VoyagerPlot(FigureCanvas):
    def __init__(self, parent=None, mode="3D", display_points=15, dark_mode=True):
        self.mode = mode
        self.display_points = display_points
        self.dark_mode = dark_mode

        # Simulation parameters
        self.speed_factor = 1.0
        self.noise_std = 0.0
        self.years_ahead = 10
        self.current_year = 1977.0
        self.pred_path = None
        self.velocity = np.zeros(3)

        fig = Figure(figsize=(7, 7), facecolor="black" if dark_mode else "white")
        super().__init__(fig)
        self.setParent(parent)

        # Load Voyager ship image (optional)
        try:
            self.voyager_img = mpimg.imread("voyager_ship.png")
        except:
            self.voyager_img = None

        self.init_plot()

    def init_plot(self):
        """Initialize the plot based on mode and theme."""
        self.figure.clear()

        # Theme colors
        bg_color = "#0d1117" if self.dark_mode else "white"
        text_color = "white" if self.dark_mode else "black"
        path_color = "#3b82f6" if self.dark_mode else "blue"
        voyager_color = "#00f5d4" if self.dark_mode else "red"
        pred_color = "#ff6b35" if self.dark_mode else "orange"
        vel_color = "#10b981" if self.dark_mode else "green"

        # Display subset of events
        idxs = np.linspace(0, len(YEARS) - 1, self.display_points).astype(int)
        x_disp = COORDS[idxs, 0]
        y_disp = COORDS[idxs, 1]
        z_disp = COORDS[idxs, 2]

        if self.mode == "3D":
            self.ax = self.figure.add_subplot(111, projection="3d", facecolor=bg_color)
            self.ax.plot(x_disp, y_disp, z_disp, color=path_color, linestyle="--", linewidth=2, label="Historical Path")
            for i in idxs:
                x, y, z = COORDS[i]
                self.ax.scatter(x, y, z, s=70, marker="o", color="#ffb703")
                self.ax.text(x, y, z, f"{int(YEARS[i])}", fontsize=8, color=text_color)

            self.voyager_marker = self.ax.scatter([], [], [], s=120, marker="*", color=voyager_color, label="Voyager")
            self.vel_arrow = self.ax.quiver(0,0,0,0,0,0, color=vel_color, arrow_length_ratio=0.1, label="Velocity")
            if self.pred_path is not None:
                px,py,pz = self.pred_path[:,0], self.pred_path[:,1], self.pred_path[:,2]
                self.ax.plot(px, py, pz, color=pred_color, linestyle=":", linewidth=2, label="Predicted Path")

            self.ax.set_title("Voyager 1 Advanced Tracker (3D)", fontsize=13, color=text_color, pad=15)
        else:
            self.ax = self.figure.add_subplot(111, facecolor=bg_color)
            cmap = matplotlib.colormaps["cool"]
            self.ax.plot(x_disp, y_disp, color=path_color, linestyle="--", linewidth=2.5, label="Historical Path")

            for i, idx in enumerate(idxs):
                color = cmap(i / len(idxs))
                self.ax.scatter(COORDS[idx, 0], COORDS[idx, 1], s=100, color=color, edgecolor="white" if self.dark_mode else "black", linewidth=0.6, alpha=0.9, zorder=3)
                self.ax.text(COORDS[idx, 0], COORDS[idx, 1], f"{int(YEARS[idx])}", color=text_color, fontsize=8, ha="center", va="bottom", zorder=4)

            self.voyager_marker = self.ax.scatter([], [], s=150, marker="*", color=voyager_color, edgecolor="white", linewidth=0.6, zorder=5, label="Voyager")
            self.vel_arrow = self.ax.quiver(0,0,0,0, color=vel_color, scale=1e9, width=0.005, label="Velocity")
            if self.pred_path is not None:
                self.ax.plot(self.pred_path[:,0], self.pred_path[:,1], color=pred_color, linestyle=":", linewidth=2, label="Predicted")

            self.ax.set_title("Voyager 1 Advanced Tracker - XY Projection", color=text_color, fontsize=12, pad=10)

        # Common settings
        for label in (self.ax.get_xlabel(), self.ax.get_ylabel(), self.ax.get_zlabel() if hasattr(self.ax,'get_zlabel') else []):
            if label: label.set_color(text_color)
        self.ax.tick_params(colors=text_color)
        self.ax.grid(True, color="#333" if self.dark_mode else "#ccc", linestyle=":", linewidth=0.7)
        self.ax.legend(facecolor=bg_color, edgecolor=text_color, labelcolor=text_color)
        self.draw()

    def set_mode(self, mode):
        self.mode = mode
        self.init_plot()
    
    def set_theme(self, dark_mode: bool):
        self.dark_mode = dark_mode
        self.figure.set_facecolor("black" if dark_mode else "white")
        self.init_plot()

    def update_simulation(self, speed_factor=1.0, noise_std=0.0, years_ahead=10):
        self.speed_factor = speed_factor
        self.noise_std = noise_std
        self.years_ahead = years_ahead
        _, self.pred_path = simulate_future(self.current_year, self.years_ahead, self.speed_factor, self.noise_std)
        self.init_plot()

    def animate_voyager(self):
        self.current_year += 0.1  # 0.1 year per tick (~month)
        if self.current_year > YEARS[-1] + self.years_ahead:
            self.current_year = YEARS[0]
        
        pos, vel = get_position_and_velocity(self.current_year)
        self.velocity = vel * self.speed_factor
        self.plot_current_state(pos, vel)

    def plot_current_state(self, pos, vel):
        cx, cy, cz = pos
        vx, vy, vz = vel * 1e-3  # Scale for arrow visibility

        # Clear previous quiver safely
        for artist in self.ax.collections + self.ax.patches:
            if hasattr(artist, 'remove'):
                artist.remove()

        if self.mode == "3D":
            self.voyager_marker._offsets3d = ([cx], [cy], [cz])
            self.vel_arrow = self.ax.quiver(cx, cy, cz, vx, vy, vz, color="#10b981" if self.dark_mode else "green", 
                                          arrow_length_ratio=0.1, linewidth=3)
        else:
            self.voyager_marker.set_offsets([[cx, cy]])
            self.vel_arrow = self.ax.quiver(cx, cy, vx, vy, color="#10b981" if self.dark_mode else "green", 
                                          scale=1e9, width=0.005, linewidth=3)
        
        self.ax.figure.canvas.draw_idle()

    def move_forward(self):
        self.animate_voyager()

    def show_event(self, coords_or_year):
        if isinstance(coords_or_year, (list, tuple, np.ndarray)):
            year = np.interp(coords_or_year[0], COORDS[:,0], YEARS)
        else:
            year = coords_or_year
        self.current_year = year
        pos, vel = get_position_and_velocity(year)
        self.plot_current_state(pos, vel)

    def get_current_position(self):
        pos, _ = get_position_and_velocity(self.current_year)
        return pos

    def get_current_stats(self):
        pos, vel = get_position_and_velocity(self.current_year)
        speed = speed_km_s(vel * self.speed_factor)
        dist_au = heliocentric_distance(pos)
        return {
            'year': self.current_year,
            'position': pos,
            'velocity_km_year': vel,
            'speed_km_s': speed,
            'heliocentric_dist_au': dist_au
        }
