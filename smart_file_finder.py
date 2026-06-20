import tkinter as tk
import requests
import os

PORT = 80

# Store displayed path -> real path
result_paths = {}

def search(*args):
    query = search_var.get().strip()

    listbox.delete(0, tk.END)
    result_paths.clear()

    if not query:
        return

    try:
        response = requests.get(
            f"http://127.0.0.1:{PORT}/",
            params={
                "search": query,
                "json": 1
            },
            timeout=2
        )

        data = response.json()

        # Different Everything versions return data differently
        if isinstance(data, dict):
            items = data.get("results", data.get("items", []))
        elif isinstance(data, list):
            items = data
        else:
            items = []

        if not items:
            listbox.insert(tk.END, "No results found.")
            return

        count = 0

        for item in items:
            full_path = None

            if isinstance(item, dict):
                # Try every possible field name
                if "path" in item and "name" in item:
                    full_path = os.path.join(
                        item["path"],
                        item["name"]
                    )

                elif "filename" in item:
                    full_path = item["filename"]

                elif "full_path" in item:
                    full_path = item["full_path"]

                elif "path" in item:
                    full_path = item["path"]

                elif "name" in item:
                    full_path = item["name"]

            elif isinstance(item, str):
                full_path = item

            if not full_path:
                continue

            display = full_path

            listbox.insert(tk.END, display)
            result_paths[display] = full_path

            count += 1
            if count >= 100:
                break

    except Exception as e:
        listbox.insert(
            tk.END,
            f"Connection Error: {e}"
        )


def open_selected(event):
    selection = listbox.curselection()

    if not selection:
        return

    text = listbox.get(selection[0])

    if text.startswith("No results"):
        return

    if text.startswith("Connection Error"):
        return

    path = result_paths.get(text, text)

    try:
        os.startfile(path)
    except Exception as e:
        print(e)


# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("🔍 Smart File Finder")
root.geometry("1000x650")
root.configure(bg="#1b1b1b")

title = tk.Label(
    root,
    text="🔍 Smart File Finder",
    font=("Segoe UI", 28, "bold"),
    bg="#1b1b1b",
    fg="white"
)
title.pack(pady=20)

search_var = tk.StringVar()

entry = tk.Entry(
    root,
    textvariable=search_var,
    font=("Segoe UI", 16),
    bg="#2b2b2b",
    fg="white",
    insertbackground="white",
    relief="flat"
)
entry.pack(
    fill="x",
    padx=30,
    ipady=12
)

entry.focus()

listbox = tk.Listbox(
    root,
    font=("Segoe UI", 11),
    bg="#252526",
    fg="white",
    selectbackground="#0078d7",
    relief="flat"
)
listbox.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=20
)

listbox.bind(
    "<Double-Button-1>",
    open_selected
)

status = tk.Label(
    root,
    text="⚡ Powered by Everything Search",
    bg="#1b1b1b",
    fg="lightgreen",
    font=("Segoe UI", 10)
)
status.pack(pady=5)

search_var.trace_add(
    "write",
    search
)

root.mainloop()