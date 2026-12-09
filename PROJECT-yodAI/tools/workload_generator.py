# We want to have a few Strings that can be passed on to the fortune teller
# Doesn't really matter how many we have, just that it gets passed on
#Need to measure successful calls / latencies

import random
import time
import requests
import threading
import tkinter as tk

URL = "http://129.192.71.104:30078"

questions = ["What is the meaning of life?", "Will I die alone?", "Should I drink another Nocco?"]

class WorkloadGenerator:
    def __init__(self):
        self.total = 0
        self.ok = 0
        self.fail = 0
        self.timeouts = 0

    def create_ui(self):
        2 + 2

    def record(self, success):
        self.total += 1
        if success:
            self.ok += 1
        else:
            self.fail += 1
            # if timeout:
            #     self.timeouts += 1

    def post(self):
        question = random.choice(questions)
        message = {"message": question}
        start_time = time.perf_counter()
        response = requests.post(URL, json=message)
        latency = time.perf_counter() - start_time
        self.record(response.status_code < 400)
        
    # def run(self):
    #     while True:
    #         # try:
    #         self.post()
            

# def main():
#     threads = []
#     for _ in range(10):
#         generator = WorkloadGenerator()
#         t = threading.Thread(target=generator.run())
#         t.daemon = True
#         t.start()
#         threads.append(t)
#     for t in threads:
#         t.join()


THREADS = 10
 
 
class Frontend:
    def __init__(self, root):
        self.root = root
        self.generators = []
        self.stop_event = None
        self.lock = threading.Lock()
        self.latencies = []
 
        root.title("Fortune Teller Workload")
        root.resizable(False, False)
 
        self.values = {}
        names = ["Total", "OK", "Failed", "Avg latency (ms)", "Max latency (ms)"]
        for row, name in enumerate(names):
            tk.Label(root, text=name, anchor="w", width=18).grid(row=row, column=0, padx=10, pady=3)
            value = tk.Label(root, text="0", anchor="e", width=12)
            value.grid(row=row, column=1, padx=10, pady=3)
            self.values[name] = value
 
        self.start_button = tk.Button(root, text="Run", width=12, command=self.start)
        self.start_button.grid(row=len(names), column=0, padx=10, pady=10)
        self.stop_button = tk.Button(root, text="Stop", width=12, command=self.stop, state="disabled")
        self.stop_button.grid(row=len(names), column=1, padx=10, pady=10)
 
        self.refresh()
 
    def start(self):
        self.stop_event = threading.Event()
        self.latencies = []
        self.generators = [WorkloadGenerator() for _ in range(THREADS)]
        for generator in self.generators:
            threading.Thread(
                target=self.worker,
                args=(generator, self.stop_event, self.latencies),
                daemon=True,
            ).start()
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
 
    def stop(self):
        self.stop_event.set()
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
 
    def worker(self, generator, stop_event, latencies):
        while not stop_event.is_set():
            start_time = time.perf_counter()
            try:
                generator.post()
            except requests.RequestException:
                generator.record(False)
                stop_event.wait(0.5)  # avoid spinning if the server is unreachable
                continue
            latency = (time.perf_counter() - start_time) * 1000
            with self.lock:
                latencies.append(latency)
 
    def refresh(self):
        self.values["Total"].config(text=sum(g.total for g in self.generators))
        self.values["OK"].config(text=sum(g.ok for g in self.generators))
        self.values["Failed"].config(text=sum(g.fail for g in self.generators))
 
        with self.lock:
            average = sum(self.latencies) / len(self.latencies) if self.latencies else 0
            highest = max(self.latencies, default=0)
        self.values["Avg latency (ms)"].config(text=f"{average:.1f}")
        self.values["Max latency (ms)"].config(text=f"{highest:.1f}")
 
        self.root.after(500, self.refresh)
 
if __name__ == "__main__":
    root = tk.Tk()
    Frontend(root)
    root.mainloop()
