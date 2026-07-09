import time
import csv
import threading
from pynput import mouse

class MouseTracker:
    def __init__(self, output_file="mouse_data.csv"):
        self.output_file = output_file
        self.running = False
        self.listener = None
        self.data_buffer = []
        self.buffer_lock = threading.Lock()
        self.start_time = time.time()
        
        # Initialize CSV
        with open(self.output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'x', 'y', 'event_type'])

    def on_move(self, x, y):
        self._add_event('move', x, y)

    def on_click(self, x, y, button, pressed):
        event_type = f'click_{"down" if pressed else "up"}'
        self._add_event(event_type, x, y)

    def _add_event(self, event_type, x, y):
        if not self.running:
            return
        timestamp = time.time() - self.start_time
        with self.buffer_lock:
            self.data_buffer.append([timestamp, x, y, event_type])

    def flush_data(self):
        with self.buffer_lock:
            if not self.data_buffer:
                return
            to_write = self.data_buffer[:]
            self.data_buffer.clear()
            
        with open(self.output_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(to_write)

    def start(self):
        self.running = True
        self.listener = mouse.Listener(
            on_move=self.on_move,
            on_click=self.on_click
        )
        self.listener.start()

    def stop(self):
        self.running = False
        if self.listener:
            self.listener.stop()
        self.flush_data()
