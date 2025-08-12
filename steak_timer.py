import json
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

def format_time(seconds):
	mins = seconds // 60
	secs = seconds % 60
	return f"{mins}:{secs:02d}"

class SteakTimerApp:
	def __init__(self, root):
		self.root = root
		root.title("Steak Cooking Timer")
		root.geometry("480x440")
		root.resizable(False, False)

		# Load JSON data
		with open("info.json", "r") as f:
			self.data = json.load(f)

		self.steak_types = [s["type"] for s in self.data["steaks"]]

		# UI Setup
		ttk.Label(root, text="Select Steak Type:").pack(pady=5)
		self.steak_var = tk.StringVar()
		self.steak_dropdown = ttk.Combobox(root, textvariable=self.steak_var, values=self.steak_types, state="readonly")
		self.steak_dropdown.pack()
		self.steak_dropdown.bind("<<ComboboxSelected>>", self.update_doneness_options)

		ttk.Label(root, text="Select Doneness Level:").pack(pady=5)
		self.doneness_var = tk.StringVar()
		self.doneness_dropdown = ttk.Combobox(root, textvariable=self.doneness_var, state="readonly")
		self.doneness_dropdown.pack()
		self.doneness_dropdown.bind("<<ComboboxSelected>>", self.show_steak_info)

		ttk.Label(root, text="Enter Steak Thickness (inches):").pack(pady=5)
		self.thickness_var = tk.DoubleVar(value=1.0)
		self.thickness_entry = ttk.Entry(root, textvariable=self.thickness_var)
		self.thickness_entry.pack()
		self.thickness_var.trace_add('write', lambda *args: self.show_steak_info())

		self.info_label = ttk.Label(root, text="", font=("Arial", 10), justify="left")
		self.info_label.pack(pady=10)

		self.start_button = ttk.Button(root, text="Start Cooking Timer", command=self.start_timer)
		self.start_button.pack(pady=10)

		self.status_label = ttk.Label(root, text="", font=("Arial", 12))
		self.status_label.pack(pady=5)

		self.timer_label = ttk.Label(root, text="00:00", font=("Arial", 40), foreground="red")
		self.timer_label.pack(pady=10)

	def update_doneness_options(self, event=None):
		selected_steak = self.steak_var.get()
		steak_data = next((s for s in self.data["steaks"] if s["type"] == selected_steak), None)
		if steak_data:
			doneness_options = list(steak_data["doneness"].keys())
			self.doneness_dropdown['values'] = doneness_options
			if doneness_options:
				self.doneness_dropdown.current(0)
				self.show_steak_info()
		else:
			self.doneness_dropdown.set("")
			self.info_label.config(text="")

	def show_steak_info(self, event=None):
		selected_steak = self.steak_var.get()
		selected_doneness = self.doneness_var.get()
		thickness = self.thickness_var.get()

		if not selected_steak or not selected_doneness:
			self.info_label.config(text="")
			return

		try:
			thickness = float(thickness)
			if thickness <= 0:
				raise ValueError()
		except ValueError:
			self.info_label.config(text="Please enter a valid positive number for thickness.")
			return

		steak_data = next((s for s in self.data["steaks"] if s["type"] == selected_steak), None)
		if not steak_data:
			self.info_label.config(text="Steak data not found.")
			return

		doneness_data = steak_data["doneness"].get(selected_doneness, None)
		if not doneness_data:
			self.info_label.config(text="Doneness data not found.")
			return

		base_depth = steak_data.get("base_depth_inch", 1)
		scale_factor = thickness / base_depth

		sear_time = round(doneness_data['sear_time_per_side_min'] * scale_factor, 1)
		total_time = round(doneness_data['total_cook_time_min'] * scale_factor, 1)

		info_text = (
			f"Steak Type: {selected_steak}\n"
			f"Base Thickness: {base_depth} inch(es)\n"
			f"Your Thickness: {thickness} inch(es)\n"
			f"Sear Time per Side: {sear_time} min\n"
			f"Internal Temp: {doneness_data['internal_temp_f']}°F / {doneness_data['internal_temp_c']}°C\n"
			f"Total Cook Time: {total_time} min\n"
		)
		self.info_label.config(text=info_text)

	def start_timer(self):
		selected_steak = self.steak_var.get()
		selected_doneness = self.doneness_var.get()
		thickness = self.thickness_var.get()

		if not selected_steak or not selected_doneness:
			messagebox.showwarning("Selection Missing", "Please select steak type and doneness.")
			return

		try:
			thickness = float(thickness)
			if thickness <= 0:
				raise ValueError()
		except ValueError:
			messagebox.showerror("Invalid Thickness", "Please enter a valid positive number for thickness.")
			return

		steak_data = next((s for s in self.data["steaks"] if s["type"] == selected_steak), None)
		if not steak_data:
			messagebox.showerror("Error", "Steak data not found.")
			return

		doneness_data = steak_data["doneness"].get(selected_doneness, None)
		if not doneness_data:
			messagebox.showerror("Error", "Doneness data not found.")
			return

		base_depth = steak_data.get("base_depth_inch", 1)
		scale_factor = thickness / base_depth

		sear_time_min = doneness_data['sear_time_per_side_min'] * scale_factor
		self.total_cook_time_sec = int(sear_time_min * 60)

		self.start_button.config(state="disabled")
		self.status_label.config(text=f"Cooking {selected_steak} ({selected_doneness})")

		threading.Thread(target=self.run_cooking, args=(self.total_cook_time_sec,), daemon=True).start()

	def run_cooking(self, side_time_sec):
		# Side 1
		self.update_status("Cooking Side 1...")
		self.countdown(side_time_sec, "Side 1")

		# Flip
		self.update_status("Flip the steak!")
		time.sleep(3)

		# Side 2
		self.update_status("Cooking Side 2...")
		self.countdown(side_time_sec, "Side 2")

		# Rest alert
		self.update_status("Steak done! Let it rest for 5 minutes.")
		self.timer_label.config(text="00:00")
		self.start_button.config(state="normal")

	def update_status(self, text):
		self.status_label.config(text=text)

	def countdown(self, seconds, side_name):
		for remaining in range(seconds, 0, -1):
			time_str = format_time(remaining)
			self.timer_label.config(text=time_str)
			time.sleep(1)
		self.timer_label.config(text="00:00")

if __name__ == "__main__":
	root = tk.Tk()
	app = SteakTimerApp(root)
	root.mainloop()