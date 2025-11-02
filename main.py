import tkinter as tk
from tkinter import filedialog
import vlc
import os

class MediaPlayerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smooth Media Player")
        self.geometry("800x500")
        self.configure(bg="#1e1e1e")

        # VLC instance
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        # Video Frame
        self.video_frame = tk.Frame(self, bg="black", height=360)
        self.video_frame.pack(fill="both", expand=True)
        self.player.set_hwnd(self.video_frame.winfo_id())

        # Controls
        controls = tk.Frame(self, bg="#2d2d2d", height=100)
        controls.pack(fill="x", side="bottom")

        # Progress bar
        self.progress = tk.Scale(
            controls, from_=0, to=1000, orient="horizontal",
            showvalue=0, bg="#2d2d2d", troughcolor="#3e3e3e",
            sliderlength=15, length=600
        )
        self.progress.pack(pady=10)

        # Buttons and labels
        row = tk.Frame(controls, bg="#2d2d2d")
        row.pack(fill="x", padx=5, pady=2)

        tk.Button(row, text="📂 Open", width=8, command=self.open_file).pack(side="left", padx=10)
        tk.Button(row, text="⏵", width=4, command=self.play_pause).pack(side="left")
        tk.Button(row, text="⏹", width=4, command=self.stop).pack(side="left")

        self.time_label = tk.Label(row, text="00:00 / 00:00", fg="white", bg="#2d2d2d")
        self.time_label.pack(side="right", padx=10)

        self.filename_label = tk.Label(row, text="", fg="white", bg="#2d2d2d")
        self.filename_label.pack(side="right", padx=10)

        # State flags
        self.is_playing = False
        self.is_paused = False
        self.user_dragging = False

        # Bind mouse actions for slider
        self.progress.bind("<Button-1>", self.slider_click_start)
        self.progress.bind("<ButtonRelease-1>", self.slider_click_end)

        self.after(500, self.update_progress)

    def open_file(self):
        filepath = filedialog.askopenfilename(filetypes=[
            ("Media files", "*.mp4 *.mkv *.avi *.mov *.mp3 *.wav *.flac"),
            ("All files", "*.*")
        ])
        if not filepath:
            return

        self.filename_label.config(text=os.path.basename(filepath))
        media = self.instance.media_new(filepath)
        self.player.set_media(media)
        self.player.set_hwnd(self.video_frame.winfo_id())
        self.player.play()

        self.is_playing = True
        self.is_paused = False

    def play_pause(self):
        if self.is_playing and not self.is_paused:
            self.player.pause()
            self.is_paused = True
        elif self.is_paused:
            self.player.play()
            self.is_paused = False

    def stop(self):
        self.player.stop()
        self.is_playing = False
        self.progress.set(0)
        self.time_label.config(text="00:00 / 00:00")

    def update_progress(self):
        if self.is_playing and not self.is_paused and not self.user_dragging:
            length = self.player.get_length()
            pos = self.player.get_time()
            if length > 0 and pos >= 0:
                percent = int((pos / length) * 1000)
                self.progress.set(percent)
                self.time_label.config(
                    text=f"{self._fmt(pos/1000)} / {self._fmt(length/1000)}"
                )
        self.after(500, self.update_progress)

    # Rewind with a slider
    def slider_click_start(self, event):
        self.user_dragging = True

    def slider_click_end(self, event):
        self.user_dragging = False
        self.seek_to_slider_position()

    def seek_to_slider_position(self):
        if not self.is_playing:
            return
        length = self.player.get_length()
        if length > 0:
            target = (self.progress.get() / 1000) * length
            self.player.set_time(int(target))

    def _fmt(self, seconds):
        m = int(seconds // 60)
        s = int(seconds % 60)
        return f"{m:02}:{s:02}"

if __name__ == "__main__":
    app = MediaPlayerApp()
    app.mainloop()
